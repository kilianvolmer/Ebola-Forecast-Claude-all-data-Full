# 2026 Bundibugyo virus disease (DRC) — combined five-deliverable forecast, 2026-10-06

One pass, one shared frame, one Monte Carlo. All five CSVs are read off the same 100,000
simulated paths and the same reporting-rate draws, so the Step-4 coherence relations hold
structurally rather than by hand-adjustment.

| deliverable | file | rows |
|---|---|---|
| 3.1 numbers | `forecasts/all/numbers/2026-10-06_full.csv` | 16 |
| 3.2 turning points | `forecasts/all/turning_points/2026-10-06_full.csv` | 40 |
| 3.3 spillover | `forecasts/all/spread/2026-10-06_full.csv` | 80 |
| 3.4 underreporting (nowcast) | `forecasts/all/underreporting/2026-10-06_full.csv` | 6 |
| 3.5 late reporting (backfill) | `forecasts/all/future_underreporting/2026-10-06_full.csv` | 18 |

Code (re-runnable, seed `20261006`, pure standard-library Python — no numpy in this environment):

* `reasoning/code/2026-10-06_all-forecast-full_fit.py` — series integrity, shared frame,
  day-of-week factors, negative-binomial log-linear trend fits over eight nested windows plus
  two short "local" level-only fits, growth→R, weekly aggregation, provincial decomposition,
  community-death and laboratory indicators. Writes `…_fit.json`.
* `reasoning/code/2026-10-06_all-forecast-full_model.py` — the shared 100,000-path Monte Carlo
  that produces all five deliverables, plus the CFR deconvolution, the reporting-rate
  importance resampling, the late-reporting scenario draws and the spillover calibration.
  Writes `…_draws.json`. Every judgment call is a named parameter in its `P` block.
* `reasoning/code/2026-10-06_all-forecast-full_write_csv.py` — CSV writer (rounding and
  coherence enforcement only; **no forecast value is typed in**).
* `reasoning/code/2026-10-06_all-forecast-full_validate.py` — **1,203 automated checks, all pass.**
* `reasoning/code/2026-10-06_all-forecast-full_score_prior.py` — scores the 2026-09-29 round
  against what the series has since recorded (§11).

---

## 1. Sources

### 1.1 Outbreak data — in-repo only (no current-outbreak figure is taken from the web)

| file | what was taken |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | INSP SitRep daily national cumulative confirmed cases / deaths, 2026-05-14 → **2026-10-02** (**8,442 / 4,080**). Verified strictly monotone in both metrics over the whole series (`…_fit.py` prints `non-monotone steps: [] []`). This is the **only** source of the forecast targets. |
| `data/processed/DRC_numerical_data_daily_metadata.json` | provenance of the series (INRB-UMIE/BDBV2026-Data mirror of the INSP SitRep processed CSVs); confirms `latest_date 2026-10-02`, `latest_value 8442 / 4080`, and that SitRep N°141 (reporting day 2026-10-01, PDF dated 02-10-2026) was the fallback used for the last grid read. |
| `data/spread-summaries/spread_summary.json` | INSP SitRep **N°126–141** (reporting days 2026-09-17 → 10-02): daily national new confirmed cases with provincial splits, community-death / intra-CTE death splits, per-province cumulative confirmed cases and deaths, health-zone status (81 location records). Cumulative totals reconcile **exactly** with the daily CSV on every reporting day 09-27 → 10-02 (8,116/3,924; 8,171/3,954; 8,224/3,982; 8,300/4,018; 8,376/4,042; 8,442/4,080). |
| `data/context-summaries/context_summary.json` | national laboratory volume and positivity by day, contact-follow-up rates with denominators, alert-cascade counts, investigation→referral gap, point-of-entry indicators, safe-burial swab performance, treatment-centre occupancy, security/strike constraints, Africa CDC's health-zone quiescence counts. |
| `data/npi-summaries/npi_summary.json`, `data/pharma-summaries/pharma_summary.json` | vaccination counts and coverage by province, compassionate-vaccination roll-out, treatment-centre construction, trial enrolment status. |
| `data/processed/uganda/numerical_data_uganda_{cases,numerical_values}.csv` + `…_metadata.json` | Uganda MoH dashboard snapshot as of **2026-07-28** ("Updated 70 days ago"): 20 confirmed cases, 2 deaths, 15 imported, 5 local; last confirmed case **2026-06-21**; 821/831 contacts completed 21-day follow-up. Used only for the Uganda spillover hazard. |
| `data/raw/bdbv2026_mobility_data/data/cross-border-movements/processed/cross_border__poe_passengers__static.csv` + `data/processed/README_bdbv2026_mobility_data.md` | Uganda-bound point-of-entry passenger volumes by DRC health zone (snapshot 2026-05-18): Kamango/Busunga 1,308 daily, Mutwanga/Mpondwe 1,047, Mahagi/Goli 593, Aru/Vurra 566, Ariwara/Odramacaku 448, Boga/Ntoroko 264, Binza/Busanza 131. |
| `data/raw/bdbv2026_mobility_data/data/osrm/processed/osrm__travel_time__static.matrix.csv` | road travel times between health zones. Used for the Rwanda re-weighting: **Kayna → Goma 148.6 min**, Lubero → Goma 205.8, Butembo → Goma 243.3, Beni → Goma 293.6, Alimbongo → Goma 290.6. |
| `data/raw/bdbv2026_mobility_data/data/{IDP,flowminder,flowminder_short_trips}` | displacement and relocation matrices; used qualitatively for the relative neighbour weights. |
| `data/web_research/{flexible,effectiveness,acceptance,other_findings}_summary.json` | WHO 2nd IHR EC report (28 Aug 2026) 3–4× under-ascertainment and the BVD readiness self-assessment scores; Africa CDC detection 30–40%; EClinicalMedicine pooled CFR; IOM DTM South Sudan flow monitoring (8 points, 119,986 movements in August 2026, published 28 Sep 2026); ACAPS 28 Sep 2026 indirect-impact report; contact-tracing reporting discrepancies. |
| `forecasts/all/*/2026-09-29_full.csv`, `reasoning/2026-09-29_all-forecast-full.md` | the previous round, used **only** as a prior and for calibration feedback (§11). |

**One in-repo inconsistency, recorded and not used.** The 2026-09-29 round documented that
`national_suspected_cases_in_isolation` is mis-parsed on 2026-09-23/24/25 (it carries the
*samples analysed* figures 453/446/474). That column is not used here. `…_fit.py` also records
that `national_cumulative_suspected_cases` stops on 2026-08-04 and
`national_cumulative_suspected_deaths` on 2026-07-11, which is why the "suspected cases never
tested" channel in 3.4 cannot be computed directly (§8, *signals I could not assess*).

**Internal disagreement noted:** INSP's own published contact-follow-up comparators fail to
reconcile with its surveillance section on 2026-09-28, 09-29 and 10-02 (the 2 Oct report quotes
73.1% as both the day's and the previous day's rate, while the key messages say "73,1 vs 80,3%"
and the 1 Oct report published 81.3%). The *case and death* series carries no such discrepancy —
every daily increment 09-27 → 10-02 equals the SitRep's own published daily total.

### 1.2 Methods and parameters — web (cited; **method / parameter only**, accessed 2026-10-06)

