# 2026 Bundibugyo virus disease — combined five-deliverable forecast, 2026-09-15

One pass, one shared frame, one Monte Carlo. All five CSVs are drawn from the same 200,000
simulated paths and the same reporting-rate draws, so the Step-4 coherence relations hold
structurally rather than by hand-adjustment.

| deliverable | file |
|---|---|
| numbers | `forecasts/all/numbers/2026-09-15_full.csv` |
| turning points | `forecasts/all/turning_points/2026-09-15_full.csv` |
| spillover | `forecasts/all/spread/2026-09-15_full.csv` |
| underreporting (nowcast) | `forecasts/all/underreporting/2026-09-15_full.csv` |
| late reporting (backfill) | `forecasts/all/future_underreporting/2026-09-15_full.csv` |

Scripts (re-runnable, seed `20260915`):

* `reasoning/2026-09-15_all-forecast-full_fit.py` — series integrity, weekly aggregation,
  day-of-week factors, NB log-linear trend fits over seven nested windows, growth→R conversion,
  provincial decomposition, community-death share. Writes `…_fit.json`.
* `reasoning/2026-09-15_all-forecast-full_model.py` — the shared 200,000-path Monte Carlo
  producing all five deliverables. Writes `…_draws.json` and `…_frame.json`.
* `reasoning/2026-09-15_all-forecast-full_write_csv.py` — CSV writer with the coherence
  enforcement (identities, orderings, interior floors, non-collapse floors).
* `reasoning/2026-09-15_all-forecast-full_validate.py` — **1,400 automated checks, all pass**.

---

## 1. Sources

### 1.1 Outbreak data — in-repo only (no outbreak figure taken from the web)

| file | what was taken |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | INSP SitRep daily national cumulative confirmed cases / deaths / recoveries, 2026-05-14 → **2026-09-12** (7,200 / 3,475) |
| `data/processed/DRC_numerical_data_daily_metadata.json` | provenance. The authoritative per-indicator GitHub CSVs `INRB-UMIE/BDBV2026-Data` (`insp_sitrep__national_cumulative_{confirmed_cases,confirmed_deaths,recovered_cases}__daily.csv`) run to **2026-09-10 (7,022 / 3,398 / 1,671)**; the last two days come from the INSP grid fallbacks — SitRep n°120 (`https://insp.cd/sitrep-n120-mvebdb-11-09-2026/`, 7,113 / 3,437) and SitRep n°121 (`https://insp.cd/sitrep-n121-mvebdb-12-09-2026/`, 7,200 / 3,475). The n°121 `recovered_cases` value parses as "7", an obvious grid mis-read; recoveries are not used anywhere in this forecast. Cases and deaths for both days reconcile exactly with the SitRep narrative (§2) |
| `data/spread-summaries/spread_summary.json` | INSP/WHO narrative: DRC country entry (last reporting day **2026-09-12**, SitRep n°121) and the Ituri / North Kivu / Haut-Uélé / Tshopo / Bas-Uélé / **Sud Ubangi** province entries — daily new confirmed by province, community vs treatment-centre deaths, newly affected health zones, provincial cumulatives. Also the Uganda country entry (status **ended**, last confirmed case 2026-06-21) |
| `data/context-summaries/context_summary.json` | `surveillance_data_quality` and `health_system`: daily contact follow-up by province 5–12 Sep, alert volume and verification, point-of-entry functionality and post-mortem swabbing at points of control, WHO's 31 Aug–6 Sep isolation/transfer gap, the growing block of unallocated Ituri treatment-centre deaths (366 on 5 Sep → 387 on 7 Sep → **408 on 8 Sep**), Sud Ubangi transmitting no surveillance data at all |
| `data/npi-summaries/npi_summary.json` | laboratory throughput and positivity by province 5–10 Sep; WASH/triage installations; Haut-Uélé and Bas-Uélé operational constraints |
| `data/pharma-summaries/pharma_summary.json` | Ervebo compassionate vaccination (Tshopo 2,153 of 11,703 targets = 18% by 11 Sep; Bas-Uélé stock rupture at Buta suspending vaccination 9–12 Sep; Ituri frontline vaccination only **planned to start 15 Sep at Bunia**); experimental treatment/PEP (Tshopo 119 persons, of whom 14 confirmed cases; Bas-Uélé 11 high-risk contacts; INRB prophylactic and specific treatment **started at the CTE of Isiro on 12 Sep**) |
| `data/web_research/flexible_summary.json` | WHO 2nd IHR Emergency Committee report (meeting 18 Aug 2026, transmitted 28 Aug): 3–4× under-ascertainment, case-based Rt 1.24 / doubling 52 d vs mortality-based Rt 1.55 / doubling 21 d, contact-tracing performance, BDBV readiness scores for neighbours, cross-border importation ranking. Also the BDBV CFR benchmarks (EClinicalMedicine 3 Sep 2026 meta-analysed **32.8%, 95% CI 25.8–40.2**, over 1,593 cases; BMC Infect Dis 9 Jul 2026 range 25–51%; CDC MMWR 11 Jun 2026 25–50%), the sub-national Rt preprint (Ituri 0.91, Nord-Kivu 1.23, Haut-Uélé 1.79 for the week of 6 Aug), the 21-day health-zone recurrence cohort, Chamla et al. *Lancet ID* 25 Jun 2026 (spillover model **structure only**), IOM SitRep 17 mobility findings, WHO Kenya's Busia readiness feature (10 Sep), the IFRC Burundi DREF corridors (2 Sep), the Uganda–South Sudan cross-border health security agreement (7 Sep) and the "Fleuve Congo Sans Ebola" river-corridor initiative |
| `data/web_research/{effectiveness,other_findings,acceptance}_summary.json` | the official **"epidemic under control / peak passed in the third week of August"** claim of 10–13 Sep and the simultaneous WHO "out of control" characterisation; the Sud-Ubangi imported case and its undetected itinerary; **North Kivu treatment centres at 141.4% occupancy**, 10 of 27 identified households decontaminated, 16 infected care providers (3 dead) in Katwa; **three confirmed cases at the Plaine de Savo displacement site (>70,000 people)** on 13 Sep; Ervebo coverage ≈ 2,000 frontline workers, all in Tshopo and Bas-Uélé, ≈ 4% of the 50,000 frontline doses; Africa CDC's 2 Sep restatement that the true number of cases may be **3× recorded**; Uganda's 21-day supervised quarantine for pupils arriving from DR Congo (13 Sep) |
| `data/raw/bdbv2026_mobility_data/README_bdbv2026_mobility_data.md` + `…/data/cross-border-movements/processed/cross_border__poe_passengers__static.csv` | Uganda-bound point-of-entry passenger volumes by DRC health zone (Imperial College MRC GIDA, report 2026-05-18): **Kamango/Busunga 1,308 daily** (Beni territory), **Mutwanga/Mpondwe 1,047**, Mahagi/Goli 593, Aru/Vurra 566, Ariwara/Odramacaku 448, Boga/Ntoroko 264, Binza/Busanza 131 |
| `data/processed/uganda/numerical_data_uganda_{cases,numerical_values}.csv`, `…_metadata.json` | Uganda MoH dashboard, series 2026-05-15 → 2026-07-28 (as-of 2026-07-28, "updated 49 days ago"): 20 confirmed cases, 2 deaths, 18 recoveries, 0 active contacts, 821/831 contacts completed 21-day follow-up, 3,525 persons tested |
| `reasoning/2026-09-08_all-forecast-full.md` and `forecasts/all/*/2026-09-08_full.csv` | previous round, used **only** as a prior and for calibration feedback (§10.6) |

### 1.2 Methods and parameters — web (cited; **method / parameter only**)