| source | used for |
|---|---|
| Wallinga & Lipsitch, *Proc R Soc B* 274:599 (2007) — <https://royalsocietypublishing.org/doi/10.1098/rspb.2006.3754> | `R = (1 + r·Tg/κ)^κ` with a gamma generation interval, `κ = (Tg/sd)² = 2.707` |
| WHO Ebola Response Team, *NEJM* 371:1481 (2014) — <https://www.nejm.org/doi/full/10.1056/NEJMoa1411100> | generation/serial interval mean **15.3 d, sd 9.3 d** |
| Nash et al., *Lancet Infect Dis*, 7 Aug 2024 — <https://www.thelancet.com/article/S1473-3099(24)00374-8/abstract> | pooled EVD serial interval 15.4 d, incubation 8.5 d, **symptom-onset-to-death 9.3 d** — the shape of the onset→post-mortem-confirmation delay in 3.5 |
| Lloyd-Smith et al., *Nature* 438:355 (2005) — <https://www.nature.com/articles/nature04153> | negative-binomial offspring law, `P(no onward case) = (1 + R/k)^−k` |
| Althaus, *Lancet Infect Dis* 15:507 (2015) — <https://www.thelancet.com/journals/laninf/article/PIIS1473-3099(15)70135-0/fulltext> | EVD offspring dispersion **k = 0.18** |
| Höhle & an der Heiden, *Biometrics* 70:993 (2014) — <https://academic.oup.com/biometrics/article-abstract/70/4/993/7419962> | reporting-triangle nowcasting under right truncation — the `ρ_k` structure in 3.5 |
| Hörmann, *Insurance Math. Econom.* 12:39 (1993) | PTRS transformed-rejection Poisson sampler (needed because numpy is unavailable) |
| Chamla et al., *Lancet Infect Dis*, 25 Jun 2026 — <https://www.thelancet.com/journals/laninf/article/PIIS1473-3099(26)00320-8/fulltext> | **structure only** for 3.3: daily Poisson importation hazard = infectious prevalence × mobility × control. Its 12-week probabilities are used only as a *relative ranking* prior, never as levels |
| medRxiv preprint, 28 Jul 2026 — <https://www.medrxiv.org/content/10.64898/2026.07.28.26359159v1.full> | rolling-origin evaluation of short-term forecast models on **this** outbreak: 80% predictive-interval coverage before recalibration was 66.7% (7-d cases), 41.0% (14-d cases), 33.3% (7-d deaths) — published intervals have been systematically **too narrow**. Acted on in §5 |
| epiforecasts *BVDOutbreakSize*, report **1 Oct 2026, data cut-off 27 Sep 2026** — <https://epiforecasts.io/BVDOutbreakSize/stable/> and release <https://zenodo.org/records/23073843> | independent real-time Bayesian renewal nowcast for the same outbreak: confirms the modelling structure (discrete-time renewal process on a daily grid over four provincial patches, joint fit of streams with stream-specific ascertainment, 1–4-week-ahead forecasts scored by CRPS against a persistence baseline). **No numeric level is taken from it** — the detailed national tables were not reachable at the cutoff (the `…/analysis` path returned 404) |
| WHO Disease Outbreak News **DON617**, published 25 Sep 2026, data as of 23 Sep 2026 — <https://www.who.int/emergencies/disease-outbreak-news/item/2026-DON618> | WHO's standing risk assessment: **very high** nationally, **high for bordering countries**, low for the rest of the African region and globally; notes that expansion into Dungu (South Sudan border) and Bulu "increases the risk of cross-border transmission". Used as the qualitative anchor for the spillover ranking, not for any level |
| MSF, "Ebola disease outbreak 2026: how MSF is responding", update **2 Oct 2026** — <https://www.doctorswithoutborders.org/latest/ebola-disease-outbreak-2026-how-msf-responding> | independent corroboration of the North Kivu shift: "the province now accounts for nearly 40 percent of all newly confirmed cases nationwide — up from 24 percent at the end of August", new hotspots emerging weekly, treatment capacity insufficient. Used as corroboration only; the share actually used (33.3%) is computed from the in-repo provincial splits |
| CDC MMWR, *Modeled Scenario Projections … Bundibugyo Virus, 2026* — <https://www.cdc.gov/mmwr/volumes/75/wr/mm7522e1.htm> | scenario framing: isolation coverage is the dominant lever on eventual outbreak size — the qualitative basis for tying the regime-step probability to the documented isolation/referral gap |
| EID (US CDC) early release, 16 Sep 2026 — <https://wwwnc.cdc.gov/eid/article/32/10/26-1175_article> | historical BDBV benchmark (Uganda 2007): Rt **1.55** pre-control / **0.50** post-control; adjusted CFR 31.4% / 25.1% |
| EClinicalMedicine BDBV evidence map, 3 Sep 2026 (in-repo record) | pooled BDBV CFR **32.8% (95% CI 25.8–40.2)** over 1,593 cases — the true-CFR prior in 3.4 |

No operational biological, laboratory, diagnostic, clinical or protocol content was sought,
opened, stored or used. Laboratory material enters only as **counts of samples analysed and the
share returning positive** — population-level surveillance indicators. The pharmaceutical
evidence enters only as coverage counts and the WHO/SAGE policy position.

---

## 2. Shared frame (Step 2) — identical in every CSV

* `forecast_date` = **2026-10-06**; information cutoff **2026-10-06T00:00:00Z**.
* `anchor_date` = **2026-10-02** (Friday) — the latest date on or before the cutoff on which the
  DRC series reports cumulative confirmed cases or deaths (INSP SitRep N°141). Derived in
  `…_fit.py` from the file, not assumed; the validator re-reads it from the CSV.
* Anchors: **8,442 confirmed cases / 4,080 confirmed deaths**; cumulative CFR **0.4833**.
* Horizons (first four Sundays strictly after `forecast_date`, verified by the validator):
  `+1` **2026-10-11** (**9** days from anchor), `+2` **2026-10-18** (**16**),
  `+3` **2026-10-25** (**23**), `+4` **2026-11-01** (**30**).
* `current_week_ending` = **2026-10-04** (the latest Sunday on or before `forecast_date`);
  `horizon_week_ending` = 2026-10-04 + 7k = the same four horizon dates.
* `country` = **DRC** everywhere. Neighbour set = the nine land-border neighbours
  **Angola, Burundi, Central African Republic, Republic of the Congo, Rwanda, South Sudan,
  Tanzania, Uganda, Zambia**, plus `ANY_NEIGHBOUR`. France and **Germany** (a medical evacuation
  to Frankfurt recorded in `spread_summary.json`) are isolated imported/medevac cases in
  countries with no DRC border and are therefore **not** neighbours; Kenya has no DRC border.
  Uganda **is** a neighbour — its May–July 2026 cases are importation precedent inside the
  spillover model, not a second forecast target.

---

## 3. Current state — the read that drives everything

### 3.1 The three-week decline has stalled and partly reversed

Weekly new reported confirmed counts, 7-day windows ending on the anchor weekday
(from `…_fit.py`, interpolating the three multi-day reporting gaps before 2026-08-06):

| week ending | 08-14 | 08-21 | 08-28 | 09-04 | 09-11 | 09-18 | 09-25 | **10-02** |
|---|---|---|---|---|---|---|---|---|
| new cases | 634 | 615 | 487 | 577 | 591 | 501 | 375 | **453** |
| new deaths | 356 | 334 | 256 | 272 | 303 | 239 | 176 | **228** |
| death:case | 0.561 | 0.543 | 0.526 | 0.471 | 0.513 | 0.477 | 0.469 | **0.503** |

Week-on-week: cases **+20.8%**, deaths **+29.5%**. Trailing per-day rates (cases / deaths):
28 d **68.6 / 33.8**, 21 d **63.3 / 30.6**, 14 d **59.1 / 28.9**, **7 d 64.7 / 32.6**. The
non-monotone ordering (14 d below both 7 d and 21 d) *is* the sawtooth: the week to 09-25 was
a trough and the week to 10-02 a rebound.

**This is not, by itself, a regime change.** Week-on-week ratios since 1 August have run
0.893, 1.185, 0.970, 0.792, 1.185, 1.024, 0.848, 0.749, **1.208** — a +21% week is about
1.2 sd of the historical weekly log-ratio. The residual sd of log weekly new cases about a
log-linear trend over the last eight complete weeks is **0.1249** (deaths **0.1390**), and the
eight-week slope is **−5.62%/week** for cases and **−7.64%/week** for deaths.

### 3.2 Who is driving it — the provincial decomposition

Daily provincial splits from SitRep N°129–141 (`…_fit.py`, table `DAILY`) and per-province
cumulative confirmed cases from the province records of `spread_summary.json`:

| province | 7 d to 09-26 | 7 d to 10-02 | longer-span daily rate |
|---|---|---|---|
| Ituri | 242 | **272** | 09-08→10-02: (6,370−5,461)/24 = **37.9/d**; 09-28→10-02: (6,370−6,218)/4 = **38.0/d** |
| North Kivu | 121 | **151** | 08-31→09-08: (1,093−868)/8 = 28.1/d; 09-08→09-20: (1,425−1,093)/12 = 27.7/d; **09-20→10-02: (1,657−1,425)/12 = 19.3/d** |
| Haut-Uélé | 24 | **24** | 09-20→10-02: (352−311)/12 = **3.4/d** |
| Tshopo | 4 | 5 | 09-21→10-02: (48−42)/11 = 0.5/d |
| Bas-Uélé | 3 | 1 | last confirmed case 2026-09-26 |
| Sud Ubangi | 1 | 0 | last confirmed case 2026-09-22 |

Read over spans long enough to survive the sawtooth, **Ituri has stopped declining and
flattened at ≈38 cases/day** (≈265/week, down from ≈406/week in mid-August), and **North Kivu
peaked in early-to-mid September (≈195/week) and is now running ≈135–150/week**. North Kivu's
*share* has risen (24% at the end of August → 33.3% of the 770 cases notified 09-20 … 10-02;
50% on 2 October alone, when it notified 33 against Ituri's 28 for the first time) because Ituri
fell faster — which is exactly what MSF's "nearly 40 percent … up from 24 percent" describes.
Haut-Uélé is flat, and Tshopo, Bas-Uélé and Sud Ubangi have gone quiet (INSP records a *lull*
in Tshopo and no confirmed case in Sud Ubangi in its key messages of 30 Sep, 1 Oct and 2 Oct).

**Geographic movement that matters for spillover.** North Kivu's active zone list now reaches
south into Lubero territory — Alimbongo, Kayna, Lubero, Musienene, Masereka, Kyondo, Biena,
Kalunguta — alongside Beni, Butembo, Katwa, Mabalako, Mutwanga and Oicha. On the OSRM matrix
**Kayna is 148.6 road-minutes from Goma** against 293.6 for Beni, so the epidemic's leading
edge has moved roughly half the road distance to the Rwandan border. Against that, Dungu (the
South Sudan–border zone) has been silent since **18 September** and Sud Ubangi since
**22 September**, and Africa CDC recorded on 29 September that **12 health zones had passed
42 days without a confirmed case and 13 more were between 22 and 42 days**.

### 3.3 The laboratory signal has turned the other way

National samples analysed and positivity, INSP daily (`context_summary.json`):

| day | 09-26 | 09-27 | 09-28 | 09-29 | 09-30 | 10-01 | **10-02** |
|---|---|---|---|---|---|---|---|
| samples | 422 | 270 | 380 | 328 | 474 | 452 | **323** |
| positivity | 18.5% | 18.1% | 14.5% | 16.2% | 16.0% | 16.8% | **20.4%** |

Mean **378.4 samples/day at 17.1% positivity**, against **429/day at 13.5%** in the week to
26 September — volume **−12%**, positivity **+3.6 points**. That is the mirror image of last
round's signal. A rise in positivity on a *smaller* denominator is the combination that says
the rise in reported cases is **not** a testing artefact — if anything, testing is failing to
keep up. North Kivu is the sharp end: 230 samples at 13.5% on 30 September, **116 samples at
28.4% on 2 October**, in the province with the highest cumulative confirmed CFR (59.1%).

### 3.4 What is pulling each way

* **Pulling down (a real decline).** Every one of the eight trend windows is negative in both
  metrics (§3.5). Ituri, 76% of the cumulative caseload, has fallen from 406 to 265 cases/week
  since mid-August. 12 health zones are past 42 days silent and 13 more past 22. Tshopo,
  Bas-Uélé and Sud Ubangi have stopped notifying. Alert verification recovered from 57.9% on
  30 September to **99.9%** on 2 October, and **100%** of validated suspects were investigated
  within 24 h on 29 September, 1 October and 2 October.
* **Pulling up (a stall or worse).** Testing volume is falling while positivity rises (§3.3).
  Only **207 of 405** investigated suspects (51.1%) were transferred to a transit or treatment
  centre on 2 October — about half left unreferred on the day of investigation. National contact
  follow-up swung 82.0% → 78.7% → 80.6% → 81.3% → **73.1%** over 28 Sep–2 Oct, with **North
  Kivu at 60.2%** (8,793 of 14,595) on 2 October. North Kivu held **103 of 364** hospitalised
  patients (28.3%) outside standards-compliant structures. In Ituri only **21 of 39** rings were
  opened (53.8%) on 2 October, INSP attributing the shortfall to missing teams at Komanda,
  Mangala and Mandima **and to a strike of the burial/IPC teams at Bunia**; 49 of 69 safe-burial
  alerts were acted on, 38 bodies swabbed and **10 left unswabbed** for want of inputs, teams or
  family consent. Africa CDC's infected-health-worker count stepped from 258 to **270** between
  29 September and 1 October. Haut-Uélé added a newly notifying zone (Rungu) and Bas-Uélé still
  has neither a standards-compliant treatment centre nor an ambulance.

### 3.5 Trend fit (`…_fit.py`)

Negative-binomial log-linear fits to interval increments (exposure = the sum of day-of-week
factors over the interval, so reporting gaps merge with their catch-up day), `t = 0` at the
anchor, the documented 2026-07-22 reconciliation interval (+369 cases, +236 deaths in one day)
excluded from every window.

| window start | n | cases level/day | cases growth/week | R | deaths level/day | deaths growth/week | R |
|---|---|---|---|---|---|---|---|
| 2026-07-13 | 76 | 67.85 | −1.91% | 0.958 | 33.04 | −2.73% | 0.941 |
| 2026-07-27 | 64 | 63.84 | −3.51% | 0.924 | 30.34 | −4.96% | 0.893 |
| 2026-08-03 | 59 | 61.15 | −4.86% | 0.895 | 28.90 | −6.41% | 0.862 |
| 2026-08-10 | 53 | 59.63 | −5.73% | 0.876 | 27.92 | −7.55% | 0.837 |
| 2026-08-17 | 46 | 60.57 | −5.14% | 0.889 | 28.68 | −6.57% | 0.858 |
| 2026-08-24 | 39 | 59.18 | −6.26% | 0.865 | 28.48 | −6.97% | 0.850 |
| 2026-08-31 | 32 | 55.90 | −9.21% | 0.803 | 28.37 | −6.98% | 0.850 |
| 2026-09-07 | 25 | 54.96 | −10.27% | 0.781 | 27.17 | −9.51% | 0.796 |

`R` from `r` uses Wallinga & Lipsitch with the NEJM/Nash generation interval (15.3 d, sd 9.3,
κ = 2.707). Every window is negative in both metrics, as last round — but **the two steepest
short windows now misfit their own endpoint badly**: they put the anchor level at 55–56
cases/day while the last four published days average **67.8/day** (dow-neutral 66.6/day). The
real shape is "decline, then flatten", which a single exponential cannot represent.

**Bayesian model averaging weights, flattened this round** (07-13 … 09-07):
**0.12 / 0.13 / 0.14 / 0.13 / 0.14 / 0.12 / 0.12 / 0.10**, against last round's 0.30 on the two
shortest alone. Reason: the short windows' endpoint miss above, plus the calibration record —
the 2026-09-15 and 09-22 rounds were biased high, the 09-29 round biased **low** (§11). Weighted
mean growth **−5.74%/week** (`b = −0.008449/day`), weighted level **60.54 cases/day**.

Corrections applied to the reported-count slope (per day, drawn independently per path):

* `trunc ~ N(+0.0003, 0.0010)` — the DRC series is a **confirmation-date** cumulative, so it is
  not right-truncated the way an onset-date series is; a late confirmation simply lands on a
  later published day. The residual is only the tendency of the newest days to be supplemented
  by reconciliation, and the explicit batch term carries most of that.
* `δ_asc ~ N(−0.0005, 0.0050)` — future ascertainment drift, **mean slightly negative** this
  round (last round: zero). Testing volume is down 12% with positivity up 3.6 points (§3.3),
  the referral gap is at 51%, contact follow-up fell to 73.1% with North Kivu at 60.2%, and the
  Bunia team strike cut ring opening to 53.8%. −0.0005/day is −1.5% over the 30-day window;
  the sd of 0.0050/day is ±15% at 1 sd and is the explicit channel by which detection
  uncertainty widens the reported-count intervals.

> **Reported regime used by the model: BMA ĝ = −5.74%/week (Rt ≈ 0.876), damped (§5) to an
> effective ≈ −4 to −5%/week over the window, with a central level of 62.98 cases/day.**

Both bracket the EID 2007 BDBV post-control benchmark (Rt 0.50) and unity, and are consistent
with the provincial decomposition (Ituri flat, North Kivu declining from its September peak,
Haut-Uélé flat, the rest quiescent).

### 3.6 Intervention effects in the window: none assumed, and the evidence supports that

* **Ervebo remains research/compassionate-protocol only.** WHO SAGE concluded on 19 August 2026
  that the evidence is insufficient for programmatic use against BDBV.
* **Coverage is tiny and frontline-only.** At 2 October: Ituri cumulative **817** persons
  vaccinated (86 on 30 September; none reported on 1 or 2 October), with INSP repeating every day
  that the frontline target "remains to be redefined" so no coverage rate can be calculated, and
  a **temporary Ervebo stock-out halting vaccination in Ituri on 30 September**; Bas-Uélé
  **1,147** persons = **8.7%** of its 13,202 target, with compassionate vaccination newly started
  at Aketi (1 Oct, 11 persons) and Viadana (2 Oct, 13 persons); **North Kivu not started**.
  Against ≈65 confirmed cases/day nationally this cannot move population transmission in 30 days.
* **Therapeutics have no read-out in the window.** No interim efficacy result for PARTNERS or
  EBO-PEP appears anywhere in the repository at or before the cutoff. Any survival benefit would
  act on the reported death:case ratio, and the `cfr_inc` random walk (σ 0.005/day) leaves room
  for it without asserting it.
* **Non-pharmaceutical response** is assumed to continue at *current, volatile* performance,
  which is already inside the fitted trend. The regime-step term (§5) carries a change in that
  performance in either direction.

---

## 4. Series integrity

No repair needed: strictly monotone in both metrics over 2026-05-14 → 2026-10-02
(`non-monotone steps: [] []`). The series has been continuous daily since 2026-08-06; the
earlier multi-day gaps (05-14→05-17, 06-11→06-13, 06-25→06-27, 06-27→06-29, 07-15→07-17,
07-27→07-30, 08-04→08-06) are handled by the exposure term in the fit. The **2026-07-22 batch**
(+369/+236 in one day) is the single excluded artefact; the largest single-day increment since
1 September is **99** (cases, 09-09) and **49** (deaths, 09-26), so no further batch has occurred.
Every daily increment from 09-27 to 10-02 equals the SitRep's own published daily total
(49, 55, 53, 76, 76, 66 = 375 = 8,442 − 8,067; deaths 23, 30, 28, 36, 24, 38 = 179 = 4,080 − 3,901),
and every death increment equals the published community + intra-CTE split.

Shrunk day-of-week factors (empirical Bayes, shrinkage 0.5 toward 1, single-day intervals from
1 August, normalised to sum to 7) — **cases**: Mon 0.964, Tue 1.001, Wed 1.051, Thu 0.984,
Fri 1.033, Sat 1.030, **Sun 0.936**; **deaths**: Mon 1.016, Tue 1.010, Wed 0.973, Thu 0.939,
Fri 0.994, Sat 1.035, Sun 1.033. Because they sum to 7, any 7-day window is day-of-week neutral —
which is why the realised 7-day mean and the day-of-week-neutral 7-day mean are both **64.714
cases/day** and **32.571 deaths/day** at this anchor.

---

## 5. Deliverable 3.1 — Numbers

100,000 paths of daily reported new confirmed cases over 2026-10-03 … 2026-11-01:

`log μ(t) = α + β·τ(t) + step(t) + RW(t) + log dow(t)`, with

* `(α, β, φ)` drawn from the eight-window mixture (window drawn with its BMA weight, then a joint
  normal draw from that window's asymptotic covariance via a 2×2 Cholesky), plus
  `ε_level ~ N(+0.0354, 0.090)` on α.
  **The level target is derived, not typed.** Three estimators of the current level:

  | estimator | value | weight |
  |---|---|---|
  | BMA fitted level at the anchor (embeds the eight-window trend) | 60.54/day | 0.30 |
  | realised day-of-week-neutral 7-day mean | 64.71/day | 0.45 |
  | mean of two short, trend-aware **local** log-linear fits: 14-day (level 67.36, +14.4%/wk) and 21-day (level 58.18, −5.3%/wk) | 62.77/day | 0.25 |

  `L0 = 0.30×60.54 + 0.45×64.71 + 0.25×62.77 = ` **62.98 cases/day** (= 441/week against an
  observed 453/week), so `ε_level` mean `= ln(62.98/60.54) − ½·0.090² = +0.0354`.
  The two local fits straddle precisely because the series sawtooths — the 14-day window spans a
  trough-to-peak and reads +14%/week, the 21-day window spans a peak-to-trough and reads −5%/week.
  Averaging them is the symmetric reading and stops the level being pinned to either. The weight
  on the realised 7-day mean is 0.45 rather than last round's 0.80, because last round's 0.80
  anchored on a **trough** week and under-forecast (§11); the sd is widened 0.070 → **0.090**
  because the three estimators themselves span 58–67 cases/day.
* `τ(t) = 60(1 − e^{−t/60})`, so τ(30)/30 = 0.78. Damping a *decline* means the decline flattens
  rather than accelerates — the conservative choice in an outbreak that has re-ignited four
  provinces and whose three-week decline has just stalled.
* `RW`: latent random walk, σ = **0.023**/day (0.020 last round), pinned at zero on the anchor.
* `step`: probability **0.32** (0.28 last round) of a growth-rate step ~N(0, **0.018**)/day
  beginning on a day drawn U[5, 25]. Raised because the decline has stalled, because only 51.1%
  of investigated suspects were referred on 2 October — the lever MMWR's scenario work identifies
  as dominant — and because North Kivu's own course has turned twice in six weeks.
* Observation layer: negative binomial with the window's φ (31–60 for cases, 32–47 for deaths),
  the shrunk day-of-week factor, a **10%/week** chance of an upward reconciliation (lognormal,
  median +8%) and a **6%/week** chance of a downward harmonisation (−5%).

**Deaths ride the same latent case path**: `new_deaths(t) ~ NB(cfr_inc(t)·Σ_l k_l μ(t−l)·dow_D(t), φ_D)`
with a discretised gamma kernel over lags 0–9, **mean 3.5 d, sd 2.9** (shortened from 3.8 because
**160 of the 228 confirmed deaths in the 7 days to the anchor — 70.2% — were community deaths
confirmed by post-mortem swab**; for those the death *is* the detection event). Kernel weights
0.167, 0.211, 0.177, 0.137, 0.101, 0.073, 0.052, 0.037, 0.026, 0.018. Pre-anchor lags use the
**day-of-week-neutral** observed daily cases, so the latent history is on the same scale as the
simulated latent μ.

`cfr_inc(0)` is **deconvolved, not assumed**: for each trailing window, Σdeaths ÷ Σ(kernel ⊛ cases)
over the observed daily series gives 7 d **0.5490**, 14 d **0.4819**, 21 d **0.4649**,
28 d **0.4803**. The blend is flattened to **0.25 / 0.30 / 0.25 / 0.20** (from 0.40/0.30/0.20/0.10)
because the 7-day value is a clear outlier: the lagged death:case ratio has run 0.511, 0.426,
0.423, **0.564** over the last four weeks. **`CFR0 = 0.4941`**, drawn per path as N(0.4941, 0.040)
truncated to [0.36, 0.64], with a log random walk (σ 0.005/day) and a case-mix drift
N(+0.0003, 0.0008)/day — **positive** this round, because North Kivu (cumulative confirmed CFR
**59.1%**) is taking a rising share of national cases while Ituri (46.0%) falls.

**Result (medians; all nine central intervals are in the CSV).**

| | +1 (9 d) | +2 (16 d) | +3 (23 d) | +4 (30 d) |
|---|---|---|---|---|
| **new** cases | **540** [412 – 697] | 398 [279 – 549] | 380 [248 – 562] | **366** [219 – 581] |
| cumulative cases | 8,982 [8,854 – 9,139] | 9,382 [9,146 – 9,670] | 9,765 [9,406 – 10,211] | **10,134** [9,640 – 10,771] |
| **new** deaths | **279** [216 – 354] | 200 [139 – 280] | 192 [124 – 284] | **184** [110 – 294] |
| cumulative deaths | 4,359 [4,296 – 4,434] | 4,559 [4,445 – 4,703] | 4,753 [4,578 – 4,976] | **4,938** [4,697 – 5,255] |

Brackets are 90% intervals. Exactly as the brief defines them, `new` at **+1** is the increase from
the anchor (exclusive) to the horizon (inclusive) — a **nine-day** bridging interval,
2026-10-03 … 10-11 — while `new` at **+2/+3/+4** is the increase over the **7 days ending** the
horizon. The two types are read off one joint distribution: on every path
`cumulative = anchor + Σ new daily`, so the cumulative medians step 8,982 → 9,382 → 9,765 → 10,134,
i.e. by 400 / 383 / 369, against 7-day `new` medians of 398 / 380 / 366 (medians do not add
exactly, which is why they differ by 2–3 cases).

On a weekly basis the median 7-day window path runs **453 (observed) → 418 → 398 → 380 → 366**,
ratios 0.923 / 0.952 / 0.955 / 0.963 — a continued but **flattening** decline averaging about
−5%/week, deliberately far shallower than the −9 to −10%/week the two steepest windows would
give. Deaths run **228 → 213 → 200 → 192 → 184** (ratios 0.934 / 0.939 / 0.960 / 0.958). Implied
incident death:case ratios on the written rows are **0.517 / 0.503 / 0.505 / 0.503**, inside
[0.36, 0.64] and straddling the observed 7-day 0.503 (deaths lag cases, so in a decline the
observed ratio sits above `cfr_inc` = 0.494; the model reproduces that uplift path by path).
Cumulative CFR drifts 0.4833 → 0.4853 → 0.4859 → 0.4867 → **0.4873**: a +0.4-point rise over
30 days, which is the North Kivu case-mix effect and nothing else.

**Interval width across horizons.** The **cumulative** 90% width runs **285 → 524 → 805 → 1,131**
for cases and **138 → 258 → 398 → 558** for deaths — roughly quadrupling from +1 to +4 — because
cumulative uncertainty *accumulates*: the level draw (sd 0.090), the across-window spread of β and
the ascertainment drift act like fixed multiplicative or slope errors that compound with elapsed
days, while the random walk grows as σ√t. The **new** 90% width behaves quite differently:
285 → 270 → 314 → 362 for cases and 138 → 141 → 160 → 184 for deaths. It *drops* from +1 to +2
simply because +1 spans nine days and +2 only seven, and thereafter grows slowly — on a log scale
the 7-day window's predictive sd widens 0.169 → 0.206 → 0.249 → 0.297 for cases (0.168 → 0.299 for
deaths), because a weekly total's dominant error components (the level draw, the window spread and
negative-binomial observation noise) are present at every horizon and do **not** accumulate; what
accumulates is only the random walk and the regime step. At `+1` the cumulative 90% interval equals
anchor + the `new` 90% interval at **every** quantile, which the validator checks at all 19 levels,
because there `new` *is* the from-anchor increment. Beyond +1 the quantiles of the cumulative are
**not** sums of the `new` quantiles — quantiles do not add — and the validator instead checks that
the cumulative **median** step matches the 7-day `new` median to within 6%.