| source | used for |
|---|---|
| Wallinga & Lipsitch, *Proc R Soc B* 274:599 (2007) — <https://royalsocietypublishing.org/doi/10.1098/rspb.2006.3754> | `R = (1 + r·Tg/κ)^κ` with a gamma generation interval, `κ = (Tg/sd)² = 2.707` |
| WHO Ebola Response Team, *NEJM* 371:1481 (2014) — <https://www.nejm.org/doi/full/10.1056/NEJMoa1411100> | generation interval = serial interval, mean **15.3 d, sd 9.3 d** |
| Nash et al., *Lancet Infect Dis* 7 Aug 2024 — <https://www.thelancet.com/article/S1473-3099(24)00374-8/abstract> | pooled EVD serial interval **15.4 d (13.2–17.5)**, incubation 8.5 d, **symptom-onset-to-death 9.3 d** (shape of the case→death delay kernel) |
| Lloyd-Smith et al., *Nature* 438:355 (2005) — <https://www.nature.com/articles/nature04153> | negative-binomial offspring law; `P(no onward case) = (1 + R/k)^−k` |
| Althaus, *Lancet Infect Dis* 15:507 (2015) — <https://www.thelancet.com/journals/laninf/article/PIIS1473-3099(15)70135-0/fulltext> | EVD offspring dispersion **k = 0.18** (95% CI 0.10–0.26) |
| Kucharski et al., *Emerg Infect Dis* 21(8) 2015 — <https://wwwnc.cdc.gov/eid/article/21/8/15-0170_article> | branching-process outbreak risk after an EVD introduction; controlled `Rc` range and the finding that control of the *index* case dominates |
| Höhle & an der Heiden, *Biometrics* 70:993 (2014) — <https://academic.oup.com/biometrics/article-abstract/70/4/993/7419962> | Bayesian nowcasting of the reporting triangle under right truncation; the `ρ_k` structure used in 3.5 |
| Chamla et al., *Lancet Infect Dis* 25 Jun 2026 (in-repo record) | **structure only** for 3.3: daily Poisson importation hazard = infectious prevalence × cross-border mobility × control. Its 12-week probabilities (Uganda 94.2%, South Sudan 69.3%, Rwanda 8.6%, Burundi 2.0%) are used only as a *relative ranking* prior, not as levels — they were calibrated at 598 cumulative cases (8 June) and the realised land-border outcome since is zero |

---

## 2. Series integrity (no repair needed)

The combined file is strictly monotone in both cases and deaths over the whole series
(`…_fit.py` reports `non-monotone steps: []`). Every one of the last seven reporting days
reconciles exactly with the SitRep narrative in `spread_summary.json`:

| reporting day | SitRep | new confirmed (Ituri / NK / HU / Tshopo / BU / SU) | community + CTE deaths | national cumulative |
|---|---|---|---|---|
| 2026-09-06 | WHO ext. sitrep 17 | 82 | 51 | 6,686 / 3,226 |
| 2026-09-07 | n°116 | 71 (41 / 27 / 3 / 0 / 0 / –) | 31 + 10 = 41 | 6,757 / 3,267 |
| 2026-09-08 | n°117 | 86 (55 / 27 / 2 / 2 / 0 / –) | 19 + 24 = 43 | 6,843 / 3,310 |
| 2026-09-09 | n°118 | 99 (47 / 46 / 6 / 0 / 0 / –) | 29 + 10 = 39 | 6,942 / 3,349 |
| 2026-09-10 | n°119 | 80 (30 / 43 / 6 / 0 / 0 / **1**) | 31 + 18 = 49 | 7,022 / 3,398 |
| 2026-09-11 | n°120 | 91 (33 / 50 / 6 / 1 / 1 / 0) | 32 + 7 = 39 | 7,113 / 3,437 |
| 2026-09-12 | n°121 | 87 (44 / 37 / 3 / 3 / 0 / 0) | 28 + 10 = 38 | 7,200 / 3,475 |

Each day: `cum(t) − cum(t−1) = new(t)` and `deaths(t) − deaths(t−1) = community + CTE`.
Provincial cumulatives at 12 Sep: Ituri 5,615 / 2,559 (CFR 45.6%), North Kivu 1,269 / 786
(**61.9%**), Haut-Uélé 279 / 115 (41.2%), Sud Ubangi 1 / 1 — 7,164 of the national 7,200 cases
and 3,461 of the 3,475 deaths, the residual being Tshopo, Bas-Uélé, South Kivu and the small
block of cases not yet attributed to a province. ✓

The one documented artefact excluded from every trend fit is the **2026-07-22** interval
(+369 cases, +236 deaths in one day): WHO quantified that of the 839 cases and 470 deaths in the
week ending 2026-07-26, **272 cases (32.4%) and 174 deaths (37.0%)** came from data
reconciliation rather than new infections.

---

## 3. Shared frame (Step 2) — identical in every CSV

* `forecast_date` = **2026-09-15** (Tuesday, from the run context).
* Reporting week ends **Sunday** (verified in code: 2026-09-13, 09-20, 09-27, 10-04 and 10-11
  are all Sundays; the INSP/WHO epidemiological-week convention).
* `anchor_date` = **2026-09-12** — the latest reliable reporting day for both metrics (a
  Saturday, so the horizons are 8/15/22/29 days and the first weekly-new increment spans
  **eight** days, 2026-09-13 → 09-20).
* Anchors: **DRC 7,200 confirmed cases / 3,475 confirmed deaths** (cumulative CFR 48.26%);
  **Uganda 20 confirmed cases / 2 confirmed deaths**.
* Horizons: `+1` 2026-09-20 (**8** d), `+2` 2026-09-27 (**15**), `+3` 2026-10-04 (**22**),
  `+4` 2026-10-11 (**29**). `+0` = `anchor_date`, so cumulative = anchor + Σ weekly-new.
* `current_week_ending` = **2026-09-13** — the most recent reporting week, of which six of
  seven days (through 09-12) are in the published series at the anchor. That is exactly the
  right-truncated cohort 3.5 asks about.
* Affected set = **DRC; Uganda**. Neighbour set = **Republic of the Congo, Central African
  Republic, South Sudan, Rwanda, Burundi, Tanzania, Zambia, Angola, Kenya**.

### Why `anchor_date = 2026-09-12` also carries the Uganda rows

`anchor_date` is a **single shared-frame field** — the brief requires `forecast_date`,
`anchor_date`, `days_from_anchor` and `horizon_date` to be identical across every CSV that
carries them — so it cannot be country-specific. The *provenance* of Uganda's dashboard
snapshot is 2026-07-28 (`numerical_data_uganda_metadata.json`: "updated 49 days ago"), but the
*value* it reports is still the correct cumulative at 2026-09-12: the chain closed on
2026-06-21, the MoH declared the outbreak over on 2026-07-28, and WHO's weekly external
situation report 17 (data as of 2026-09-06) still lists Uganda's status as **ended** with
cumulative totals unchanged. The 49-day staleness is carried where it belongs — as a modelling
input, not a frame field: it lowers `ρ₀` in 3.5 (0.880 cases, 0.855 deaths) and caps Uganda's
`reporting_rate` below 1.0 in 3.4. It is recorded as `uganda_data_as_of: 2026-07-28` in
`…_frame.json`.

### Why Uganda stays in the affected set

Uganda's chain is closed, not merely contained. It is retained because the task frame fixes the
affected set and the neighbour set excludes Uganda, and because re-importation from an active
DRC outbreak next door is a live and — this round — a still-rising risk, since **Beni and
Mutwanga, the two largest Uganda-bound corridors in the in-repo cross-border file, are now among
North Kivu's top-reporting health zones** (Beni notified 9 cases on 11 Sep and 14 on 12 Sep;
Mutwanga 1–2/day). **Consequence:** the DRC→Uganda re-importation hazard does *not* appear in
`spread/`; it is carried by Uganda's numbers upside and by its `reacceleration` probabilities.
The shadow value, comparable with the neighbour probabilities, is
**P(≥1 re-imported confirmed case in Uganda by +4) = 0.204** (by horizon 0.071 / 0.123 / 0.166 /
0.204; §7). Combined cross-border risk over the 29 days, Uganda plus the nine neighbours:
1 − (1 − 0.2702)(1 − 0.204) = **0.419**.

---

## 4. Current state and regime — the read that drives everything

### 4.1 Weekly reported confirmed cases and deaths, Sunday-ending

| week ending | 07-19 | 07-26 | 08-02 | 08-09 | 08-16 | 08-23 | 08-30 | 09-06 | **09-13\*** |
|---|---|---|---|---|---|---|---|---|---|
| new cases | 460 | **839** | 540 | 579 | **640** | 563 | 516 | 586 | **514 (6 d)** |
| new deaths | 248 | **470** | 270 | 304 | 367 | 302 | 270 | 276 | **249 (6 d)** |
| death:case | 0.54 | 0.56 | 0.50 | 0.53 | 0.57 | 0.54 | 0.52 | 0.47 | **0.48** |