---

## 6. Deliverable 3.2 — Turning points

**Regimes are classified on the REPORTED new-case and new-death curves**, never the cumulative
series, so reporting artefacts legitimately move them. Let `W_k` be the simulated 7-day reported
total ending at horizon k and `W_now` the **observed** 7 days ending at the anchor
(**453 cases, 228 deaths**); `x_k = ln(W_k / W_now)`.

`m_k` is the log change the **current regime alone** delivers: the deterministic damped path at
the mixture-mean growth of that metric's own fits, shifted by the model's expected current level
relative to the observed week (`SHIFT_C = ln(441/453) = −0.0272`;
`SHIFT_D = ln(0.4941×62.98×7 / 228) = −0.0457`):

| | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| `m` cases | −0.0751 | −0.1257 | −0.1707 | −0.2107 |
| `m` deaths | −0.0994 | −0.1561 | −0.2065 | −0.2514 |

`U`, the "net near-zero change" half-width, is **estimated from the data**: the residual sd of
log weekly new reported confirmed counts about a log-linear trend over the last eight complete
weeks — cases **0.1249**, deaths **0.1390**. A net change smaller than one week's typical
reporting noise is not a change in dynamics. Band half-width `w_k = max(0.60·(|m_k| + U), 0.09)`.

| regime | rule | cases: `W_k` band at +1 | at +4 |
|---|---|---|---|
| `peak_decline` | `x_k ≤ m_k − w_k` | ≤ 373 | ≤ 300 |
| `continued_trend` | `m_k − w_k < x_k ≤ m_k + w_k` | 374 – 474 | 301 – 449 |
| `plateau` | `m_k + w_k < x_k ≤ U` | 475 – 513 | 450 – 513 |
| `reacceleration` | `x_k > U` | > 513 | > 513 |