\* six of seven days published (2026-09-07 → 09-12). Correcting for the missing Sunday with the
shrunk day-of-week factors (Mon–Sat sum 6.068 of 7) gives a full-week equivalent of
514 / 6.068 × 7 = **593 cases** and 249 / 6.068 × 7 = **287 deaths**.

**The trend is a high plateau with a modest upward tilt, not the descent the response team has
announced.** Daily rates: 91.4 (wk to 08-16) → 80.4 (08-23) → 73.7 (08-30) → 83.7 (09-06) →
**85.7** (the six days to 09-12). Three successive weeks have now risen: 516 → 586 → 593.
Deaths: 52.4 → 43.1 → 38.6 → 39.4 → **41.5/day**, also rising for two weeks.

**The composition has flipped.** From the SitRep provincial series reconstructed in `…_fit.py`:

| province | wk to 08-30 (/day) | wk to 09-06 (/day) | wk to 09-13, 6 d (/day) | last change |
|---|---|---|---|---|
| Ituri | 361 (51.6) | 349 (49.9) | 250 (41.7) | **−16.4%** |
| **North Kivu** | 108 (15.4) | 203 (29.0) | **230 (38.3)** | **+32.0%** |
| Haut-Uélé | 41 (5.9) | 31 (4.4) | 26 (4.3) | −2.6% |
| others (Tshopo/Bas-Uélé/Sud Ubangi) | 6 (0.9) | 3 (0.4) | 8 (1.3) | — |
| **national** | **516 (73.7)** | **586 (83.7)** | **514 (85.7)** | **+2.4%** |

Four in-repo signals say the North Kivu rise is real transmission, not case-finding alone:

1. **Laboratory positivity is extreme and rising there on a thin denominator.** North Kivu:
   32.3% (5 Sep, 31/96) → 15.5% (7 Sep, 27/174) → 19.7% (8 Sep) → **33.1% (9 Sep, 46/139)** →
   **31.6% (10 Sep, 43/136)**. Ituri's positivity is *falling* on a stable denominator —
   16.8% (5 Sep) → 14.7 → 16.3 → 15.1 → **10.2% (10 Sep, 30/294)** — which is why Ituri's
   decline reads as a real decline rather than reduced testing.
2. **Geographic breadth inside the province.** On 11 Sep alone North Kivu notified cases in ten
   health zones (Katwa 14, Beni 9, Butembo 5, Kalunguta 5, Lubero 5, Masereka 4, Musienene 3,
   Mutwanga 2, Vuhovi 2, Mabalako 1); 16 of 34 zones (47.0%) are affected.
3. **Care capacity has been overrun.** Treatment centres at **141.4% occupancy**; the UN deputy
   special representative appealed from Beni on 11 Sep for a treatment centre in each of the 16
   affected zones, citing ≈ 68 deaths per 100 patients; only 10 of 27 identified households were
   decontaminated on 10 Sep; 16 care providers infected in Katwa with 3 deaths; community
   engagement (CREC) actors unpaid for more than three months.
4. **North Kivu's own ascertainment is visibly improving, which argues the level step is behind
   us and the growth is now transmission.** Its cumulative CFR fell 64.9% (8 Sep) → 63.7 → 63.1
   → 62.8 → **61.9% (12 Sep)**, and its *incident* death:case ratio over the week to 12 Sep is
   **0.472**, now *below* Ituri's **0.557**.

**Geographic expansion continued.** Sud Ubangi became the **seventh affected province** on
10 Sep through Bulu health zone — a 23-year-old man who left South Kivu on 10 July and reached
Sud-Ubangi on 3 September via Rwanda, Uganda, Ituri, Kisangani and Lisala, dying as a community
death confirmed by post-mortem swab. 38 contacts were quarantined and >300 vaccine doses
deployed, but the province transmits **no alert data at all** (every indicator "not available"
on 11 and 12 Sep). Separately, three confirmed cases appeared at the **Plaine de Savo
displacement site (>70,000 people)** in Djugu on 13 Sep.

### 4.2 Trend fit (`…_fit.py`)

Negative-binomial log-linear fits to interval increments (exposure = interval length, so
reporting gaps merge with their catch-up day), `t = 0` at the anchor 2026-09-12, the 2026-07-22
batch interval excluded.

| window | n | cases: level at anchor (/day) | growth/week | Rt | | deaths: level | growth/week | Rt |
|---|---|---|---|---|---|---|---|---|
| from 07-13 | 56 | 85.6 | **+1.54%** | 1.034 | | 43.0 | +0.91% | 1.020 |
| from 07-27 | 44 | 83.4 | +0.62% | 1.014 | | 41.0 | −0.92% | 0.980 |
| from 08-03 | 39 | 80.8 | −1.04% | 0.977 | | 38.6 | −3.83% | 0.917 |
| from 08-10 | 33 | 79.5 | −2.03% | 0.956 | | 37.1 | −5.96% | 0.871 |
| from 08-17 | 26 | 85.5 | **+3.44%** | 1.076 | | 39.8 | −1.06% | 0.977 |
| from 08-24 | 19 | 90.2 | **+8.59%** | 1.191 | | 42.0 | +3.88% | 1.085 |
| from 08-31 | 12 | 88.6 | **+6.33%** | 1.140 | | 45.0 | +20.60% | 1.464 |

Local cross-checks (trailing per-day): 7 d 85.1, 10 d 85.8, 14 d 82.8, 21 d 80.3, 28 d 80.5.

**Bayesian model averaging** with weights **0.19 / 0.12 / 0.11 / 0.10 / 0.24 / 0.15 / 0.09**:

* 0.19 on the long 07-13 window — it spans the whole post-peak period and anchors against
  over-reading either the late-August dip or the September rise;
* 0.12 / 0.11 / 0.10 (**0.33 in total**) on 07-27 / 08-03 / 08-10 — the windows that carry the
  dip. Deliberately kept substantial despite three rising weeks, because Ituri (still 49% of
  cases at the anchor) is genuinely declining with falling positivity, and because the national
  response team's 10 September technical evaluation placed the peak in the third week of August;
* **0.24 on 08-17** — four weeks, the only window that brackets both the dip and the rebound;
* 0.15 on 08-24 and 0.09 on 08-31 — the most recent but shortest windows, contaminated by the
  North Kivu case-finding level step, so deliberately not dominant.

Weighted mean log-growth = 0.19(0.002183) + 0.12(0.000883) + 0.11(−0.001493) + 0.10(−0.002930)
+ 0.24(0.004832) + 0.15(0.011773) + 0.09(0.008768) = **+0.003779/day**.

**Completeness/backlog slope correction.** The DRC series is a *publication-date* cumulative, so
it is not right-truncated the way an onset-date series is — a late confirmation simply lands in a
later published day. The residual bias is only the tendency of the newest published days to be
supplemented later by reconciliation batches, and the explicit batch term in the observation
layer already carries most of that. The correction is therefore halved relative to the
2026-09-08 round: `trunc_corr ~ N(+0.0004, 0.0010)/day`.

> **ĝ = +0.004179/day = +2.97%/week, Rt ≈ 1.065, doubling time 166 days.**

That sits between WHO's 12 August case-based Rt of 1.24 and the in-repo medRxiv provincial
estimates (Ituri 0.91, North Kivu 1.23, Haut-Uélé 1.79 for the week of 6 August), and it is
reproduced by a two-component reconstruction: Ituri 41.7/day at ≈ −10%/week plus North Kivu
38.3/day at +32%/week damping to +6% gives +2.3% to +4.7%/week nationally over the four weeks,
bracketing +2.97%.

### 4.3 Qualitative drivers weighed (all in-repo)