(Deaths, same construction on their own centres and their own `U`: peak ≤ 179 / 140, continued to
238 / 224, plateau to 262 at every horizon.) The partition is exhaustive and mutually exclusive —
`m_k + w_k = −0.4|m_k| + 0.6U < U` whenever `m_k < 0`, which holds at every horizon, and the code
carries an explicit guard — and it implements the **endpoint** rule: only the end of the window
is read, so an up-then-down path classifies by where it finishes. **Every one of the 100,000
paths is classified and the probabilities are the path weights in each cell. No median is
classified, and the probabilities come from the same predictive distribution as §5.**

| DRC cases | +1 | +2 | +3 | +4 | | DRC deaths | +1 | +2 | +3 | +4 |
|---|---|---|---|---|---|---|---|---|---|---|
| continued_trend | 0.53 | 0.54 | 0.54 | 0.52 | | continued_trend | 0.60 | 0.59 | 0.59 | 0.57 |
| any_substantial_change | 0.47 | 0.46 | 0.46 | 0.48 | | any_substantial_change | 0.40 | 0.41 | 0.41 | 0.43 |
| plateau | 0.12 | 0.12 | 0.12 | 0.12 | | plateau | 0.14 | 0.14 | 0.14 | 0.14 |
| peak_decline | 0.25 | 0.24 | 0.24 | 0.25 | | peak_decline | 0.16 | 0.17 | 0.17 | 0.19 |
| reacceleration | 0.10 | 0.10 | 0.10 | 0.11 | | reacceleration | 0.10 | 0.10 | 0.10 | 0.10 |

Read plainly: `continued_trend` — a continued shallow decline — remains the single most likely
regime throughout, but at 0.52–0.54 for cases it is **8 points flatter and more uncertain than
last round's story**, and `reacceleration` no longer falls with horizon (cases 0.10 → 0.11,
deaths flat at 0.10) as it did a week ago (0.19 → 0.14). `peak_decline` is now essentially flat
in k (0.24–0.25) instead of rising 0.22 → 0.30. That is what a stalled decline on rising test
positivity demands: the model no longer believes the fall is *accelerating*, only that it is
continuing. P(reported weekly cases at or below today's level at +4) = 0.25 + 0.52 = **0.77**;
P(a net rise of more than 13.3% — the `U`-threshold — at +4) = **0.11**. The probabilities are
**point-in-time and not monotone**, as the brief allows (cases `continued_trend`
0.53 → 0.54 → 0.54 → 0.52).

**Deaths differ from cases in three ways, all from their own series.** First, `U` is larger
(0.1390 vs 0.1249), because a 228-event week is noisier than a 453-event week; that widens the
plateau ceiling and pushes mass out of `reacceleration` into `plateau` (0.14 vs 0.12). Second,
their own fitted slope is steeper (−7.64%/week over eight weeks against −5.62% for cases), so
`m_D` is more negative and the `continued_trend` band is wider, giving 0.57–0.60. Third,
`peak_decline` is *lower* for deaths than for cases (0.16–0.19 vs 0.24–0.25), the reverse of last
round: the observed death week of 228 is itself a rebound off a 176 trough, so the left-tail
threshold sits further below the model's centre. None of this is imposed — each metric's regime is
computed from its own simulated series against its own observed `W_now`, its own fitted slope and
its own `U`.

---

## 7. Deliverable 3.3 — Spillover

Structure after Chamla et al. (**method only**): a daily Poisson importation hazard proportional
to DRC infectious prevalence, weighted per neighbour by proximity of active transmission ×
movement corridor × control/preparedness. Prevalence comes from the **same simulated paths** as
§5 and is scaled by the **same `r_C` draws** as §8:
`ψ(t) = [μ_C(t)/(453/7)] × (0.290/r_C)`, evaluated on the first **25,000** paths. A path that
reaccelerates — or one whose reporting rate is low and whose true prevalence is therefore larger —
raises its own importation probabilities, and a declining path lowers them.

**Calibration.** Two populations, because the realised record differs.

* *The eight non-Uganda neighbours:* **zero** confirmed exportations across the whole outbreak.
  Exposure expressed in current-week equivalents is 8,442 / 453 = **18.64 weeks**, so a Jeffreys
  Gamma(0.5, 18.64) posterior gives a combined weekly hazard of 0.0268. A geography uplift of
  **×1.75** takes it to **0.0470/week**. The uplift corrects for the fact that the accumulated
  event-free exposure was not accrued against today's map; it is trimmed from last round's 1.80
  because Dungu (South Sudan border) has been silent since 18 September and Sud Ubangi since
  22 September, while North Kivu has pushed south into Lubero territory.
* *Uganda:* the only neighbour with realised importations (15 imported + 5 local, 2026-05-15 …
  06-21), but **zero in the 103 days since**, during which cumulative DRC cases rose from 1,048 to
  8,442 — **16.32 current-week equivalents of event-free exposure** under Uganda's screening and
  supervised quarantine for arrivals from DRC. Jeffreys Gamma(0.5, 16.32) → 0.0306/week, uplifted
  **×1.50** to **0.0459/week**, because the two largest Uganda-bound corridors in the in-repo
  point-of-entry file (Kamango/Busunga 1,308 daily passengers; Mutwanga/Mpondwe 1,047) sit in
  North Kivu health zones that are still active (Beni 9 cases and Mabalako 3 on 2 October;
  Mutwanga's last case 1 October).

**Weights `w` (share of the eight-neighbour hazard) and controlled `Rc`.** `Rc` is anchored on the
BDBV-specific readiness self-assessment in the 2nd IHR EC report (Q3 2026, 11 domains): Rwanda
94%, Zambia 70%, South Sudan 65%, Angola 64%, Tanzania 53%, Republic of Congo 50%, CAR 38%;
no score for Burundi.

| neighbour | w (was) | Rc | why |
|---|---|---|---|
| South Sudan | **0.370** (0.400) | 0.80 | Haut-Uélé still 24 cases/week across Wamba, Pawa, Boma Mangbetu, Isiro, Rungu; IOM DTM recorded **119,986 movements across eight South Sudan flow-monitoring points in August 2026**; INSP's cross-border key message persists. Trimmed because **Dungu has been silent since 18 September** |
| Rwanda | **0.165** (0.115) | 0.25 | the largest change this round. North Kivu's active front has moved south into Lubero territory — **Kayna is 148.6 road-minutes from Goma** against Beni's 293.6 — while the province runs 33–50% of national notifications, 60.2% contact follow-up and 28.4% test positivity on a halved denominator. Held down by readiness 94%, the best of any neighbour, and by Goma having been silent since May |
| Republic of the Congo | **0.130** (0.150) | 0.60 | Congo-river barge traffic from Kisangani and the daily Fluvial-Corridor key message; trimmed because **Sud Ubangi's Bulu has notified nothing since 22 September** |
| Central African Republic | **0.125** (0.145) | 0.90 | Sud/Nord-Ubangi on the CAR frontier and Bas-Uélé (Viadana) adjacent; **weakest detection of any neighbour** (readiness 38%), which is why its `Rc` is the highest. Trimmed because Bas-Uélé's last confirmed case was 26 September |
| Burundi | **0.075** (0.065) | 0.65 | borders South Kivu (closed since May); Bujumbura–Goma corridor, which the southward North Kivu shift makes marginally more relevant; no readiness score, flagged among the largest gaps |
| Tanzania | **0.060** (0.055) | 0.50 | borders South Kivu; IOM DTM records travellers leaving Ituri for Tanzania; readiness 53% |
| Zambia | **0.040** | 0.40 | no affected province adjacent; readiness 70% |
| Angola | **0.035** (0.030) | 0.45 | no affected province adjacent; readiness 64% |
| *Uganda* | *own hazard* | 0.35 | its own realised control: 5 local cases from 15 importations, chain closed in five weeks, 821/831 contacts completing follow-up, outbreak declared over 28 July 2026 |

**Local transmission.** `P(≥1 onward case | importation) = 1 − (1 + Rc/k)^{−k}` with k = 0.18
(Althaus; Lloyd-Smith for the law): 0.276 at Rc 0.90 (CAR), 0.263 at 0.80 (South Sudan), 0.241 at
0.65, 0.232 at 0.60, 0.213 at 0.50, 0.202 at 0.45, 0.190 at 0.40, 0.177 at 0.35 (Uganda), 0.145 at
0.25 (Rwanda). The secondary confirmation must also fall inside the horizon: the lag from the
imported case's confirmation to the first secondary confirmation is drawn as the minimum of
`m = Rc/P(≥1)` gamma(15.3, 9.3) serial intervals, `F(t) = 1 − (1 − G(t))^m`, with m running 1.72
(Rwanda) to 3.26 (CAR).

| | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| Uganda imported | 0.054 | 0.093 | 0.128 | **0.161** |
| South Sudan imported | 0.021 | 0.036 | 0.051 | **0.064** |
| Rwanda imported | 0.009 | 0.016 | 0.023 | **0.029** |
| Rep. of the Congo imported | 0.007 | 0.013 | 0.018 | 0.023 |
| CAR imported | 0.007 | 0.012 | 0.017 | 0.022 |
| Burundi / Tanzania / Zambia / Angola imported (+4) | | | | 0.013 / 0.011 / 0.007 / 0.006 |
| **ANY_NEIGHBOUR imported** | 0.107 | 0.178 | 0.240 | **0.296** |
| **ANY_NEIGHBOUR local** | 0.004 | 0.017 | 0.033 | **0.048** |

**Dependence assumption for `ANY_NEIGHBOUR`.** It is **not** `1 − Π(1 − pᵢ)`. It is the simulated
probability that at least one neighbour is hit **on the same path**, so the nine hazards are
**positively dependent through two shared channels** — the common simulated DRC prevalence path
and the common `r_C` draw — and conditionally independent given those. That is the justified
assumption: what drives all nine together is how large the DRC epidemic actually is. The bounds
hold on the written 3-dp values: imported at +4, `max 0.161 ≤ 0.296 ≤ Σ 0.336`; local at +4,
`max 0.020 ≤ 0.048 ≤ Σ 0.051`. Every probability is floored at 0.001 — a rare event is not a zero —
and every series is non-decreasing in k with `local ≤ imported` at every horizon.

**Drivers I could not assess.** Current cross-border movement volumes (the in-repo point-of-entry
file is a static 2026-05-18 snapshot, so all corridor weighting rests on a 4½-month-old
denominator, and it covers **only** the Uganda frontier — there is no comparable file for South
Sudan, CAR, the Republic of the Congo or Rwanda, so those weights rest on affected-zone geography
and road travel time alone). Informal crossings, which by construction appear in no dataset.
Each neighbour's own **detection sensitivity** beyond a *self-assessed* readiness score, so a
"no importation" observation in CAR at 38% readiness is much weaker evidence than the same
observation in Rwanda at 94%. Any genomic linkage that would separate a true importation from
local re-emergence. And Uganda's own surveillance output since 28 July 2026 — the in-repo
dashboard snapshot is 70 days stale, so the "zero importations in 103 days" is an absence of
*reported* events, not a verified absence.

---

## 8. Deliverable 3.4 — Underreporting (present-state nowcast at 2026-10-02)

### Cases
Three official anchors, all in-repo: the **WHO 2nd IHR Emergency Committee report** (28 Aug 2026)
states the true epidemic is **3 to 4 times larger** than surveillance shows (⇒ r_C ∈ [0.25, 0.333]);
**Africa CDC** put detection at **30–40%** (21 Aug) and restated **3×** on 2 September. Prior:
`r_C ~ logNormal(ln 0.290, 0.30)`.

The median is **trimmed from 0.300 to 0.290** because this week's signals are, on net, mildly
negative for ascertainment:

* *Downward:* national testing volume fell **12%** (429 → 378 samples/day) while positivity rose
  **13.5% → 17.1%**, and North Kivu — now a third of all notifications — ran **28.4% positivity on
  116 samples** on 2 October; only **51.1%** of investigated suspects were referred that day;
  contact follow-up fell to **73.1%** nationally and **60.2%** in North Kivu; North Kivu notified
  only 39–43% of its expected community alerts on 29 Sep – 1 Oct; the Bunia team strike cut Ituri
  ring opening to 53.8%; Bas-Uélé validated 20 suspects on 2 October and transferred **none**.
* *Upward:* alert verification recovered to **99.9%** (2,492 of 2,493) on 2 October from 57.9% on
  30 September, **100%** of validated suspects were investigated within 24 h on 29 Sep, 1 Oct and
  2 Oct, alert volume holds at ≈2,500/day, and Bas-Uélé began analysing samples locally at Buta.

σ is held at 0.30 (from 0.29) because the two directions are now genuinely in tension again.

### Deaths — community-death arithmetic
With `s` the share of confirmed deaths that are community deaths confirmed by post-mortem swab,
`D_f` facility deaths fully ascertained and `a_c` the ascertainment of community deaths, reported
community deaths = `s/(1−s)·D_f` regardless of `a_c`, and true deaths = `D_f(1 + s/((1−s)a_c))`, so

> **`r_D = a_c / (a_c(1−s) + s)`**

From the INSP daily community/intra-CTE split over the 7 days to the anchor — 34/15, 18/5, 17/13,
22/6, 28/8, 19/5, 22/16 — `s = 160/228 = 0.702` (fortnight 253/381 = **0.664**); `s ~ N(0.690, 0.033)`.
This is a **material rise** from last round's 0.628 and it pushes `r_D` down. Swab yield
`~ N(0.600, 0.085)`, widened and anchored on 2 October's sharply divergent provincial performance
(North Kivu 51 of 51 alerts acted on with 51 bodies swabbed; Haut-Uélé 6 of 7; **Ituri 49 of 69
acted on with only 38 bodies swabbed**, 10 bodies left unswabbed at Mandima for want of inputs,
teams or family consent; Bas-Uélé 2 of 3 alerts with one swab and **no** safe burial at all).
Alert capture `~ Beta(8.8, 5.4)` (mean 0.620). `a_c` mean ≈ 0.372 ⇒
`r_D ≈ 0.372/(0.372·0.310 + 0.690) = 0.462`.

### Joint reweighting
The (r_C, r_D) pairs are reweighted by importance sampling so that the implied **true CFR**
`= 0.4833 · r_C/r_D` is plausible for BDBV: prior logNormal(median 0.330, σ 0.25) truncated to
[0.20, 0.60], anchored on EClinicalMedicine's pooled **32.8% (25.8–40.2)** over 1,593 cases and
cross-checked against the EID 2007 reanalysis (31.4% pre- / 25.1% post-intervention) and the
epiforecasts CFR prior (~33%). The weighted pairs are then systematically resampled to 100,000
equally weighted draws and shuffled onto the simulated paths, so §7 and §8 share one set of draws.

| metric | reporting_rate | underreporting_rate | factor |
|---|---|---|---|
| cases | **0.293** [0.253 – 0.339] (90% 0.205 – 0.418) | 0.707 [0.661 – 0.747] | **3.41** [2.95 – 3.95] (90% 2.39 – 4.88) |
| deaths | **0.460** [0.403 – 0.519] (90% 0.325 – 0.605) | 0.540 [0.481 – 0.597] | **2.17** [1.93 – 2.48] (90% 1.65 – 3.08) |

`underreporting_rate` and `underreporting_factor` are **exact** monotone transforms of the written
`reporting_rate` row, quantile by quantile with the bounds swapped — the writer computes them from
the rounded reporting-rate values, and the validator re-derives all 19 of each: e.g. cases
`underreporting_rate` lo90 = 1 − 0.418 = 0.582 ✓; `underreporting_factor` hi90 = 1/0.205 = 4.88 ✓.

**Implied true burden at the anchor: ≈ 28,800 cases and ≈ 8,870 deaths, true CFR 0.310** — inside
the 25.8–40.2% meta-analysed range and between the EID 2007 pre- and post-intervention benchmarks.
The case multiplier 3.41× sits inside WHO's stated 3–4× and above Africa CDC's 3×.

**Signals I could not assess.** No line list, no serosurvey, no capture–recapture and no published
onset dates, so nothing here is estimated from individual data. The
`national_cumulative_suspected_cases` column stops on **2026-08-04** and
`national_cumulative_suspected_deaths` on **2026-07-11**, so the share of suspected cases never
tested cannot be computed directly and is carried only through the alert-cascade narrative.
Care-seeking rates and access barriers are observed only indirectly (refusals of post-mortem
sampling at Mandima, a validated suspect at Epulu Zunguluka choosing to continue care at Mangina
rather than be transferred, confirmed cases found in a private clinic, a church and a reflexology
centre in Tshopo, the dispersal of the ~19,000-person Kigonze displacement site after 20 September).
No province-specific reporting rate can be estimated, which matters because North Kivu's
ascertainment is visibly worse than Ituri's.

---

## 9. Deliverable 3.5 — Late reporting (cohort week 2026-09-28 → 2026-10-04)

**The cohort is the eventually-reported set.** Per the brief, the cohort is "cases (by symptom
onset) and deaths (by date of death) in the 7 days ending `current_week_ending` **that will
eventually be reported as confirmed**", and the three quantities are *fractions of that cohort*.
`unreported_this_week = 1 − ρ₀`, `still_unreported_+k = 1 − ρ_k`, `late_report_+k = ρ_k − ρ_{k−1}`,
where `ρ_k` is the share of the cohort's eventual reports already in the published national stream
by the end of horizon-week k. Permanent under-ascertainment is **not** in here — it is 3.4 — and
the reporting rate enters only through the Step-4 check `r × ρ_k` (§10.3).

**Why `ρ₀` is small for cases.** The published series is a **confirmation-date** series and the
cohort is defined by **onset date**, so `ρ₀` is governed by the onset→confirmation delay against a
gap to the week's end that averages only 3 days (onsets spread Mon 09-28 … Sun 10-04). Note that
the anchor (2026-10-02) is **two days before** `current_week_ending`, so `ρ₀` is itself partly a
two-day-ahead nowcast. Over the 7 days to the anchor, **160 of 453 new case confirmations (35.3%)
were community deaths confirmed by post-mortem swab**, up from 32.2% last round, so the delay is a
mixture:

* living cases at confirmation (64.7%): gamma, mean drawn N(6.0, 1.2) d, cv 0.58 — onset →
  care-seeking → validation → laboratory, with only ~51% of investigated suspects referred on the
  day of investigation (§3.4);
* post-mortem confirmations (35.3%, `pm ~ Beta(14.1, 25.9)`, mean 0.353): gamma, mean drawn
  N(11.5, 1.8) d, cv 0.43 — onset → death (Nash et al.: **9.3 d**) → burial alert → swab → laboratory.

**Deaths recover far faster.** Death → confirmed-death report is short in this response: intra-CTE
deaths concern already-confirmed patients and appear the same day, and community deaths are
swabbed at the burial alert (North Kivu swabbed all 51 alerted bodies on 2 October). Gamma with
mean drawn N(3.2, 0.9) d, cv 0.85 — dispersed to cover shipment to out-of-province laboratories
(Bas-Uélé sent 18 samples to Isiro on 1 October with results still awaited) and the days when
Haut-Uélé transmitted no alert data at all (29 September) or South Kivu none (2 October).

**The dragged channel.** A share of each cohort does not follow the ordinary delay curve —
retrospective attribution and reconciliation, zones transmitting nothing, bodies that could not be
swabbed for want of a team. `ε_C ~ Beta(2.25, 22.75)` (mean 0.090) and `ε_D ~ Beta(2.42, 19.58)`
(mean 0.110 — larger, matching WHO's larger retrospective share for deaths), each catching up at a
weekly hazard `h ~ Beta(2.4, 5.6)` (mean 0.30): `ρ_k = (1 − ε)·F_k + ε·(1 − (1 − h)^k)`.

| | cases | deaths |
|---|---|---|
| `unreported_this_week` | **0.851** [0.817 – 0.878] (90% 0.751 – 0.907) | **0.546** [0.485 – 0.599] (90% 0.383 – 0.664) |
| `late_report` +1 / +2 / +3 / +4 | 0.510 / 0.229 / 0.060 / 0.015 | 0.432 / 0.053 / 0.015 / 0.009 |
| `still_unreported` +1 / +2 / +3 / +4 | 0.334 / 0.101 / 0.037 / **0.020** | 0.110 / 0.050 / 0.033 / **0.023** |

Scenario identity on the medians, cases: 0.510 + 0.229 + 0.060 + 0.015 + 0.020 = **0.834** against
`unreported_this_week` **0.851** — the 0.017 gap is exactly the approximation the brief
anticipates, because the identities hold **on every scenario** but the medians of five
positively- and negatively-correlated quantities do not add. Deaths: 0.432 + 0.053 + 0.015 +
0.009 + 0.023 = **0.532** against **0.546** (gap 0.014). At every quantile level
`still_unreported` is non-increasing in k and ≤ `unreported_this_week`, which the validator checks
row by row at all 19 levels.

**Right-truncation magnitude, delay shape and metric difference, all three weighed.** Truncation is
large for cases (only ~15% of the onset cohort is in the stream when the week closes) and moderate
for deaths (~45%). The shape is **fast-then-dragged** rather than uniformly slow: of the recoverable backlog
(`unreported_this_week − still_unreported_+4` = 0.831 for cases and 0.523 for deaths), **61%** of
cases and **83%** of deaths arrive inside week +1, and **89%** and **93%** within two weeks, with
a thin tail from the dragged channel. The metric difference is structural, not assumed: deaths are
detected at the moment they occur, cases several days after onset and — for **35.3%** of them,
more than last round — only at death.

**Signals I could not assess.** No reporting triangle (date of onset × date of report) is published
anywhere in the repository or in the public sources, so `ρ_k` is built from a delay **model**
calibrated on the observed post-mortem share and on published onset→death parameters rather than
estimated from a triangle. Province-specific delays cannot be separated, which matters because
Bas-Uélé and Sud Ubangi route confirmation through out-of-province laboratories. Nor can I observe
whether a reconciliation batch will land inside the window; that is carried by the 10%/week batch
term in §5, not here.

---

## 10. Cross-deliverable coherence (Step 4)

1. **Numbers ↔ turning points.** Both come from the *same* 100,000 paths. Every path's simulated
   7-day reported window at each horizon is classified into one of four regimes and the path
   weights are summed; no median is classified and no regime is imposed. The link is visible in
   the arithmetic: the median 7-day window path **453 → 418 → 398 → 380 → 366** sits inside
   the `continued_trend` band at every horizon (bands 374–474, 345–464, 321–456, 301–449), which is
   why `continued_trend` is the largest regime throughout (0.52–0.54); the +4 `peak_decline`
   threshold of 300 is 0.67 predictive log-sd below the +4 median (ln(300/366) = −0.199 against a
   +4 window sd of 0.297), which is why `peak_decline` is 0.25; and
   the `reacceleration` threshold of 513 is a **fixed absolute level** (453·e^U), which is why that
   probability stays near 0.10 even as the median path descends — the widening predictive spread
   exactly offsets the descending centre, and at +4 it slightly overtakes it (0.10 → 0.11).
2. **Numbers ↔ underreporting.** 3.1 forecasts **reported** counts, so ascertainment enters only
   through *change* in reporting over the window. **Near-stable ascertainment is assumed in the
   central case**: `δ_asc` has mean −0.0005/day (−1.5% over 30 days, §3.5) with sd 0.0050/day
   (±15% at 1 sd), which is the explicit channel by which detection uncertainty widens the
   reported-count intervals. The *level* of ascertainment (3.4) does not shift 3.1 at all; only its
   drift does. The reported death-to-case relationship is kept consistent with the **different**
   ascertainment of the two metrics: `r_D/r_C = 0.460/0.293 = 1.570`, so the reported CFR must
   exceed the true CFR by that factor — and indeed 0.4833 / 1.570 = **0.3078**, which matches the
   implied true CFR the underreporting draws produce (median **0.3103**) to within Monte Carlo
   error. The forecast holds the reported cumulative CFR at 0.4853 → 0.4873 across the four
   horizons; that +0.4-point drift is the North Kivu case-mix effect (§5) and is small enough to
   preserve the identity at every horizon.
3. **Late reporting ↔ underreporting.** They partition the missing reports by construction: 3.4 is
   `1 − r` (never arrives), 3.5 is `1 − ρ_k` (delay among those that do), and 3.5's fractions are
   of the eventually-reported cohort, so nothing is double-counted. The implied share of the
   cohort's **true** cases reported by +k, `r × (1 − still_unreported_+k)`, is

   | | week end | +1 | +2 | +3 | +4 |
   |---|---|---|---|---|---|
   | cases (r = 0.293) | 0.044 | 0.195 | 0.263 | 0.282 | **0.287** |
   | deaths (r = 0.460) | 0.209 | 0.409 | 0.437 | 0.445 | **0.449** |

   Each series rises monotonically and asymptotes just below its own reporting rate (0.287 vs
   0.293; 0.449 vs 0.460), the shortfall being the 2.0% / 2.3% of the cohort still in the dragged
   channel at +4. That is exactly the behaviour the partition requires, and it is plausible: four
   weeks after a case's onset, essentially all of the cases that will ever be confirmed have been.
4. **Late reporting ↔ numbers.** The DRC series is published by **confirmation date**, so the
   cohort's late confirmations are *already* part of the reported daily counts that 3.1 forecasts —
   they simply land on later published days. No separate backlog add-on is applied to 3.1, and that
   is the consistent treatment: 3.5 re-expresses the same flow on an onset-date basis. Two
   consequences are carried explicitly. First, the completeness correction in 3.1 is deliberately
   tiny (`trunc` mean +0.0003/day) and the upward batch term modest (10%/week, median +8%), so a
   positive slope correction and an explicit batch term do not double-count the same backfill.
   Second, **the recent dip is read in the light of 3.5 and is confirmed as real, not an artefact**:
   because the published series is confirmation-dated, the fall 591 → 501 → 375 was never a
   truncation artefact of the newest week, and the subsequent rebound to 453 is not a backlog
   arrival either — the last four published days (53, 76, 76 and 66) carry no single-day increment
   above 99, the threshold above which a reconciliation batch would be visible. What 3.5 does say
   is that the cases *with onset* in the current week are overwhelmingly still to appear (only
   ~15% of that cohort is in the stream), which is why the model's anchor level is not shrunk below
   the local estimators and why `ε_level` has sd 0.090.
5. **Spillover ↔ the rest.** Same anchor, same paths, same hotspot read, same `r_C` draws. The DRC
   trajectory enters each neighbour's probability twice. Through the shared daily prevalence factor
   `μ_C(t)/(453/7)`: the whole spillover surface falls as the §5 median path declines — the
   simulated `ANY_NEIGHBOUR` imported at +4 is **0.296** against **0.328** = 1 − exp(−(0.0470 +
   0.0459)·30/7), which the same hazards would give at a flat anchor prevalence. And through the
   geography weights, which are the §3.2 hotspot read
   verbatim: Rwanda rises from 0.115 to 0.165 because North Kivu's front has moved to within
   148.6 road-minutes of Goma while that province's detection is visibly weakest; South Sudan,
   the Republic of the Congo and CAR are trimmed because Dungu, Bulu and Viadana have all gone
   quiet; Uganda keeps the largest single probability because its border-facing North Kivu and
   Ituri zones (Beni, Mabalako, Mutwanga) are all still notifying. The turning points feed in
   through the same paths: a path classified `reacceleration` in §6 is a path with high prevalence
   in §7, so the ~0.10–0.11 reacceleration probability is the same upper tail that produces the
   upper part of the 0.296.

---

## 11. Calibration feedback from the previous round (`…_score_prior.py`)

The 2026-09-29 round (anchor 2026-09-26, **8,067 / 3,901**) put the `+1` increment to 2026-10-04
at a median of **440** cases, 90% [322, 570], and **215** deaths, 90% [156, 286]. The series now
runs to **2026-10-02** at 8,442 / 4,080, i.e. **+375 cases and +179 deaths in six days**. Adding
the two remaining days at the realised day-of-week-neutral 7-day mean times this round's shrunk
factors (cases 64.714 × (Sat 1.030 + Sun 0.936) = 127; deaths 32.571 × (1.035 + 1.033) = 67)
nowcasts 2026-10-04 at **8,569 / 4,147**, i.e. increments of **502 and 246**:

| | prior median | prior 90% | realised (nowcast) | percentile |
|---|---|---|---|---|
| cases, +1 new | 440 | [322, 570] | **502** | **79.7** |
| deaths, +1 new | 215 | [156, 286] | **246** | **78.1** |

Both inside the 90% interval but **biased low** — the opposite sign to the 2026-09-15 and
2026-09-22 rounds, which were biased high. On turning points, the prior round's realised +1 outcome
was a 7-day window of **453** against `W_now` 395 (ratio 1.147), which lands in its
`reacceleration` cell (> 445) — a bin it gave **0.19**, against 0.45 for `continued_trend`.

**What changed as a result:**

1. **The level is no longer shrunk onto the realised 7-day mean.** Last round put weight 0.80 on
   that mean, which happened to be a *trough*; this round the mean is a *rebound*, so the blend is
   three-way — BMA fit 0.30, realised 7-day mean 0.45, the average of a 14-day and a 21-day local
   fit 0.25 — giving L0 = 62.98/day, between all three.
2. **The BMA weights are flattened** from 0.30 on the two steepest short windows to 0.10–0.14
   across all eight, because those windows now misfit their own endpoint by 18–23%.
3. **The central decline is shallower**: about −5%/week on the median 7-day window path
   (453 → 418 → 398 → 380 → 366) against last round's −5.3%, but starting from a level ~7% higher,
   so the +4 cumulative-case median is **10,134** against the ≈9,880 the prior round's path would
   have reached on 2026-11-01. The direct comparison at the shared date 2026-10-11:
   prior +2 median 8,872 [8,633 – 9,124] vs this round's +1 median **8,982** [8,854 – 9,139].
4. **Intervals widened**: `ε_level` sd 0.070 → **0.090**, random-walk σ 0.020 → **0.023**,
   step probability 0.28 → **0.32** with step sd 0.016 → **0.018** — also responding to the
   independent rolling-origin finding that published 80% intervals for this outbreak covered only
   41–67%.
5. **Turning points re-balanced**: `peak_decline` no longer rises with horizon (0.24–0.25 flat for
   cases, against 0.22 → 0.30 last round) and `reacceleration` no longer falls (0.10 → 0.11,
   against 0.19 → 0.14); `continued_trend` is flattened to 0.52–0.54.
6. **The ascertainment-drift mean turned slightly negative** (0.0000 → −0.0005/day) now that the
   testing-volume rebound it had anticipated has reversed into a 12% contraction with rising
   positivity.
7. **3.4 and 3.5 moved with the community-death share**, which rose 0.628 → 0.690: `r_D` falls
   0.485 → 0.460 and the post-mortem share in the delay mixture rises 0.322 → 0.353.
8. **Spillover weights moved with the map**: Rwanda 0.115 → 0.165, South Sudan 0.400 → 0.370,
   RoC 0.150 → 0.130, CAR 0.145 → 0.125, geography uplift 1.80 → 1.75.

The round stops short of adopting the latest week's +20.8% as a new regime, because the weekly
log-ratio sd of 0.125–0.16 makes a single +21% week an ordinary fluctuation, because Ituri —
three-quarters of the caseload — is flat rather than rising, and because North Kivu's own
longer-span rate (19.3/day over 09-20 … 10-02) is below its early-September peak (28/day).

---

## 12. Self-check

`reasoning/code/2026-10-06_all-forecast-full_validate.py` runs **1,203 checks, all pass**:

* exact header strings on all five files; row counts **16 / 40 / 80 / 6 / 18**;
* `forecast_date`, `anchor_date`, `days_from_anchor` and `horizon_date` identical across every CSV
  that carries them, with the horizons re-derived as the first four Sundays strictly after
  `forecast_date`, `days_from_anchor` re-computed as 9 / 16 / 23 / 30 and `current_week_ending`
  verified to be the latest Sunday on or before `forecast_date`;
* the anchors re-read from `data/processed/DRC_numerical_data_daily.csv` (**8,442 / 4,080** at
  2026-10-02);
* ascending `lo90 ≤ … ≤ lo10 ≤ median ≤ hi10 ≤ … ≤ hi90` on every banded row of all three interval
  files;
* **numbers**: non-negative integers, cumulative ≥ anchor and non-decreasing across horizons at
  every quantile, `+1` cumulative = anchor + `+1` new at **all 19** quantiles, cumulative 90% widths
  widening with horizon for both metrics, the `+2..+4` 7-day `new` medians matching the cumulative
  median steps to within 6%, incident death:case in [0.30, 0.70] and cumulative CFR in [0.44, 0.53]
  at every horizon;
* **turning points**: `continued_trend + any_substantial_change = 1` and
  `any_substantial_change = plateau + peak_decline + reacceleration` **exactly** at 2 dp (the
  writer fixes `continued_trend` and absorbs the rounding residue in the largest of the other
  three), every probability in [0, 1] and written to exactly 2 dp;
* **spillover**: non-decreasing in k, `local ≤ imported` at every horizon,
  `max_i p_i ≤ ANY ≤ min(1, Σ_i p_i)` on the file's own 3-dp values for both events, the floor of
  0.001 respected, and the neighbour set exactly the nine land-border neighbours plus
  `ANY_NEIGHBOUR`;
* **underreporting**: `underreporting_rate = 1 − reporting_rate` and
  `underreporting_factor = 1/reporting_rate` with bounds swapped, re-derived at **all 19**
  quantiles for both metrics, `reporting_rate ∈ (0, 1]`, case reporting < death reporting;
* **late reporting**: fractions in [0, 1], `still_unreported ≤ unreported_this_week` and
  non-increasing in k at **every** quantile, horizon 0 carrying `horizon_week_ending` =
  `current_week_ending` and +k carrying `current_week_ending + 7k`, and the scenario identity
  holding on the medians to within 0.05 (actual gaps 0.017 cases, 0.014 deaths);
* plus the cross-deliverable relations of §10.2 and §10.3 — implied true CFR 0.310 inside
  [0.20, 0.60], and `r × (1 − still_+k)` rising monotonically to just below the reporting rate for
  both metrics.

Every current-outbreak figure in this document traces to a file under `data/`; every method or
parameter brought from outside is cited in §1.2 with its URL and date. No operational biological,
laboratory, diagnostic, clinical or protocol content was sought, opened, stored or used.