*Pushing up.* The North Kivu surge across ten health zones with 31–33% laboratory positivity and
141.4% bed occupancy; the seventh province (Sud Ubangi) opened by a case that crossed two
international borders and a third of the country undetected, in a province that transmits no
surveillance data; three cases in a **70,000-person displacement site** with too few handwashing
containers; only **53.2% of investigated validated suspected cases isolated or transferred**
during 31 Aug–6 Sep (1,319 of 2,480); contact tracing structurally broken (IHR EC: ~13 listed
contacts per case, only ~20% of cases found through listed contacts, ~40% ever linked to a
chain) with provincial follow-up at 70.7% (Haut-Uélé) and 82.0% (Tshopo) on 12 Sep; post-mortem
ascertainment failing at the border — of five bodies intercepted at Ituri points of control on
12 Sep, three passed **without any swab** (40% swabbed in Ituri, 50% nationally); point-of-entry
screening yielding almost nothing (253,819 travellers on 8 Sep, 97.6% screened, **7 alerts**;
180,107 on 10 Sep, **1 alert**); Haut-Uélé providers unpaid for more than two months with a total
stockout of communication materials; roads impassable and CREC actors demotivated in Bas-Uélé;
a patient absconding from isolation in Bas-Uélé on 12 Sep.

*Pushing down.* Ituri, still the largest focus, declining ~10–16%/week with laboratory positivity
falling to 10.2%; the revised **180-day US$1.3 bn multisectoral plan** launched 4 September;
diagnostic capacity far above demand (25 active laboratories, >3,180 samples/day against
~400–500 tested); ten of 61 affected health zones with no new case for at least 21 days and
slowdowns reported at Nia-Nia, Nizi and Mongbwalu; Haut-Uélé and Bas-Uélé receding; the
"Fleuve Congo Sans Ebola" river-corridor initiative and INSP's 11–12 September call to
strengthen preparedness in the Fluvial Corridor provinces.

*The official turning-point claim is logged but not adopted.* After a technical evaluation in
Kinshasa on 10 September the government and response team declared the epidemic "under control"
with the peak in the third week of August (Radio Okapi 11 Sep, Actualite.cd 12 Sep, AFP 13 Sep),
while AP and Al Jazeera on 11 Sep reported WHO calling the outbreak still out of control. The
reported series does not yet show a descent — the last three weeks are 516, 586, 593 — so the
claim is carried as a *raised probability of `peak_decline`* (§6) and as the 0.33 of model-average
weight left on the declining windows, not as an imposed turning point.

**No pharmaceutical effect is assumed.** Ervebo has reached ≈ 2,000 frontline workers, about 4%
of the 50,000 frontline doses, and **all of them in Tshopo and Bas-Uélé** — the two provinces
with the fewest cases — with a stock rupture suspending vaccination at Buta from 5 September;
Ituri frontline vaccination was only *planned to begin on 15 September* at Bunia. Ervebo is
licensed against *Zaire* ebolavirus and WHO states it is not known whether it protects against
Bundibugyo. INRB prophylactic and specific treatment started at the CTE of Isiro on 12 September
and Tshopo's experimental treatment covers 119 people. All of this is far too small and too late
to bend the national curve inside a 29-day window. Zero in-window efficacy is assumed, as the
brief requires and as the evidence supports.

---

## 5. Deliverable 3.1 — Numbers

Simulation: 200,000 paths of daily reported new confirmed cases,
`log μ(t) = α + β·τ(t) + step(t) + RW(t) + δ_asc·t`, where

* `(α, β, φ)` are drawn from the seven-window mixture (window drawn with its BMA weight, then a
  joint normal draw from that window's asymptotic posterior), plus `ε_level ~ N(0, 0.055)` on
  `α` and the completeness correction on `β`. `ε_level` is **wider than last round's 0.045**
  precisely because the cohort week is right-truncated and ~22% of its eventual reports have yet
  to arrive (§9) — the explicit late-reporting → numbers channel of Step 4;
* `τ(t) = 60(1 − e^{−t/60})` damps the fitted exponential (τ(29)/29 = 0.79). Damping is
  **lighter than the 2026-09-08 round's T = 42** because the two-component provincial
  reconstruction independently supports +2.3% to +4.7%/week, so heavy damping would erase a tilt
  the data support; it is retained at all because a 32%/week North Kivu rate is partly a
  case-finding level step and because North Kivu's own CFR is falling as ascertainment improves;
* `RW` is a latent random walk, σ = 0.020/day;
* `step` is a regime break: probability **0.24** (up from 0.22) of a growth-rate step of
  N(0, 0.016)/day at a uniformly chosen day 5–25 — the outbreak is genuinely bimodal this round,
  with an official peak declaration on one side and a surging province, a seventh province and a
  seeded 70,000-person displacement site on the other;
* `δ_asc ~ N(0.0000, 0.0050)/day` is **ascertainment drift** — in the reported path but **not**
  in the latent regime path used for 3.2. The mean is zero: North Kivu's 31–33% positivity on
  ~136 samples/day argues detection there can only improve (positive drift), while Ituri's
  positivity is falling on a stable denominator and Sud Ubangi reports nothing (negative drift);
* Observation layer: negative binomial with the window's φ, a shrunk day-of-week factor
  (empirical-Bayes shrinkage 0.5 toward 1, estimated on single-day intervals from 1 August:
  Mon 0.958, Tue 1.031, Wed 1.049, Thu 0.973, Fri 1.053, Sat 1.004, Sun 0.932), a 15%/week chance
  of a positive batch reconciliation (lognormal, median 13% of that week's baseline) and a
  6%/week chance of a downward harmonisation (~5.5%).

Deaths: `new_deaths(t) ~ NB(cfr_inc(t) · latent_cases(t−3))` with
`cfr_inc(0) ~ N(0.500, 0.045)` truncated to [0.36, 0.64], a slow log random walk (σ 0.005/day)
and a **case-mix drift** `δ_mix ~ N(0.0010, 0.0007)/day`. The lag is 3 days because **170 of the
249 confirmed deaths in the six days to 12 September (68.3%) were community deaths confirmed by
post-mortem swab** — for those the death *is* the detection event. 0.500 is the lag-deconvolved
recent ratio (trailing 7-day ratio 0.503, 14-day 0.487). The mix drift is the arithmetic of §4.1:
at the current mix (Ituri 49%, NK 45%, HU 5%) the incident ratio is
0.49(0.557) + 0.45(0.472) + 0.05(0.333) = 0.502; at the projected +4 mix (Ituri 27%, NK 68%,
HU 4%) it is 0.27(0.557) + 0.68(0.472) + 0.04(0.333) = 0.485. Deaths are driven by the **latent**
case path, not the reported one, so they do not inherit the case ascertainment drift — that is the
explicit channel through which the case-versus-death ascertainment gap moves the reported CFR
(§10.2).

**Result (medians; full intervals in the CSV).** Weekly-new medians are the differences of the
cumulative medians, so `cumulative = anchor + Σ weekly-new` holds exactly.

| | +1 (8 d) | +2 (15 d) | +3 (22 d) | +4 (29 d) |
|---|---|---|---|---|
| DRC new cases | **694** | 632 | 644 | 655 |
| DRC cumulative cases | 7,894 [7,775–8,069] | 8,526 [8,276–8,893] | 9,170 [8,755–9,810] | **9,825 [9,208–10,838]** |
| DRC new deaths | **341** | 308 | 311 | 316 |
| DRC cumulative deaths | 3,816 [3,743–3,909] | 4,124 [3,983–4,307] | 4,435 [4,218–4,736] | **4,751 [4,446–5,201]** |

(Square brackets are 90% intervals; 50% intervals are in the CSV.) The +1 increment covers
**eight** days; on a per-week basis the reported path runs 593 (current) → 607 → 632 → 644 → 655,
i.e. about **+2.5%/week** on average — close to the latent +2.97%/week, the difference being the
damping. Implied incident death:case ratio at each horizon 0.491 / 0.487 / 0.483 / 0.482 — inside
the [0.36, 0.64] band, declining exactly as the Ituri→North Kivu mix shift requires, and just
below `cfr_inc` because deaths lag cases in a rising epidemic. Cumulative CFR drifts
0.4826 → 0.4834 → 0.4837 → 0.4836 → **0.4836**: essentially flat with a hair of upward creep,
which is what an incident ratio slightly above the cumulative CFR produces.

**Uganda:** medians 0 new cases and 0 new deaths at every horizon, cumulative held at 20 / 2.
Upper bounds are deliberately not collapsed: hi90 on cumulative cases 21 / 22 / 22 / **23** and
on cumulative deaths **3** throughout, with weekly-new hi90 = 1. Simulated exceedance
probabilities: P(≥1 new case by +k) = 0.071 / 0.123 / 0.166 / **0.204**; P(≥1 new death by +k) =
0.030 / 0.055 / 0.077 / **0.098**. The death series carries an explicit **non-collapse floor**
(hi90 = anchor + 1 at every horizon) because the strict 95th percentile of a 3.0% event at +1 is
the anchor itself, and a degenerate interval would overstate confidence. The mechanical
"width must widen with horizon" rule is *not* applied to Uganda: its bound is a genuine
exceedance quantile of a rare re-importation, not a width, and forcing it to grow every week
would manufacture an interval the draws do not support. It is instead required to be
non-decreasing and never to collapse onto the anchor.

---

## 6. Deliverable 3.2 — Turning points

Regimes are classified on the **latent transmission path** (day-of-week factors, NB observation
noise, batch reconciliation and ascertainment drift all removed), because the deliverable asks to
separate reporting artefacts from real turns. The latent path is built on an extended grid
t = −12 … +29 so that the "now" window and the horizon windows use the same construction and
level uncertainty cancels exactly. Let `W_k` be the 7-day latent incidence ending at horizon k,
`W_now` the same window ending at the anchor, `x_k = ln(W_k/W_now)`, and `m_k = ĝ·τ(d_k)` the log
change the current regime delivers: **m = +0.0313 / +0.0555 / +0.0770 / +0.0961**
(ratios 1.032 / 1.057 / 1.080 / 1.101).

With `U = ln(1.05)` and `w_k = 0.60·(m_k + U)`:

| regime | rule | reading at +4 (latent weekly incidence relative to now) |
|---|---|---|
| `peak_decline` | `x_k ≤ −U` | ends **≤ 0.952** — a net decline: the epidemic has turned over |
| `plateau` | `−U < x_k ≤ m_k − w_k` | ends **0.952–1.009** — growth stops, no net decline |
| `continued_trend` | `m_k − w_k < x_k ≤ m_k + w_k` | ends **1.009–1.201** — today's mild-growth regime persists |
| `reacceleration` | `x_k > m_k + w_k` | ends **> 1.201** — decisively faster growth |

The partition is exhaustive and mutually exclusive by construction, and it implements the
endpoint rule the brief specifies (the *net* change at the end of +k, not the extreme touched;
up-then-down classifies as plateau). Because DRC's current regime is a high plateau tilted up,
`continued_trend` and `plateau` overlap semantically; `w_k = 0.60·(m_k + U)` keeps all four
regimes non-degenerate while letting `continued_trend` absorb ordinary regime-estimation
uncertainty. A floor of 0.01 is applied to every regime and the remainder renormalised, so no
regime is ruled out.

Deaths ride the **same** latent path convolved with the case→death detection-delay kernel — a
discretised gamma over lags 0–8 days with mean 3.5 d, the mixture of community deaths confirmed
by post-mortem swab (lag ≈ 0) and treatment-centre deaths a few days after confirmation. The
convolution both lags and *smooths*, which is why the death regime change comes out below the
case one at every horizon without any hand adjustment.

| DRC cases | +1 | +2 | +3 | +4 | | DRC deaths | +1 | +2 | +3 | +4 |
|---|---|---|---|---|---|---|---|---|---|---|
| continued_trend | 0.59 | 0.46 | 0.42 | 0.37 | | continued_trend | 0.68 | 0.49 | 0.43 | 0.39 |
| any_substantial_change | 0.41 | 0.54 | 0.58 | 0.63 | | any_substantial_change | 0.32 | 0.51 | 0.57 | 0.61 |
| plateau | 0.13 | 0.13 | 0.12 | 0.12 | | plateau | 0.05 | 0.09 | 0.10 | 0.10 |
| peak_decline | 0.07 | 0.15 | 0.18 | 0.21 | | peak_decline | 0.03 | 0.13 | 0.17 | 0.20 |
| reacceleration | 0.21 | 0.26 | 0.28 | 0.30 | | reacceleration | 0.24 | 0.29 | 0.30 | 0.31 |

Read plainly at +4: **P(latent incidence still at or above today's level) = 0.37 + 0.30 + 0.12 =
0.79**; P(net decline of more than 5%) = **0.21**. `reacceleration` (0.30) sits clearly above
`peak_decline` (0.21) at every horizon — the mirror image of the 2026-09-08 round, where a flat
median put the two within 0.01 of each other, and of the 2026-09-01 round, where a declining
median put `peak_decline` above. That asymmetry is the honest reading of a series that has risen
three weeks running while one province grows 32%/week. `peak_decline` is nevertheless
substantial (0.21 at +4) and rises steadily with horizon, which is where the official 10
September "peak passed" assessment, the Ituri decline, the ten zones at 21+ case-free days and
the US$1.3 bn plan are carried. Deaths carry a lower change probability than cases at every
horizon (0.32 / 0.51 / 0.57 / 0.61 against 0.41 / 0.54 / 0.58 / 0.63), as required; the gap is
widest at +1 because the ~3.5-day detection delay means the deaths of the next eight days are
largely already determined by cases that have occurred.

**Uganda** has zero current incidence, so `reacceleration` = P(a confirmed case falls inside the
14 days — one generation interval — ending at +k), `plateau` = P(a cluster appeared and had ended
by +k, the spec's up-then-down rule), and `peak_decline` is definitionally unreachable from zero
and sits at the 0.01 interior floor. Uganda cases: continued_trend 0.91 / 0.87 / 0.83 / 0.79,
reacceleration 0.07 / 0.11 / 0.11 / 0.11 (flat from +2 because the 14-day window saturates).
Uganda deaths carry a lower change probability than cases at every horizon (0.04 / 0.05 / 0.06 /
0.07), scaled by the conditional probability that an imported case dies.

---

## 7. Deliverable 3.3 — Spillover

Method after Chamla et al. 2026 (structure only): a daily Poisson importation hazard proportional
to DRC infectious prevalence, weighted per neighbour by proximity of active transmission ×
movement corridor × control/preparedness. Prevalence is taken from the **same simulated latent
paths** as §5 and divided by the **same `r_C` draws** as §8, so a path that reaccelerates — or
that has a lower reporting rate and therefore a larger true prevalence — raises its own
importation probabilities.

**Total calibration.** Zero land-border exportations to any of the nine in the whole outbreak
(the only realised land-border spillover was to Uganda in May–June; the two other exportations
were a medevac to Germany and an air traveller to France). Expressed in current-week-equivalent
exposure the outbreak has run 7,200 / 596 = **12.08 current-weeks**, so a Jeffreys Gamma(0.5,
12.08) posterior on the combined weekly hazard gives 0.0414/week and a 29-day P(any) ≈ 0.158.
That historical zero, however, accumulated almost entirely while transmission was confined to
Ituri and North Kivu — far from six of the nine neighbours. Three things changed this round:
Sud Ubangi (10 Sep) put a confirmed case on the **Ubangi river directly opposite the Republic of
the Congo and one province from CAR**; Bas-Uélé notified again on 11 Sep after more than ten days;
and the Sud-Ubangi case itself demonstrated that a traveller can cross two international borders
and a third of the country without interception. WHO's 2nd IHR EC report states that risk to
States Parties sharing land borders with transmitting provinces is "significant" and that "beyond
possible reintroduction into Uganda, the risk is highest for South Sudan". The combined 29-day
hazard is therefore uplifted to **Λ = 0.315** (from 0.290 last round), giving `ANY_NEIGHBOUR`
imported = **0.2702** at +4.

**Weights `w` (share of Λ) and controlled `Rc`.** `Rc` is anchored on the BDBV-specific readiness
scores in the 2nd IHR EC report (Q3 2026 WHO AFRO self-assessment, 11 domains): **Rwanda 94%,
Zambia 70%, South Sudan 65%, Angola 64%, Tanzania 53%, Republic of Congo 50%, CAR 38%; no data
for Burundi or Kenya**, cross-read against the medRxiv finding that readiness gaps are largest in
South Sudan, Burundi and CAR.

| neighbour | w (prev) | Rc | why |
|---|---|---|---|
| South Sudan | 0.355 (0.400) | 0.80 | still the top land-border risk (WHO), borders Ituri and Haut-Uélé, Ariwara–Aru–Mahagi corridor to West Nile; **weight cut** because Haut-Uélé is flat-to-receding (4.3/day), Aru/Ariwara/Mahagi are silent, and a Uganda–South Sudan cross-border health security agreement was signed 7 Sep. Readiness 65% but concurrent mpox, cholera, measles and polio outbreaks |
| Rwanda | 0.165 (0.165) | 0.25 | unchanged: North Kivu is the growing province and Lubero/Kayna extend transmission down the Butembo–Goma axis; Bujumbura–Goma corridor traffic passes the same way. Offset by readiness 94%, the best of any neighbour |
| **Rep. of the Congo** | **0.150 (0.100)** | 0.60 | **the round's largest change** — Sud Ubangi is now affected, on the Ubangi opposite Likouala; the index case travelled Lisala→Sud-Ubangi **by boat**; Congo-River barge traffic from Kisangani (Tshopo) continues; INSP called on 11–12 Sep for preparedness in the Fluvial Corridor provinces and "Fleuve Congo Sans Ebola" exists for exactly this risk. Readiness 50% |
| Central African Republic | 0.120 (0.105) | 0.90 | **weight raised**: Bas-Uélé notified a confirmed case on 11 Sep after >10 days, IOM's SitRep 17 flags high risk to the Haut-Mbomou and Mbomou prefectures given transmission in Haut-Uélé and Bas-Uélé, and Sud Ubangi/Nord-Ubangi sit on the CAR frontier. Detection weakest of any neighbour (readiness 38%); WHO notes CAR was not even included when its modelled estimates were calculated |
| Kenya | 0.060 (0.065) | 0.30 | no DRC land border; Northern Corridor trucking through Uganda — >3,000 crossings a day at Busia, where screening runs only 08:00–18:00 (WHO Kenya, 10 Sep) |
| Burundi | 0.058 (0.060) | 0.65 | borders South Kivu (1 cumulative case, ended in May); IFRC names the Bujumbura–Goma, Bujumbura–Kivu and Bujumbura–Entebbe corridors; no readiness score, flagged among the largest gaps |
| Tanzania | 0.047 (0.050) | 0.50 | borders South Kivu; IOM DTM records travellers leaving Ituri for Tanzania; readiness 53% |
| Zambia | 0.025 (0.028) | 0.40 | no affected province adjacent; readiness 70% |
| Angola | 0.020 (0.027) | 0.45 | no affected province adjacent; readiness 64% |

**Local transmission.** `P(≥1 onward case | importation) = 1 − (1 + Rc/k)^{−k}` with k = 0.18
(Althaus 2015; Lloyd-Smith 2005 for the law): 0.276 at Rc 0.90, 0.263 at 0.80, 0.233 at 0.60,
0.145 at 0.25. This is then delayed by the generation interval — the importation must occur early
enough for a secondary infection to occur inside the horizon — using the distribution of the
*first* of `Rc/P(≥1)` offspring infection times, `1 − (1 − F(t))^m` with F the gamma CDF
(mean 15.3, sd 9.3), integrated over importation time across the window.

| | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| South Sudan imported | 0.0290 | 0.0546 | 0.0802 | **0.1058** |
| South Sudan local | 0.0015 | 0.0067 | 0.0132 | 0.0199 |
| Rwanda imported | 0.0136 | 0.0257 | 0.0381 | **0.0506** |
| Rep. of the Congo imported | 0.0124 | 0.0234 | 0.0347 | **0.0462** |
| CAR imported | 0.0099 | 0.0188 | 0.0278 | 0.0371 |
| Kenya imported | 0.0050 | 0.0094 | 0.0140 | 0.0187 |
| Burundi imported | 0.0048 | 0.0091 | 0.0136 | 0.0181 |
| Tanzania / Zambia / Angola imported (+4) | | | | 0.0147 / 0.0078 / 0.0063 |
| **ANY_NEIGHBOUR imported** | 0.0797 | 0.1461 | 0.2098 | **0.2702** |
| **ANY_NEIGHBOUR local** | 0.0038 | 0.0154 | 0.0309 | **0.0471** |

Bounds at +4: max 0.1058 ≤ ANY 0.2702 ≤ Σ 0.3053 ✓, and `ANY = 1 − Π(1−pᵢ)` is **recomputed from
the written 4-dp values**, so the identity holds on the file's own numbers ✓.

**Uganda (inside the affected set, so outside this CSV).** Zero re-importations in the 83 days
(11.86 weeks) since 2026-06-21 under the closed-border / screened-entry regime → Jeffreys
Gamma(0.5, 11.86) per week, uplifted **×1.65** (against ×1.55 last round) because both of the two
largest Uganda-bound corridors in the in-repo cross-border file now sit inside the surging focus:
**Kamango/Busunga** (1,308 daily passengers, Beni territory — Beni notified 9 cases on 11 Sep and
14 on 12 Sep) and **Mutwanga/Mpondwe** (1,047 daily passengers — Mutwanga notified on both days).
Partly offset by Uganda's new 21-day supervised quarantine for pupils arriving from DR Congo
(13 Sep). `λ ~ Gamma(0.5, scale 0.139)/week` ⇒ simulated P(≥1 by +k) =
**0.071 / 0.123 / 0.166 / 0.204**.

---

## 8. Deliverable 3.4 — Underreporting (nowcast at 2026-09-12)

### DRC cases

Three in-repo official anchors: the **WHO 2nd IHR Emergency Committee report** (28 Aug 2026,
indicators as of 12 Aug) states that "triangulation across multiple methods and data sources
further estimated that the **true size of the epidemic is 3 to 4 times larger** than reflected by
surveillance data" ⇒ `r_C ∈ [0.25, 0.333]`; Africa CDC's Yap Boum (21 Aug) put detection at
**30–40%** ⇒ [0.30, 0.40]; Africa CDC **restated on 2 September that the true number may be 3×
recorded** ⇒ 0.333. Their central values average 0.32. The prior is shrunk below that to
**`r_C ~ logNormal(ln 0.298, 0.30)`** for reasons that are specific to this week:

* the epicentre of new cases has moved to **North Kivu, where laboratory positivity is 31–33% on
  only ~136 samples a day** against Ituri's 10–16% on ~300 — a positivity gap that size is a
  direct statement that live cases there are being missed;
* the **seventh province transmits no surveillance data at all** (every Sud Ubangi alert
  indicator "not available" on 11 and 12 Sep), and its index case crossed two international
  borders and a third of the country undetected;
* only **53.2% of investigated validated suspected cases were isolated or transferred** during
  31 Aug–6 Sep (WHO), so nearly half of the investigated suspects never entered the care system;
* post-mortem ascertainment is failing even at controlled points: of five bodies intercepted at
  Ituri points of control on 12 Sep, **three passed without any swab**;
* IHR EC: ~13 listed contacts per case, only ~20% of cases found through listed contacts, ~40%
  ever linked to a chain; US CDC puts up to 80% of new cases outside known contacts.

Against these, North Kivu's *improving* ascertainment (cumulative CFR 64.9% → 61.9% in a week,
incident ratio now 0.472, below Ituri's 0.557) and Ituri's falling positivity are the reasons the
prior is not pushed lower still.

### DRC deaths — community-death arithmetic

With `s` the share of confirmed deaths that are community deaths confirmed by post-mortem swab,
`D_f` facility (CTE) deaths fully ascertained and `a_c` the ascertainment of community deaths,
reported community deaths = `s/(1−s)·D_f` regardless of `a_c`, true deaths =
`D_f(1 + s/((1−s)a_c))`, so

> **`r_D = a_c / (a_c(1−s) + s)`.**

From the INSP daily community/CTE split, the six days to 12 September: 31/41, 19/43, 29/39,
31/49, 32/39, 28/38 ⇒ **170/249 = 0.683**; over the fortnight 360/513 = 0.702. `s ~ N(0.695,
0.035)`. Swab yield `~ N(0.600, 0.080)` (Ituri death-alert operations 18–21 Aug gave 0.624;
the 12 September point-of-control figure was 40% in Ituri and 50% nationally). Alert capture
`~ Beta(8.5, 5.5)` (mean 0.607), held down by the documented refusals of post-mortem sampling in
Butembo/Katwa and the 42 Ituri bodies untested in early September. `a_c = capture × yield`
(mean 0.364) ⇒ `r_D ≈ 0.364/(0.364·0.305 + 0.695) = 0.452`.

### Joint reweighting

The two are reweighted by the requirement that the implied **true CFR** `= 0.4826 · r_C/r_D` be
plausible for BDBV. The prior is now anchored on the **meta-analysed benchmark rather than a
range**: EClinicalMedicine's BDBV evidence map (3 Sep 2026) gives a pooled CFR of **32.8%
(95% CI 25.8–40.2)** over 1,593 probable or confirmed cases, with the BMC Infect Dis scoping
review's 25–51% and CDC MMWR's 25–50% as the outer envelope. Prior: logNormal(median 0.340,
σ 0.25) truncated to [0.20, 0.60], the median lifted marginally above 0.328 for very poor care
access.

| country | metric | reporting_rate | underreporting_rate | factor |
|---|---|---|---|---|
| DRC | cases | **0.306** [0.263–0.356] (90% 0.211–0.438) | 0.694 | **3.27** [2.81–3.80] (90% 2.28–4.73) |
| DRC | deaths | **0.446** [0.389–0.505] (90% 0.312–0.590) | 0.554 | **2.24** [1.98–2.57] |
| Uganda | cases | **0.895** [0.848–0.926] (90% 0.757–0.947) | 0.105 | **1.12** |
| Uganda | deaths | **0.602** [0.546–0.638] (90% 0.443–0.661) | 0.398 | **1.66** |

Implied true DRC burden at the anchor: **≈ 23,500 cases** (50% CI 20,200–27,400; 90% CI
16,400–34,100) and **≈ 7,800 deaths** (50% CI 6,900–8,900), true CFR **0.334** (50% CI
0.291–0.384; 0.331 implied by the published median rates) — inside the 25.8–40.2% meta-analysed
range, and the case multiplier 3.27× sits squarely inside WHO's stated 3–4× and just above
Africa CDC's 3×.

**Uganda** is anchored on a hard in-repo datapoint rather than a hidden-chain prior alone:
**WHO's weekly external situation report 12 records 20 confirmed cases and 2 confirmed deaths
*plus 1 probable case and 1 probable death* — 21 total cases and 3 total deaths.** So the
confirmed counts already fall short of the officially recognised burden by at least one case and
one death, capping `r_C ≤ 20/21 = 0.952` and `r_D ≤ 2/3 = 0.667`. Further hidden cases
`H ~ Gamma(1.1, 1.7)` (mean 1.9) give `r_C = 20/(21+H)` and `r_D = 2/(3 + H·CFR_true)` with
`CFR_true ~ N(0.26, 0.09)`. Deaths score much worse than cases in Uganda purely because the
denominator is 3: one unrecognised death moves the ratio far more than one unrecognised case.
`reporting_rate` never reaches 1.0 (hi90 0.947 for Uganda cases). **Uganda underreporting ≤ DRC
underreporting at every one of the five quantiles, for both metrics** ✓.

---

## 9. Deliverable 3.5 — Late reporting (cohort week ending 2026-09-13)

**Cohort convention.** The cohort is the **occurrence week** — cases that truly became cases in
the week 7–13 September — not the publication week. This is the only reading under which "that
week's *true* cases" is meaningful, and it is what makes 3.5 distinct from 3.4: `ρ₀` absorbs
onset-to-confirmation delay as well as publication completeness. It also means the published
increments are not predicted to be revised downward: the DRC series is a confirmation-date
cumulative, so late arrivals show up as extra cases in *later* published weeks, which is exactly
what the batch-reconciliation term in §5 does.

Structure follows Höhle & an der Heiden. With `ρ_k` the share of the cohort's *eventual* reports
in the published national stream by the end of horizon k,

`unreported_this_week = 1 − ρ₀·r`,  `still_unreported_+k = 1 − ρ_k·r`,
`late_report_+k = (ρ_k − ρ_{k−1})·r`,

with `r` the **same reporting-rate draw as §8** — which is why 3.4 and 3.5 cannot double-count and
why `still_unreported_+4 → underreporting_rate` by construction.

`ρ₀` for DRC cases ~ N(0.700, 0.085): the anchor is Saturday 2026-09-12, so one of the cohort's
seven days (Sunday 09-13) is missing from the series altogether — 0.857 (six of seven days) ×
≈ 0.82 (onset-to-confirmation and reconciliation) ≈ 0.70. Deaths get `ρ₀ ~ N(0.672, 0.095)` — a
larger recoverable delay, matching WHO's 174/470 = 37% retrospective share for deaths against
272/839 = 32% for cases in the reconciliation week, and the block of Ituri treatment-centre
deaths still carried as "to be allocated", which grew **366 (5 Sep) → 387 (7 Sep) → 408 (8 Sep)**.
The weekly catch-up hazard is drawn per path (Beta with mean 0.55 for cases, 0.47 for deaths,
concentration 8, sd ≈ 0.17) — the deliverable asks explicitly to weigh fast lab catch-up against
a dragged backlog, and the in-repo evidence supports both simultaneously (25 active laboratories
with capacity above 3,180 samples/day, against Sud Ubangi transmitting nothing at all, Bas-Uélé
transmitting no point-of-entry report on 9 or 10 September, and Bas-Uélé case-management data
38% complete on 12 September). A residual `~ Beta(2, 60)` never closes. Uganda gets `ρ₀` 0.880
(cases) / 0.855 (deaths): the dashboard has been dormant since the end-of-outbreak declaration
("updated 49 days ago") but a new case would be announced immediately, as every case in May–June
was. For Uganda these are structural (conditional) quantities — the cohort week's true count is
almost certainly zero.

| | DRC cases | DRC deaths | Uganda cases | Uganda deaths |
|---|---|---|---|---|
| unreported_this_week | **0.787** [0.747–0.821] (90% 0.679–0.861) | **0.703** [0.653–0.749] | 0.224 | 0.497 |
| late_report +1 / +2 / +3 / +4 | 0.042 / 0.018 / 0.008 / 0.004 | 0.057 / 0.028 / 0.015 / 0.008 | 0.043 / 0.016 / 0.006 / 0.002 | 0.033 / 0.014 / 0.006 / 0.002 |
| still_unreported +1 / +2 / +3 / +4 | 0.745 / 0.727 / 0.719 / **0.716** | 0.647 / 0.618 / 0.604 / **0.595** | 0.181 / 0.166 / 0.160 / **0.158** | 0.464 / 0.451 / 0.445 / **0.443** |

Arithmetic check, DRC cases: 0.042 + 0.018 + 0.008 + 0.004 + 0.716 = 0.788 ≈ 0.787 ✓ (the
identity is enforced exactly on the medians in the writer; the residual here is 3-dp rounding).
The recoverable part is 0.787 − 0.716 = **0.071 of the week's true cases**, which is
0.071/0.306 = **23.2% of that cohort's eventual reports arriving after the week closed** — as it
must be when one of the seven days is not yet published, and still smaller than WHO's 32%
retrospective share for the exceptional batch week to 26 July. For deaths: 0.703 − 0.595 = 0.108,
i.e. 0.108/0.446 = **24.2% of eventual reports** arriving late, against WHO's 37% for that batch
week.

**A note on the intervals.** The two coherence identities are enforced *exactly on the medians*.
They cannot also hold column-by-column at the other quantiles while every row stays ascending,
because `late_report_fraction` is **negatively rank-correlated** with the two residual
quantities: a path with a high reporting rate has less permanently unreported but *more* to
backfill, so the q-th quantile of the residuals pairs with the (1−q)-th quantile of the
increment. The lo/hi columns are therefore the honest marginal quantiles of each quantity,
shifted onto the identity-consistent median; the validator checks the identities on the medians
and, at every quantile, the relations that are well posed (still ≤ unrep, still non-increasing,
late ≥ 0 and decaying, fractions in [0,1], still_+4 ≥ underreporting_rate).

---

## 10. Cross-deliverable coherence (Step 4)

1. **Numbers ↔ turning points.** The weekly-equivalent median rises 593 → 607 → 632 → 644 → 655,
   a high plateau tilted up ~+2.5%/week, and the latent regime is Rt ≈ 1.065. The rule's first
   clause therefore binds and is satisfied: `continued_trend + reacceleration` is high
   (0.80 at +1, 0.72 at +2, 0.70 at +3, **0.67** at +4) and `peak_decline` stays modest
   (0.07 → 0.21). The rule's second clause still gets its due — `plateau` is meaningful
   throughout (0.13 / 0.13 / 0.12 / 0.12) and `peak_decline` grows steadily, because the median
   path *flattens in rate* (+2.4%, +4.1%, +1.9%, +1.7% week on week) rather than accelerating.
   `reacceleration` (0.21 → 0.30) is above `peak_decline` (0.07 → 0.21) at every horizon, which
   is exactly what a rising median demands and is the reverse of the 2026-09-01 round.
   Both the median path and the regime probabilities come from the same simulated paths, so no
   turning point is imposed that the paths do not produce: the mild rise *is* the fitted current
   regime (§4.2), and the strong upside is not extrapolated because τ damps it and the two
   shortest windows carry only 0.24 of the mixture weight between them.
2. **Numbers ↔ underreporting.** The reporting rate is wide (DRC cases 90% CI 0.211–0.438, a
   2.08-fold span) and that width is carried into the numbers: the +4 cumulative increment 90%
   interval is [2,008, 3,638] around a median of 2,625, i.e. [0.76×, 1.39×]. The
   ascertainment-drift term (σ 0.0050/day, ±15% over four weeks) is the explicit channel by which
   detection uncertainty widens the reported-count intervals. The CFR path matches the
   case-versus-death ascertainment gap: `r_D/r_C = 0.446/0.306 = 1.458`, so the *reported* CFR
   must exceed the true CFR by about that factor. The true CFR implied by the two published
   median rates is `0.4826 × 0.306/0.446 = 0.331`, and 0.331 × 1.458 = 0.483 reproduces the
   observed reported CFR of 0.4826 to three decimals. (The median of the simulated true-CFR
   draws is 0.334 rather than 0.331 because a median of a ratio is not the ratio of the medians.)
   The forecast has the reported CFR essentially flat, 0.4826 → 0.4836, while the implied true
   CFR stays at 0.33 — the two moving parts (a rising North Kivu share, which *lowers* the
   incident ratio, and a mild epidemic growth, which *raises* the cumulative-versus-incident gap)
   very nearly cancel.
3. **Late reporting ↔ underreporting.** `still_unreported_+4` (DRC cases 0.716, deaths 0.595;
   Uganda 0.158, 0.443) is ≥ `underreporting_rate` (0.694, 0.554, 0.105, 0.398) **at every one of
   the five quantiles** and of the same order in every case — the median gap is +3.2% for DRC
   cases, +7.4% for DRC deaths, +11.3% for Uganda deaths and +50% for Uganda cases, where the base
   is small — because both are computed from the same `r` draw with `still_+4 = 1 − ρ₄·r` and `ρ₄`
   just short of 1. No backfill is counted as permanent undercount and no permanent undercount is
   counted as backfill.
4. **Late reporting ↔ numbers.** `unreported_this_week` is large (DRC cases 0.787) and ~23% of the
   cohort's eventual reports are still to arrive. That is the explicit reason (a) `ε_level` was
   raised from 0.045 to **0.055**, widening the near-term intervals — the 90% interval on the
   8-day increment is [575, 869] around 694, roughly −17%/+25%, about 1.7× the observed
   week-to-week variability of the reported series (sd of weekly log ratios ≈ 0.11); and
   (b) the completeness slope correction is *positive but small* (+0.0004/day, half of last
   round's +0.0008) — a positive correction is what an incomplete recent cohort demands, but the
   newest six days are already the highest of the last four weeks, so a larger correction would
   double-count the rise. Symmetrically, the recent dip (516 in the week to 30 August) is now
   bracketed by 586 and 593 and is read cautiously rather than extrapolated: three declining
   windows still carry 0.33 of the mixture weight.
5. **Spillover ↔ the rest.** Same affected set, same anchors, same hotspot read. The importation
   hazard is driven path-by-path by the *simulated latent prevalence* from §5 divided by the
   *same `r_C` draws* as §8, so a path that reaccelerates or that has a lower reporting rate
   raises its own spillover probabilities; the overall rise is why `ANY_NEIGHBOUR` at +4 goes from
   0.2510 last round to 0.2702 now even though another week of realised zero has accrued. The
   hotspot reads line up exactly with §4.1: Haut-Uélé flat at 4.3/day with Aru/Ariwara/Mahagi
   silent is why South Sudan's weight falls 0.400 → 0.355; the seventh province on the Ubangi and
   the boat leg of its index case are why the Republic of the Congo's rises 0.100 → 0.150;
   Bas-Uélé's 11 September notification and IOM's Haut-Mbomou/Mbomou flag are why CAR's rises
   0.105 → 0.120; and the same two North Kivu corridors — Kamango/Busunga and Mutwanga/Mpondwe,
   the two largest in the in-repo cross-border file, both inside the surging focus — are the
   ×1.65 uplift on the Uganda re-importation hazard, which is the same 0.204 expressed in
   Uganda's `reacceleration` probability (0.11 at +4) and in its numbers upside (cumulative cases
   hi90 23, deaths hi90 3).
6. **Calibration feedback from the previous round.** The 2026-09-08 round put the +1
   (2026-09-13) cumulative case median at **7,267**, 50% [7,203, 7,342], 90% [7,125, 7,479]; the
   realised value through 2026-09-12 is **7,200** and, adding a Sunday at the shrunk day-of-week
   factor (0.932 × 85.7 ≈ 80), ≈ **7,280** — inside the 50% interval, just above the median.
   Deaths: median **3,483**, 50% [3,449, 3,519]; realised 3,475 + ≈ 40 ≈ **3,515** — also inside
   the 50% interval and above the median. Both metrics therefore came in slightly *above* the
   central path for the second round running, which is why this round keeps a positive central
   growth rate (+2.97%/week against +2.45% a week ago), damps more lightly (T = 60 against 42)
   and puts `reacceleration` clearly above `peak_decline` — while still holding 0.33 of the
   model-average weight on the declining windows so the rise is not over-extrapolated in the
   other direction.

---

## 11. Self-check

`reasoning/2026-09-15_all-forecast-full_validate.py` runs **1,400 checks — all pass**: header
strings; row counts (16 / 40 / 8+8 / 6 / 18 per country or neighbour); `forecast_date`,
`anchor_date`, `days_from_anchor` and `horizon_date` identical across all five files, with every
horizon date verified to be a Sunday and exactly 8/15/22/29 days from the anchor; interval
ordering `lo90 ≤ lo50 ≤ median ≤ hi50 ≤ hi90` on every banded row; non-negative integers,
`cumulative = anchor + Σ weekly-new` exactly, `cumulative lo90 ≥ anchor`, DRC 90% widths widening
with horizon, no cumulative hi90 collapsed to the anchor and no weekly-new hi90 collapsed to
zero, incident death:case ratio in [0.36, 0.64] and cumulative CFR in [0.42, 0.52] at every
horizon; regimes summing to 1 with `continued_trend + any_substantial_change = 1`,
`any_substantial_change = plateau + peak_decline + reacceleration`, death change ≤ case change at
every horizon, and every probability strictly interior; spillover non-decreasing with
`local ≤ imported`, `max ≤ ANY ≤ Σ` and `ANY = 1 − Π(1−pᵢ)` to 4 dp on the file's own values;
underreporting transform coherence (`1 − rate`, `1/rate`) quantile by quantile with Uganda ≤ DRC
at all five quantiles and `reporting_rate` hi90 < 1.0; late-reporting identities exact on the
medians, `still ≤ unrep`, monotone `still_unreported` and decaying `late_report` increments at
every quantile, fractions in [0, 1], and `still_+4 ≥ underreporting_rate` at every quantile and
of the same order; plus the Step-4 cross-deliverable relations of §10 checked numerically.

Every outbreak figure in this document traces to a file under `data/`; every method or parameter
brought from outside is cited in §1.2 with its URL and date.
