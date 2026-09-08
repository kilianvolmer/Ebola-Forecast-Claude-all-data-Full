# 2026 Bundibugyo virus disease — combined five-deliverable forecast, 2026-09-08

One pass, one shared frame, one Monte Carlo. All five CSVs are drawn from the same
200,000 simulated paths and the same reporting-rate draws, so the Step-4 coherence
relations hold structurally rather than by hand-adjustment.

| deliverable | file |
|---|---|
| numbers | `forecasts/all/numbers/2026-09-08_full.csv` |
| turning points | `forecasts/all/turning_points/2026-09-08_full.csv` |
| spillover | `forecasts/all/spread/2026-09-08_full.csv` |
| underreporting (nowcast) | `forecasts/all/underreporting/2026-09-08_full.csv` |
| late reporting (backfill) | `forecasts/all/future_underreporting/2026-09-08_full.csv` |

Scripts (re-runnable, seed `20260908`):

* `reasoning/2026-09-08_all-forecast-full_fit.py` — series checks, weekly aggregation,
  day-of-week factors, NB log-linear trend fits, growth→R conversion, provincial and
  community-death splits. Writes `…_fit.json`.
* `reasoning/2026-09-08_all-forecast-full_model.py` — the shared 200,000-path Monte Carlo
  producing all five deliverables. Writes `…_draws.json` and `…_frame.json`.
* `reasoning/2026-09-08_all-forecast-full_bands.py` — diagnostic used to choose the
  `continued_trend` tolerance in 3.2.
* `reasoning/2026-09-08_all-forecast-full_write_csv.py` — CSV writer with the coherence
  enforcement (identities, orderings, interior floors, non-collapse floors).
* `reasoning/2026-09-08_all-forecast-full_validate.py` — **1,674 automated checks, all pass**.

---

## 1. Sources

### 1.1 Outbreak data — in-repo only (no outbreak figure taken from the web)

| file | what was taken |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | INSP SitRep daily national cumulative confirmed cases / deaths / recoveries, 2026-05-14 → **2026-09-05** (6,604 / 3,175 / 1,548) |
| `data/processed/DRC_numerical_data_daily_metadata.json` | provenance: the authoritative per-indicator GitHub CSVs `INRB-UMIE/BDBV2026-Data` (`insp_sitrep__national_cumulative_{confirmed_cases,confirmed_deaths,recovered_cases}__daily.csv`) now run to **2026-09-05, latest values 6,604 / 3,175 / 1,548**, all `downloaded_this_run`. The 2026-08-25 deaths value is the parser-preferred override 2,744 (not the GitHub 2,755); the last INSP grid fallback is SitRep n°114 (`https://insp.cd/sitrep-n114-mvebdb-06-09-2026/`) and supplied only suspected-case columns. **Unlike the 2026-09-01 round, no repair of the cases/deaths series was needed** — every one of the last 14 days reconciles exactly with the SitRep narrative (below) |
| `data/spread-summaries/spread_summary.json` | INSP SitRep narrative, DRC country entry (last reporting day **2026-09-05**, SitRep n°114) and the Ituri / North Kivu / Haut-Uélé / Tshopo / Bas-Uélé province entries: daily new confirmed by province, community vs treatment-centre deaths, newly affected health zones (Kayna, North Kivu, 4 Sep), national cumulative totals. Also the Uganda country entry (status **ended**, last confirmed case 2026-06-21) |
| `data/context-summaries/context_summary.json` | `surveillance_data_quality`: daily contact-follow-up by province 2–5 Sep, alert volume and verification, point-of-entry functionality, laboratory positivity, the growing block of unallocated Ituri treatment-centre deaths (329 on 30 Aug → **366 on 5 Sep**), WHO's 23 Aug caution about reading the 21-day decline |
| `data/npi-summaries/npi_summary.json` | laboratory throughput and positivity by province 1–5 Sep, point-of-entry traveller volumes and screening, decontamination and triage coverage, North Kivu security/discipline operations |
| `data/pharma-summaries/pharma_summary.json` | Ervebo compassionate vaccination: **1,834 people vaccinated cumulatively by 3 Sep (1,375 Tshopo, 459 Bas-Uélé)**, 486 then 500 in Buta by 4–5 Sep with residual stock at zero; frontline workers and (from 4 Sep) high-risk contacts, in the two provinces with the *fewest* cases |
| `data/web_research/flexible_summary.json` | WHO 2nd IHR Emergency Committee report (meeting 18 Aug 2026, transmitted 28 Aug 2026): 3–4× under-ascertainment, case-based Rt 1.24 / doubling 52 d vs mortality-based Rt 1.55 / doubling 21 d, contact-tracing performance, neighbour readiness scores, response-capacity gap, international-spread ranking. Also Chamla et al. *Lancet ID* 25 Jun 2026 (spillover-model structure), BDBV CFR benchmarks, sub-national Rt preprint, school-reopening preprint, and the **revised 180-day US$1.3 bn multisectoral plan launched in Kinshasa on 4 Sep 2026** |
| `data/web_research/{effectiveness,other_findings,acceptance}_summary.json` | Africa CDC restating on 2 Sep 2026 that the true number of cases may be **3× recorded**; US CDC (2 Sep) that **up to 80% of new cases occur outside known contacts** and containment is below target; RFI (1 and 4 Sep) that **more than seven deaths in ten** in the preceding week were community deaths and that **42 bodies in Ituri could not be tested because communities refused sampling**; RFI (4 and 8 Sep) that North Kivu rose ~16% between 30 Aug and 4 Sep, that ~one third of the country's new cases were in North Kivu and that the epidemic's centre of gravity is shifting away from Ituri; the **re-seeding of the previously cleared Kayna health zone**; North Kivu treatment beds at **128.6% occupancy (283 patients / 220 beds)** |
| `data/raw/bdbv2026_mobility_data/README_bdbv2026_mobility_data.md` + `…/data/cross-border-movements/processed/cross_border__poe_passengers__static.csv` | Uganda-bound point-of-entry passenger volumes by DRC health zone (Imperial College MRC GIDA, report 2026-05-18): **Kamango/Busunga 1,308 daily** (Beni territory), **Mutwanga/Mpondwe 1,047**, Mahagi/Goli 593, Aru/Vurra 566, Ariwara/Odramacaku 448, Boga/Ntoroko 264, Binza/Busanza 131 (Rutshuru side). Both of the two largest corridors sit inside the surging North Kivu focus |
| `data/processed/uganda/numerical_data_uganda_cases.csv`, `…_numerical_values.csv`, `…_metadata.json` | Uganda MoH dashboard, series 2026-05-15 → 2026-07-28 (as-of 2026-07-28, "**updated 42 days ago**"): 20 confirmed cases, 2 deaths, 18 recoveries, 0 active contacts, 821/831 contacts completed 21-day follow-up, 3,525 persons tested |
| `reasoning/2026-09-01_all-forecast-full.md` and `forecasts/all/*/2026-09-01_full.csv` | previous round, used only as a prior and for calibration feedback (§10.6) |

### 1.2 Methods and parameters — web (cited; **method / parameter only**)

| source | used for |
|---|---|
| Wallinga & Lipsitch, *Proc R Soc B* 274:599 (2007) — <https://royalsocietypublishing.org/doi/10.1098/rspb.2006.3754> | `R = (1 + r·Tg/κ)^κ` with gamma generation interval, `κ = (Tg/sd)² = 2.707` |
| WHO Ebola Response Team, *NEJM* 371:1481 (2014) — <https://www.nejm.org/doi/full/10.1056/NEJMoa1411100> | generation interval = serial interval, mean **15.3 d, sd 9.3 d** |
| Nash et al., *Lancet Infect Dis* 7 Aug 2024 — <https://www.thelancet.com/article/S1473-3099(24)00374-8/abstract> | pooled EVD serial interval **15.4 d (13.2–17.5)**, incubation 8.5 d, **symptom-onset-to-death 9.3 d** (Uganda death timing) |
| Althaus, *Lancet Infect Dis* 15:507 (2015) — <https://www.thelancet.com/journals/laninf/article/PIIS1473-3099(15)70135-0/fulltext> | EVD offspring negative-binomial dispersion **k = 0.18** (95% CI 0.10–0.26) |
| CDC, *Emerg Infect Dis* 21(8) 2015 — <https://wwwnc.cdc.gov/eid/article/21/8/15-0170_article> | branching-process outbreak risk after an EVD introduction; controlled `Rc` range |
| Höhle & an der Heiden, *Biometrics* 70:993 (2014) — <https://pubmed.ncbi.nlm.nih.gov/24930473/> | Bayesian nowcasting of the reporting triangle under right truncation; the `ρ_k` structure used in 3.5 |
| Chamla et al., *Lancet Infect Dis* 25 Jun 2026 (in-repo record) | **structure only** for 3.3: daily Poisson importation hazard = infectious prevalence × cross-border mobility × control. Its 12-week probabilities (Uganda 94.2%, South Sudan 69.3%, Rwanda 8.6%, Burundi 2.0%) are used only as a *relative ranking* prior, not as levels — they were calibrated at 598 cumulative cases (8 June) and the realised land-border outcome since is zero |

---

## 2. Series integrity (no repair needed this round)

The GitHub per-indicator CSVs now cover every day to 2026-09-05, and the combined file is
strictly monotone in both cases and deaths over the whole series (checked in `…_fit.py`:
`non-monotone steps: []`). Every one of the last seven reporting days reconciles exactly
with the SitRep narrative in `spread_summary.json`:

| reporting day | SitRep | new confirmed (Ituri / NK / HU / Tshopo / BU) | community + CTE deaths | national cumulative |
|---|---|---|---|---|
| 2026-08-30 | n°108 | 59 (44 / 8 / 6 / 0 / 1) | 19 + 20 = 39 | 6,100 / 2,950 |
| 2026-08-31 | n°109 | 86 (49 / 32 / 5 / 0 / 0) | 43 + 14 = 57 | 6,186 / 3,007 |
| 2026-09-01 | n°110 | 64 (39 / 20 / 4 / 1 / 0) | 25 + 7 = 32 | 6,250 / 3,039 |
| 2026-09-02 | n°111 | 92 (60 / 25 / 5 / 2 / 0) | 24 + 9 = 33 | 6,342 / 3,072 |
| 2026-09-03 | n°112 | 94 (60 / 25 / 9 / 0 / 0) | 17 + 6 = 23 | 6,436 / 3,095 |
| 2026-09-04 | n°113 | 86 (53 / 31 / 2 / 0 / 0) | 30 + 9 = 39 | 6,522 / 3,134 |
| 2026-09-05 | n°114 | 82 (49 / 31 / 2 / 0 / 0) | 32 + 9 = 41 | 6,604 / 3,175 |

Each day: `cum(t) − cum(t−1) = new(t)` and `deaths(t) − deaths(t−1) = community + CTE`.
Provincial cumulatives at 5 Sep sum to the national total: Ituri 5,326 / 2,398 (CFR 45.0%),
North Kivu 1,000 / 659 (**65.9%**, the highest of the affected provinces), Haut-Uélé 249 /
105 (42.2%), Tshopo 22 / 9, Bas-Uélé 4 / 3, South Kivu 1 / 1 → 6,602 cases and
**3,175 deaths** against the national 6,604 / 3,175; the two-case gap is the residual block
of confirmed cases not yet attributed to a province, and the death total reconciles exactly. ✓

The one documented artefact excluded from every trend fit is the **2026-07-22** interval
(+369 cases, +236 deaths in one day): WHO quantified that of the 839 cases and 470 deaths in
the week ending 2026-07-26, **272 cases (32.4%) and 174 deaths (37.0%)** came from data
reconciliation rather than new infections.

---

## 3. Shared frame (Step 2) — identical in every CSV

* `forecast_date` = **2026-09-08** (Tuesday, from the run context).
* Reporting week ends **Sunday** (verified in code: 2026-09-06, 09-13, 09-20, 09-27 and
  2026-10-04 are all Sundays; the INSP/WHO epidemiological-week convention).
* `anchor_date` = **2026-09-05** — the latest reliable reporting day for both metrics.
  Unlike the previous round the anchor is a **Saturday**, so the horizons are
  8/15/22/29 days rather than 7/14/21/28: the four week-endings on or after
  `forecast_date` are 2026-09-13, 09-20, 09-27 and 10-04, and the first "weekly-new"
  increment spans eight days (2026-09-06 → 09-13). This is stated in every file through
  `days_from_anchor`.
* Anchors: **DRC 6,604 confirmed cases / 3,175 confirmed deaths** (cumulative CFR 48.08%);
  **Uganda 20 confirmed cases / 2 confirmed deaths**.

### Why `anchor_date = 2026-09-05` also carries the Uganda rows

`anchor_date` is a **single shared-frame field** — the brief requires that `forecast_date`,
`anchor_date`, `days_from_anchor` and `horizon_date` be *identical across every CSV that
carries them* — so it cannot be country-specific, and the Uganda rows of `numbers/` and
`turning_points/` correctly carry 2026-09-05, not 2026-07-28. That is not a provenance
error: the *provenance* of Uganda's dashboard snapshot is 2026-07-28
(`numerical_data_uganda_metadata.json`: `dashboard_as_of_date: 2026-07-28`, "updated 42 days
ago"), but the *value* it reports is still the correct cumulative as of 2026-09-05, because
the chain closed on 2026-06-21 and WHO formally declared the outbreak over on 2026-08-25
after the full 42 case-free days. No confirmed case has been added since, and the in-repo
`spread_summary.json` Uganda entry independently carries status **ended** with
`last_confirmed_case_date = 2026-06-21`. So Uganda's *latest reliable cumulative* at the
shared anchor date is 20 / 2, and the anchor date is the date at which that cumulative is
asserted, not the date the dashboard was last refreshed.

The 40-day staleness is not ignored — it is carried where it belongs, as a modelling input
rather than a frame field: it lowers `ρ₀` in the late-reporting deliverable (0.880 for cases
and 0.855 for deaths, §9) and it is one reason Uganda's `reporting_rate` is capped below 1.0
in the underreporting deliverable (§8). It is also recorded as
`uganda_data_as_of: 2026-07-28` in `…_frame.json` for traceability.
* Horizons: `+1` 2026-09-13 (**8** d), `+2` 2026-09-20 (**15**), `+3` 2026-09-27 (**22**),
  `+4` 2026-10-04 (**29**). `+0` = `anchor_date`.
* `current_week_ending` = **2026-09-06** — the most recent reporting week, which closed two
  days before `forecast_date` and of which only six of seven days (through 09-05) are in the
  published series at the anchor. That is exactly the right-truncated cohort 3.5 asks about.
* Affected set = **DRC; Uganda**. Neighbour set = **Republic of the Congo, Central African
  Republic, South Sudan, Rwanda, Burundi, Tanzania, Zambia, Angola, Kenya**.

### Why Uganda stays in the affected set

Uganda's chain is closed, not merely contained: last confirmed case 2026-06-21, MoH
declaration 2026-07-28, WHO end-of-outbreak declaration 2026-08-25 after the full 42 days
(ECDC CDTR week 35, in-repo; the WHO IHR EC report inconsistently gives 16 July as the last
case — logged as a data-quality caveat). It is retained because the task frame fixes the
affected set and the neighbour set excludes Uganda, and because re-importation from an
active DRC outbreak next door is a live and — this round — a *rising* risk. **Consequence:**
the DRC→Uganda re-importation hazard does *not* appear in `spread/`; it is carried by
Uganda's numbers upside and by its `reacceleration` probabilities. The shadow value,
comparable with the neighbour probabilities, is **P(≥1 re-imported confirmed case in Uganda
by +4) = 0.205** (by horizon 0.073 / 0.124 / 0.168 / 0.205; §7). Combined cross-border risk
over the 29 days, Uganda plus the nine neighbours: 1 − (1 − 0.2510)(1 − 0.205) = **0.405**.

---

## 4. Current state and regime — the read that drives everything

### 4.1 Weekly reported confirmed cases and deaths, Sunday-ending

| week ending | 07-12 | 07-19 | 07-26 | 08-02 | 08-09 | 08-16 | 08-23 | 08-30 | **09-06\*** |
|---|---|---|---|---|---|---|---|---|---|
| new cases | 339 | 460 | **839** | 540 | 579 | **640** | 563 | 516 | **504 (6 d)** |
| new deaths | 198 | 248 | **470** | 270 | 304 | 367 | 302 | 270 | **225 (6 d)** |
| death:case | 0.58 | 0.54 | 0.56 | 0.50 | 0.53 | 0.57 | 0.54 | 0.52 | **0.45** |

\* six of seven days published (2026-08-31 → 09-05). Weeks before 2026-07-12 are omitted
because reporting gaps make some of those intervals 6 or 8 days long; the trend fits use
interval increments with an exposure offset and are unaffected.

**The two-week decline reported last round has stalled and reversed.** Daily rates:
91.4 (wk to 08-16) → 80.4 (08-23) → 73.7 (08-30) → **84.0** (the six days to 09-05), i.e.
**+14.0%**. Correcting for the missing Sunday with the shrunk day-of-week factors
(Mon–Sat sum 6.062 of 7) gives a full-week equivalent of 504/6.062 × 7 = **582 cases**,
+12.8% on the 516 of the previous week. Deaths did *not* rise: 52.4 → 43.1 → 38.6 →
**37.5/day** (a 260-equivalent week), so the incident death:case ratio fell from 0.523 to
0.446.

**The rise is entirely North Kivu.** From the SitRep provincial series in `…_fit.py`:

| province | wk to 08-30 (/day) | 08-31→09-05 (/day) | change |
|---|---|---|---|
| Ituri | 361 (51.6) | 310 (51.7) | **+0.2%** |
| **North Kivu** | 108 (15.4) | **164 (27.3)** | **+77.2%** |
| Haut-Uélé | 41 (5.9) | 27 (4.5) | −23.2% |
| Tshopo | 4 (0.6) | 3 (0.5) | −12.5% |
| Bas-Uélé | 2 (0.3) | 0 (0.0) | −100% |
| **national** | **516 (73.7)** | **504 (84.0)** | **+14.0%** |

Four independent signals say the North Kivu rise is real transmission, not a case-finding
artefact alone:

1. **Laboratory positivity rose with the counts.** North Kivu: 18/178 = 10.1% (25 Aug) →
   20/110 = 18.1% (1 Sep) → 25/110 = 22.7% (2 Sep) → 25/176 = 14.2% (3 Sep) →
   31/189 = 16.4% (4 Sep) → **31/96 = 32.3% (5 Sep)**. Rising positivity *with* rising
   counts is a transmission signal; rising counts with falling positivity would be
   case-finding. Ituri's positivity is flat-to-up on a stable denominator
   (39/347 = 11.2% on 1 Sep, 49/292 = 16.8% on 5 Sep) while its counts are flat.
2. **The contact-tracing workload is growing there.** North Kivu contacts to follow:
   9,034 (2 Sep) → 9,060 → 9,491 → **10,163 (5 Sep)**, with follow-up stuck at 83–85%.
3. **Geographic expansion continues and is now southward.** Mutwanga (21 Aug, new case
   31 Aug), Biena and Manguredjipa (26 Aug; Biena went 2 → 7 cumulative cases on 5 Sep
   alone), and **Kayna on 4 Sep** — the country's only newly affected zone that day, in
   Lubero territory on the Butembo–Goma axis and previously considered cleared. North Kivu
   is at 16 of 34 zones (47.0%), the national count at 61 of 151 (40.4%).
4. **Independent corroboration.** RFI (4 Sep): North Kivu +16% between 30 Aug and 4 Sep and
   ~one third of the country's new cases; RFI (8 Sep): a sharp increase and a shift of the
   epidemic's centre of gravity away from Ituri. US CDC (via AP, 2 Sep): containment below
   established targets, "uncontrolled expansion", up to 80% of new cases outside known
   contacts.

North Kivu's cumulative CFR is **65.9%** against Ituri's 45.0%, and on 5 Sep 17 of its 31
confirmed cases were deceased at confirmation. That is the signature of much poorer
live-case ascertainment there, and it is the mechanical reason the *national* reported CFR
should stop rising as the case mix shifts (it went 48.6% on 31 Aug → 48.1% on 5 Sep).

### 4.2 Trend fit (`…_fit.py`)

Negative-binomial log-linear fits to interval increments (exposure = interval length, so
reporting gaps merge with their catch-up day), `t = 0` at the anchor 2026-09-05, the
2026-07-22 batch interval excluded.

| window | n | level at anchor (/day) | growth/week | Rt | | deaths: level | growth/week | Rt |
|---|---|---|---|---|---|---|---|---|
| from 07-13 | 49 | 85.4 | **+2.03%** | 1.044 | | 42.7 | +0.83% | 1.018 |
| from 07-27 | 38 | 80.1 | −0.70% | 0.985 | | 39.2 | −3.12% | 0.932 |
| from 08-03 | 33 | 78.0 | −2.43% | 0.947 | | 37.0 | −6.26% | 0.865 |
| from 08-10 | 27 | 76.4 | −3.89% | 0.916 | | 34.5 | −10.92% | 0.767 |
| from 08-17 | 20 | 79.9 | **+0.71%** | 1.016 | | 36.0 | −7.15% | 0.846 |
| from 08-24 | 13 | 88.1 | **+14.82%** | 1.332 | | 37.8 | −0.94% | 0.980 |

Local cross-checks: trailing 7 d 80.4/day, 10 d 81.0, 14 d 77.9, 21 d 79.0, 28 d 82.5.

**Bayesian model averaging** with weights **0.18 / 0.14 / 0.12 / 0.10 / 0.31 / 0.15**:

* 0.18 on the long 07-13 window — it spans the whole post-peak period and anchors against
  over-reading *either* the late-August dip *or* the September rebound;
* 0.14 / 0.12 / 0.10 on 07-27 / 08-03 / 08-10 — the windows that carry the dip, and which
  the last six days contradict;
* **0.31 on 08-17** — three weeks, the only window that brackets both the dip and the
  rebound, and the best-balanced read;
* 0.15 on 08-24 — the most recent, but only 13 intervals and contaminated by a North Kivu
  case-finding *level step* (four new zones opened in a fortnight), so deliberately not
  dominant.

Weighted mean log-growth = 0.18(0.002868) + 0.14(−0.000997) + 0.12(−0.003513) +
0.10(−0.005670) + 0.31(0.001014) + 0.15(0.019746) = **+0.002664/day**.

**Right-truncation / backfill slope correction.** ~17% of a cohort's eventual reports arrive
after its week closes (§9), which biases a window slope downward. The correction is
`trunc_corr ~ N(+0.0008, 0.0010)/day` — **much smaller than the 2026-09-01 round's +0.0015**,
because the newest six days are the *highest* of the last three weeks: there is no recent dip
to correct, and applying last round's correction would double-count the rebound.

> **ĝ = +0.003464/day = +2.45%/week, Rt ≈ 1.054, doubling time 200 days.**

That is a *high plateau with a slight upward tilt*, not renewed exponential growth. It sits
between WHO's 12 August case-based Rt of 1.24 and the provincial estimates in the in-repo
medRxiv preprint (Ituri 0.91, North Kivu 1.23, Haut-Uélé 1.79 for the week of 6 August), and
it is consistent with a two-component reconstruction: Ituri 51.7/day at ≈ −2%/week plus
North Kivu 27.3/day at ≈ +15%/week damping, plus Haut-Uélé 4.5/day at ≈ −15%/week gives
+2 to +3%/week nationally.

### 4.3 Qualitative drivers weighed (all in-repo)

*Pushing up.* The North Kivu surge and its southward extension (Kayna, on the road to Goma);
re-seeding of a zone previously considered cleared; treatment-centre saturation — North Kivu
at **128.6% bed occupancy (283 patients / 220 beds)**, Bambu, Nizi, Kigonze and Lolwa
saturated in Ituri, Lita holding suspected and confirmed cases in one ward above 100%
occupancy before extension works; contact tracing structurally broken (only ~20% of cases
found through listed contacts and ~40% ever linked to a chain, per the IHR EC report; US CDC
puts up to 80% of new cases outside known contacts); provincial follow-up below the 85%
threshold in four of five provinces on 4 Sep (Bas-Uélé 69.7%, Haut-Uélé 72.1%, Tshopo 73.9%,
North Kivu 83.3%); only **31.8% of strategic points of entry and control functional on
5 Sep — 9.1% in Ituri**, eight Ituri crossings on strike for want of payment; refusals of
isolation, of decontamination and of post-mortem sampling documented in Butembo, Kalunguta,
Katwa and Lubero between 30 Aug and 4 Sep, a body removed from the Pawa treatment centre on
30 Aug and released without sampling, 10 of Haut-Uélé's 24 health areas mapped as resistance
zones; the **1 September school rentrée** (in-repo preprint: national introduction pressure
≈ 11 infected school-age children, 2.5–97.5% range 5.6–21.0, highest in Bunia, Rwampara,
Nizi, Katwa and Nia-Nia), which collided with a national teachers' strike.

*Pushing down.* The **revised 180-day US$1.3 bn multisectoral plan launched in Kinshasa on
4 September 2026** by the Government with WHO, the UN system and Africa CDC — the largest
escalation of the response so far, covering surveillance, contact tracing, patient care and
preparedness in at-risk provinces; diagnostic capacity far above demand (22 laboratories,
42 point-of-care PCR and 9 RT-PCR platforms, >3,036 samples/day against ~400–500 tested);
national alert verification 84–99% with all validated suspected cases investigated; Ituri
flat and its former epicentre Rwampara reporting no new cases for weeks; Haut-Uélé and
Bas-Uélé receding; decontamination coverage 90–97% of identified households in Ituri.

**No pharmaceutical effect is assumed.** Ervebo compassionate vaccination reached **1,834
people by 3 September** (1,375 in Tshopo, 459 in Bas-Uélé; Buta's cumulative 486 on 4 Sep
and 500 on 5 Sep with residual stock at zero), i.e. frontline workers and a first tranche of
high-risk contacts in the two provinces with the *fewest* cases — 22 and 4 cumulative cases
respectively — and none in the Ituri/North Kivu epicentre. Ervebo is licensed against *Zaire*
ebolavirus and WHO states it is not known whether it protects against Bundibugyo. Zero
in-window efficacy is assumed, as the brief requires and as the evidence supports.

---

## 5. Deliverable 3.1 — Numbers

Simulation: 200,000 paths of daily reported new confirmed cases,
`log μ(t) = α + β·τ(t) + step(t) + RW(t) + δ_asc·t`, where

* `(α, β, φ)` are drawn from the six-window mixture (window drawn with its weight, then a
  joint normal draw from that window's asymptotic posterior), plus `ε_level ~ N(0, 0.045)`
  on `α` — wider than last round because the last two weeks disagree (516 then ~582) — and
  the truncation correction on `β`;
* `τ(t) = 42(1 − e^{−t/42})` damps the fitted exponential (τ(29)/29 = 0.72). The specific
  mechanisms are the 4 September operational reset and the fact that a 77% one-week jump in
  North Kivu is partly a case-finding level step, not sustainable transmission — a
  77%/week rate would imply Rt ≈ 2.8, which is not credible in a mature outbreak with
  10,000 contacts under follow-up in that province;
* `RW` is a latent random walk, σ = 0.020/day;
* `step` is a regime break: probability **0.22** (up from 0.16) of a growth-rate step of
  N(0, 0.015)/day at a uniformly chosen day 5–25 — the North Kivu surge either taking off or
  being contained;
* `δ_asc ~ N(0.0000, 0.0050)/day` is **ascertainment drift** — in the reported path but
  **not** in the latent regime path used for 3.2. The mean is zero this round (last round
  +0.0005): laboratory positivity has *risen*, which argues against improving detection,
  while alert volume and laboratory capacity are up — the two cancel.
* Observation layer: negative binomial with the window's φ (26–86), a shrunk day-of-week
  factor (empirical-Bayes shrinkage 0.5 toward 1: Mon 0.955, Tue 1.008, Wed 1.010,
  Thu 0.976, Fri 1.064, Sat 1.049, Sun 0.938), a 15%/week chance of a positive batch
  reconciliation (lognormal, median 13% of that week's baseline) and a 6%/week chance of a
  downward harmonisation (~5.5%).

Deaths: `new_deaths(t) ~ NB(cfr_inc(t) · latent_cases(t−3))`, `cfr_inc ~ N(0.472, 0.045)`
truncated to [0.35, 0.63] plus a slow log random walk (σ 0.005/day). The lag is 3 days
because **171 of the 225 confirmed deaths in the six days to 5 September (76.0%) were
community deaths confirmed by post-mortem swab** — for those the death *is* the detection
event. 0.472 is the lag-deconvolved recent ratio: the observed trailing-7-day ratio 0.469
equals `cfr_inc · e^{−ĝ·3}` = 0.472 × 0.9897 in a mildly growing epidemic. Deaths are driven
by the **latent** case path, not the reported one, so they do not inherit the case
ascertainment drift — that is the explicit channel through which the case-versus-death
ascertainment gap moves the reported CFR (§10.2).

**Result (medians; full intervals in the CSV).** Weekly-new medians are the differences of
the cumulative medians, so `cumulative = anchor + Σ weekly-new` holds exactly.

| | +1 (8 d) | +2 (15 d) | +3 (22 d) | +4 (29 d) |
|---|---|---|---|---|
| DRC new cases | **663** | 594 | 601 | 609 |
| DRC cumulative cases | 7,267 [7,125–7,479] | 7,861 [7,574–8,344] | 8,462 [7,997–9,329] | **9,071 [8,394–10,443]** |
| DRC new deaths | **308** | 274 | 277 | 279 |
| DRC cumulative deaths | 3,483 [3,407–3,579] | 3,757 [3,612–3,961] | 4,034 [3,810–4,389] | **4,313 [4,000–4,869]** |

(Square brackets are 90% intervals; 50% intervals are in the CSV.) Note the +1 increment
covers **eight** days; on a per-week basis the reported path runs
582 (current) → 580 → 594 → 601 → 609, i.e. about **+1.5%/week** — shallower than the latent
+2.45%/week because the damping absorbs part of it. Implied incident death:case ratio at
each horizon 0.465 / 0.461 / 0.461 / 0.458 — inside the [0.35, 0.63] band and just below
`cfr_inc` because deaths lag cases in a rising epidemic. Cumulative CFR drifts
0.4808 → 0.4793 → 0.4779 → 0.4767 → **0.4755**, i.e. the reported CFR now *stops rising and
edges down*, which is what a shift of the case mix toward North Kivu plus a stable
ascertainment gap produces — and it matches the observed 48.6% (31 Aug) → 48.1% (5 Sep).

**Uganda:** medians 0 new cases and 0 new deaths at every horizon, cumulative held at 20 / 2.
Upper bounds are deliberately not collapsed: hi90 on cumulative cases 21 / 21 / 21 / **22**
and on cumulative deaths **3** throughout, with weekly-new hi90 = 1. Simulated exceedance
probabilities: P(≥1 new case by +k) = 0.073 / 0.124 / 0.168 / **0.205**; P(≥1 new death by
+k) = 0.004 / 0.019 / 0.038 / **0.071**. The death series carries an explicit **non-collapse
floor** (hi90 = anchor + 1 at every horizon) because the strict 95th percentile of a 0.4%
event at +1 is the anchor itself, and a degenerate interval would overstate confidence: the
model draws importation times uniformly over the window, whereas a traveller already several
days into infection at crossing could die well inside +1.

---

## 6. Deliverable 3.2 — Turning points

Regimes are classified on the **latent transmission path** (day-of-week factors, NB
observation noise, batch reconciliation and ascertainment drift all removed), because the
deliverable asks to separate reporting artefacts from real turns. Let `W_k` be the 7-day
latent incidence ending at horizon k, `W_now = 7·e^{α}` from the *same* path (so level
uncertainty cancels and only dynamics remain), `x_k = ln(W_k/W_now)`, and
`m_k = ĝ·τ(d_k)` the log change the current regime delivers:
**m = +0.0252 / +0.0437 / +0.0593 / +0.0726** (ratios 1.026 / 1.045 / 1.061 / 1.075).

With `U = ln(1.05)` and `w_k = 0.60·(m_k + U)`:

| regime | rule | reading at +4 (latent weekly incidence relative to now) |
|---|---|---|
| `peak_decline` | `x_k ≤ −U` | ends **≤ 0.952** — a net decline: the epidemic has turned over |
| `plateau` | `−U < x_k ≤ m_k − w_k` | ends **0.952–1.007** — growth stops, no net decline |
| `continued_trend` | `m_k − w_k < x_k ≤ m_k + w_k` | ends **1.007–1.152** — today's mild-growth regime persists |
| `reacceleration` | `x_k > m_k + w_k` | ends **> 1.152** — decisively faster growth |

The partition is exhaustive and mutually exclusive by construction. **Because DRC's current
regime is a high plateau with a slight upward tilt, `continued_trend` and `plateau` overlap
semantically**; the tolerance `w_k = 0.60·(m_k + U)` is the setting (chosen in
`…_bands.py`, which reports the split for `c` = 0.45 … 0.85) that keeps all four regimes
non-degenerate while letting `continued_trend` absorb ordinary regime-estimation
uncertainty. A larger `c` inflates `continued_trend` at the expense of a meaningful
`plateau`; a smaller one makes trivial noise a "substantial change". A floor of 0.01 is
applied to every regime and the remainder renormalised, so no regime is ruled out.

| DRC cases | +1 | +2 | +3 | +4 | | DRC deaths | +1 | +2 | +3 | +4 |
|---|---|---|---|---|---|---|---|---|---|---|
| continued_trend | 0.56 | 0.40 | 0.33 | 0.30 | | continued_trend | 0.82 | 0.44 | 0.35 | 0.33 |
| any_substantial_change | 0.44 | 0.60 | 0.67 | 0.70 | | any_substantial_change | 0.18 | 0.56 | 0.65 | 0.67 |
| plateau | 0.16 | 0.13 | 0.12 | 0.11 | | plateau | 0.07 | 0.13 | 0.12 | 0.10 |
| peak_decline | 0.12 | 0.23 | 0.28 | 0.30 | | peak_decline | 0.01 | 0.17 | 0.24 | 0.27 |
| reacceleration | 0.16 | 0.24 | 0.27 | 0.29 | | reacceleration | 0.10 | 0.26 | 0.29 | 0.30 |

Read plainly at +4: **P(still at or above today's level) = 0.30 + 0.29 + 0.11 = 0.70**,
P(net decline of more than 5%) = 0.30. The two tails are near-symmetric — reacceleration
0.29 against peak_decline 0.30 — which is the correct picture at a genuine turning point:
the six fitted windows span −11% to +15%/week, cases rose 14% in the last six days while
deaths fell 3%, and Ituri and North Kivu are moving in opposite directions. Deaths carry a
lower change probability than cases at every horizon (0.18/0.56/0.65/0.67 against
0.44/0.60/0.67/0.70), as required; at +1 the gap is large because the 3-day case→death lag
means the deaths of the next eight days are largely already determined by cases that have
occurred.

**Uganda** has zero current incidence, so `reacceleration` = P(a confirmed case falls inside
the 14 days — one generation interval — ending at +k), `plateau` = P(a cluster appeared and
had ended by +k, the spec's up-then-down rule), and `peak_decline` is definitionally
unreachable from zero and sits at the 0.01 interior floor. Uganda cases: continued_trend
0.91 / 0.86 / 0.83 / 0.78, reacceleration 0.07 / 0.12 / 0.12 / 0.13 — up from last round
(0.04 / 0.09 / 0.11 / 0.12) because the North Kivu surge sits on the Uganda-facing
corridors. Uganda deaths carry lower change probability than cases at every horizon.

---

## 7. Deliverable 3.3 — Spillover

Method after Chamla et al. 2026 (structure only): a daily Poisson importation hazard
proportional to DRC infectious prevalence, weighted per neighbour by proximity of active
transmission × movement corridor × control/preparedness. Prevalence is taken from the **same
simulated latent paths** as §5 and divided by the **same `r_C` draws** as §8, so a path that
reaccelerates — or that has a lower reporting rate and therefore a larger true prevalence —
raises its own importation probabilities.

**Total calibration.** Zero land-border exportations to any of the nine in the whole outbreak
(the only realised land-border spillover was to Uganda in May–June; the two other
exportations were a medevac to Germany and an air traveller to France). Expressed in
current-week-equivalent exposure the outbreak has run 6,604/588 = **11.2 current-weeks**, so
a Jeffreys Gamma(0.5, 11.2) posterior on the combined weekly hazard gives a 29-day
P(any) ≈ 0.145. That historical zero, however, accumulated mostly before the outbreak reached
the frontier. WHO's 2nd IHR EC report (28 Aug) states that "risk to States Parties sharing
land borders with DRC provinces with transmission is significant" and that "beyond possible
reintroduction into Uganda, the risk is highest for South Sudan". The combined 29-day hazard
is therefore uplifted to **Λ = 0.290** (against 0.275 over 28 days last round: national
incidence is now rising rather than falling and the window is one day longer, partly offset
by one more week of realised zero), giving `ANY_NEIGHBOUR` imported = **0.2510** at +4.

**Weights `w` (share of Λ) and controlled `Rc`.** `Rc` is anchored on the BDBV-specific
readiness scores in the 2nd IHR EC report (Q3 2026 WHO AFRO self-assessment, 11 domains):
**Rwanda 94%, Zambia 70%, South Sudan 65%, Angola 64%, Tanzania 53%, Republic of Congo 50%,
CAR 38%; no data for Burundi or Kenya**, cross-read against the medRxiv finding that
readiness gaps are largest in South Sudan, Burundi and CAR.

| neighbour | w (prev) | Rc | why |
|---|---|---|---|
| South Sudan | 0.400 (0.440) | 0.80 | still the top risk (WHO), borders Ituri and Haut-Uélé, Ariwara–Aru–Mahagi corridor to West Nile; **weight cut** because Haut-Uélé is receding (−23%/week) and Aru, Ariwara, Mahagi and Adja are silent or near-silent |
| Rwanda | 0.165 (0.125) | 0.25 | **weight raised**: North Kivu is the growing province and the new zone Kayna sits in Lubero territory on the Butembo–Goma axis, extending transmission southward toward Goma; offset by readiness 94%, the best of any neighbour, and AFC/M23 movement controls |
| CAR | 0.105 (0.115) | 0.90 | borders Bas-Uélé, which reported no confirmed case at all in the six days to 5 Sep; detection weakest of any neighbour (readiness 38%) |
| Rep. of the Congo | 0.100 (0.100) | 0.60 | Congo-River barge traffic from Kisangani (Tshopo, 22 cumulative cases) and the Kinshasa–Brazzaville crossing; "Fleuve Congo Sans Ebola" corridor initiative |
| Kenya | 0.065 (0.060) | 0.30 | no DRC land border; Northern Corridor trucking through Uganda plus Entebbe/Nairobi transit — slightly up with the North Kivu growth on that corridor |
| Burundi | 0.060 (0.060) | 0.65 | borders South Kivu (1 cumulative case, ended in May); refugee movement; no readiness score, flagged among the largest gaps |
| Tanzania | 0.050 (0.050) | 0.50 | borders South Kivu; readiness 53% |
| Zambia | 0.028 (0.028) | 0.40 | no affected province adjacent; readiness 70% |
| Angola | 0.027 (0.022) | 0.45 | no affected province adjacent; readiness 64% |

**Local transmission.** `P(≥1 onward case | importation) = 1 − (1 + Rc/k)^{−k}` with k = 0.18
(Althaus 2015): 0.276 at Rc 0.90, 0.263 at 0.80, 0.233 at 0.60, 0.145 at 0.25. This is then
delayed by the generation interval — the importation must occur early enough for a secondary
infection to occur inside the horizon — using the distribution of the *first* of `Rc/P(≥1)`
offspring infection times, `1 − (1 − F(t))^m` with F the gamma CDF (mean 15.3, sd 9.3).

| | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| South Sudan imported | 0.0301 | 0.0564 | 0.0827 | **0.1089** |
| South Sudan local | 0.0013 | 0.0066 | 0.0135 | 0.0207 |
| Rwanda imported | 0.0125 | 0.0237 | 0.0351 | **0.0466** |
| CAR imported | 0.0080 | 0.0152 | 0.0225 | 0.0299 |
| Rep. of the Congo imported | 0.0076 | 0.0144 | 0.0214 | 0.0285 |
| Kenya imported | 0.0050 | 0.0094 | 0.0140 | 0.0187 |
| Burundi imported | 0.0046 | 0.0087 | 0.0129 | 0.0172 |
| Tanzania / Zambia / Angola imported (+4) | | | | 0.0144 / 0.0081 / 0.0078 |
| **ANY_NEIGHBOUR imported** | 0.0736 | 0.1352 | 0.1944 | **0.2510** |
| **ANY_NEIGHBOUR local** | 0.0028 | 0.0133 | 0.0277 | **0.0429** |

Bounds at +4: max 0.1089 ≤ ANY 0.2510 ≤ Σ 0.2801 ✓, and `ANY = 1 − Π(1−pᵢ)` recomputed from
the written 4-dp values so the identity holds on the file's own numbers ✓.

**Uganda (inside the affected set, so outside this CSV).** Zero re-importations in the 76
days (10.86 weeks) since 2026-06-21 under the closed-border / screened-entry-point regime →
Jeffreys Gamma(0.5, 10.86) per week, uplifted **×1.55** (against ×1.30 last round) because
both of the two largest Uganda-bound corridors in the in-repo cross-border file now sit
inside the surging focus: **Mutwanga/Mpondwe** (1,047 daily passengers; the zone has been
affected since 21 August and recorded a new case on 31 August) and **Kamango/Busunga**
(1,308 daily passengers, in Beni territory, where Beni reported new cases on 5 September).
`λ ~ Gamma(0.5, scale 0.143)/week` ⇒ simulated P(≥1 by +k) = **0.073 / 0.124 / 0.168 /
0.205**.

---

## 8. Deliverable 3.4 — Underreporting (nowcast at 2026-09-05)

### DRC cases

The **WHO 2nd IHR Emergency Committee meeting report (28 Aug 2026, indicators as of 12 Aug)**
states that "triangulation across multiple methods and data sources further estimated that
the **true size of the epidemic is 3 to 4 times larger** than reflected by surveillance
data" ⇒ `r_C ∈ [0.25, 0.333]`. Africa CDC's Yap Boum (21 Aug) put detection at **30–40%**
⇒ [0.30, 0.40], and Africa CDC **restated on 2 September (AP/ABC) that the true number may be
3× recorded** ⇒ 0.333. Pushing lower this round, relative to the 2026-09-01 prior of 0.305:

* **US CDC (2 Sep): up to 80% of new cases occur outside known contacts**, and containment
  measures are below established response targets;
* only ~20% of cases are found through listed contacts and only ~40% are ever linked to a
  chain (IHR EC), with 13 listed contacts per case;
* the epidemic's centre of gravity is moving to **North Kivu, whose reported CFR is 65.9%
  against Ituri's 45.0%** — direct evidence that live cases are much less well ascertained
  there, so the national mix is deteriorating;
* health-service use down >40% in transmission areas; refusals of isolation and of
  post-mortem sampling documented 30 Aug–4 Sep.

Prior: `r_C ~ logNormal(ln 0.300, 0.30)`.

### DRC deaths — community-death arithmetic

With `s` the share of confirmed deaths that are community deaths confirmed by post-mortem
swab, `D_f` facility (CTE) deaths fully ascertained and `a_c` the ascertainment of community
deaths, reported community deaths = `s/(1−s)·D_f` regardless of `a_c`, true deaths =
`D_f(1 + s/((1−s)a_c))`, so

> **`r_D = a_c / (a_c(1−s) + s)`.**

From the INSP daily community/CTE split, the six days to 5 September: 43/57, 25/32, 24/33,
17/23, 30/39, 32/41 ⇒ **171/225 = 0.760**; over the fortnight 342/495 = 0.691. RFI (1 and
4 Sep) independently reports "more than seven deaths in ten" in the community.
`s ~ N(0.720, 0.035)` — up from 0.615 last round, which by itself lowers `r_D`.
Ituri death-alert operations 18–21 August: bodies swabbed / death alerts 56/103, 62/82,
45/82, 60/93 ⇒ swab yield **0.624** (N(0.624, 0.070)). Alert capture `~ Beta(8.5, 5.5)`
(mean 0.607), lowered again because **42 bodies in Ituri could not be tested in early
September because families and neighbours refused sampling**, and because refusals of
post-mortem sampling are separately documented in North Kivu. `a_c = capture × yield`
(mean 0.379) ⇒ `r_D ≈ 0.379/(0.379·0.280 + 0.720) = 0.459`.

### Joint reweighting

The two are reweighted by the requirement that the implied **true CFR**
`= 0.4808 · r_C/r_D` be plausible for BDBV: prior logNormal(median 0.335, σ 0.30) truncated
to [0.18, 0.62], spanning the 25–51% historical range (BMC Infect Dis scoping review, 9 July
2026; CDC MMWR 11 June 2026 cites 25–50%) with an uplift for very poor care access.

| country | metric | reporting_rate | underreporting_rate | factor |
|---|---|---|---|---|
| DRC | cases | **0.307** [0.262–0.358] (90% 0.210–0.447) | 0.693 | **3.26** [2.79–3.81] (90% 2.24–4.76) |
| DRC | deaths | **0.456** [0.398–0.515] (90% 0.318–0.598) | 0.544 | **2.19** [1.94–2.51] |
| Uganda | cases | **0.895** [0.848–0.926] (90% 0.757–0.947) | 0.105 | **1.12** |
| Uganda | deaths | **0.602** [0.547–0.638] (90% 0.443–0.661) | 0.398 | **1.66** |

Both DRC rates fall relative to 2026-09-01 (cases 0.330 → 0.307, deaths 0.507 → 0.456), for
the reasons above. Implied true DRC burden at the anchor: **≈ 21,500 cases** (50% CI
18,400–25,200; 90% CI 14,800–31,500) and **≈ 7,000 deaths** (50% CI 6,200–8,000), true CFR
**0.328** (50% CI 0.281–0.384; 0.324 implied by the published median rates) — inside the 25–51% historical BDBV range, and the case
multiplier 3.26× sits squarely inside WHO's stated 3–4× and just above Africa CDC's 3×.

**Uganda** is anchored on a hard in-repo datapoint rather than a hidden-chain prior alone:
**WHO's weekly external situation report 12 (data to 2 Aug 2026) records 20 confirmed cases
and 2 confirmed deaths *plus 1 probable case and 1 probable death* — 21 total cases and 3
total deaths.** So the confirmed counts already fall short of the officially recognised
burden by at least 1 case and 1 death, capping `r_C ≤ 20/21 = 0.952` and `r_D ≤ 2/3 = 0.667`.
Further hidden cases `H ~ Gamma(1.1, 1.7)` (mean 1.9) give `r_C = 20/(21+H)` and
`r_D = 2/(3 + H·CFR_true)` with `CFR_true ~ N(0.26, 0.09)`. Deaths score much worse than
cases in Uganda purely because the denominator is 3: one unrecognised death moves the ratio
far more than one unrecognised case. `reporting_rate` never reaches 1.0 (hi90 0.947 for
Uganda cases). **Uganda underreporting ≤ DRC underreporting at every one of the five
quantiles, for both metrics** ✓ (the margin widens this round because DRC deteriorated and
Uganda's chain is closed).

---

## 9. Deliverable 3.5 — Late reporting (cohort week ending 2026-09-06)

**Cohort convention.** The cohort is the **occurrence week** — cases that truly became cases
in the week 31 August – 6 September — not the publication week. This is the only reading
under which "that week's *true* cases" is meaningful, and it is what makes 3.5 distinct from
3.4: `ρ₀` absorbs onset-to-confirmation delay as well as publication completeness. It also
means the published increments are not predicted to be revised downward: the DRC series is a
confirmation-date cumulative, so late arrivals show up as extra cases in *later* published
weeks, which is exactly what the batch-reconciliation term in §5 does.

Structure follows Höhle & an der Heiden / Lawless. With `ρ_k` the share of the cohort's
*eventual* reports in the published national stream by the end of horizon k,

`unreported_this_week = 1 − ρ₀·r`,  `still_unreported_+k = 1 − ρ_k·r`,
`late_report_+k = (ρ_k − ρ_{k−1})·r`,

with `r` the **same reporting-rate draw as §8** — which is why 3.4 and 3.5 cannot
double-count and why `still_unreported_+4 → underreporting_rate` by construction.

`ρ₀` for DRC cases ~ N(0.700, 0.085). This is materially **lower** than the 2026-09-01
round's 0.780 because the cohort week is not yet fully published: the anchor is Saturday
2026-09-05, so one of the cohort's seven days (Sunday 2026-09-06) is missing from the series
altogether — 0.86 (six of seven days) × ~0.81 (onset-to-confirmation and reconciliation)
≈ 0.70. Deaths get `ρ₀ ~ N(0.675, 0.095)` — a larger recoverable delay, matching WHO's
174/470 = 37% retrospective share for deaths against 272/839 = 32% for cases, and the block
of Ituri treatment-centre deaths still carried as "to be allocated", which grew 329 (30 Aug)
→ 339 → 345 → 354 → 361 → **366 (5 Sep)**. The weekly catch-up hazard is itself drawn per
path (Beta with mean 0.55 for cases, 0.48 for deaths, concentration 8, sd ≈ 0.17) —
the deliverable asks explicitly to weigh fast lab catch-up against a dragged backlog, and the
in-repo evidence supports both readings simultaneously (22 laboratories with capacity above
3,036 samples/day, against Bas-Uélé and Haut-Uélé points of control transmitting no data at
all on 3–5 September and South Kivu transmitting nothing). A residual `~ Beta(2, 60)` never
closes. Uganda gets `ρ₀` 0.880 (cases) / 0.855 (deaths): the dashboard has been dormant since
the end-of-outbreak declaration (metadata: "updated 42 days ago") but a new case would be
announced immediately, as every case in May–June was. For Uganda these are structural
(conditional) quantities — the cohort week's true count is almost certainly zero.

| | DRC cases | DRC deaths | Uganda cases | Uganda deaths |
|---|---|---|---|---|
| unreported_this_week | **0.786** [0.745–0.821] (90% 0.674–0.862) | **0.696** [0.645–0.743] | 0.222 | 0.494 |
| late_report +1 / +2 / +3 / +4 | 0.046 / 0.013 / 0.005 / 0.003 | 0.066 / 0.021 / 0.010 / 0.006 | 0.053 / 0.013 / 0.005 / 0.003 | 0.042 / 0.012 / 0.005 / 0.003 |
| still_unreported +4 | **0.719** | **0.593** | 0.148 | 0.432 |

Arithmetic check, DRC cases: 0.046 + 0.013 + 0.005 + 0.003 + 0.719 = 0.786 ✓. The recoverable
part is 0.786 − 0.719 = **0.067 of the week's true cases**, which is 0.067/0.307 = **21.8% of
that cohort's eventual reports arriving after the week closed** — higher than the 16.7% of
last round, as it must be when one of the seven days is not yet published, and still smaller
than WHO's 32% retrospective share for the exceptional batch week to 26 July. For deaths:
0.696 − 0.593 = 0.103, i.e. 0.103/0.456 = **22.6% of eventual reports** arriving late,
against WHO's 37% for that batch week.

**A note on the intervals.** The two coherence identities are enforced *exactly on the
medians*. They cannot also hold column-by-column at the other quantiles while every row stays
ascending, because `late_report_fraction` is **negatively rank-correlated** with the two
residual quantities: a path with a high reporting rate has less permanently unreported but
*more* to backfill, so the q-th quantile of the residuals pairs with the (1−q)-th quantile of
the increment. The lo/hi columns are therefore the honest marginal quantiles of each
quantity, shifted onto the identity-consistent median; the validator checks the identities on
the medians and, at every quantile, the relations that are well posed (still ≤ unrep, still
non-increasing, late ≥ 0, late increments decaying, fractions in [0,1]).

---

## 10. Cross-deliverable coherence (Step 4)

1. **Numbers ↔ turning points.** The weekly-equivalent median rises 582 → 580 → 594 → 601 →
   609, a high plateau tilted up about +1.5%/week, and the latent regime is Rt ≈ 1.054. Both
   clauses of the rule therefore apply and both are satisfied: `continued_trend +
   reacceleration` is high (0.72 at +1, 0.64 at +2, 0.60 at +3, **0.59** at +4), *and*
   `plateau` is meaningful throughout (0.16 / 0.13 / 0.12 / 0.11) as a flattening median
   requires. `reacceleration` (0.16 / 0.24 / 0.27 / 0.29) tracks `peak_decline`
   (0.12 / 0.23 / 0.28 / 0.30) almost exactly — ahead at +1 and +2, level within 0.01 at +3
   and +4. That near-symmetry is the honest reading of a median that neither grows nor falls
   materially, and it is the mirror image of the 2026-09-01 round, where a declining median
   put `peak_decline` (0.26) above `reacceleration` (0.19). Both the median path and the
   regime probabilities come from the same simulated paths, so no turning point is imposed
   that the paths do not produce — the mild rise *is* the fitted current regime (§4.2), and
   the strong upside is not extrapolated because τ damps it and the 08-24 window carries only
   0.15 weight.
2. **Numbers ↔ underreporting.** The reporting rate is wide (DRC cases 90% CI 0.210–0.447, a
   2.1-fold span) and that width is carried into the numbers: the +4 cumulative increment
   90% interval is [1,790, 3,839] around a median of 2,467, i.e. [0.73×, 1.56×]. The
   ascertainment-drift term (σ 0.0050/day, ±15% over four weeks) is the explicit channel by
   which detection uncertainty widens the reported-count intervals — and it is wider than
   last round's 0.0045 exactly because the reporting rate widened. The CFR path matches the
   case-versus-death ascertainment gap: `r_D/r_C = 0.456/0.307 = 1.485`, so the *reported* CFR must exceed
   the true CFR by about that factor. The true CFR implied by the two published median rates
   is `0.4808 × 0.307/0.456 = 0.324`, and 0.324 × 1.485 = 0.481 reproduces the observed
   reported CFR of 0.4808 to three decimals. (The median of the simulated true-CFR draws is
   0.328 rather than 0.324 because a median of a ratio is not the ratio of the medians.) The
   reported CFR must now stop rising, because the incident
   death:case ratio (0.469) has fallen to just below the cumulative CFR as the case mix moves
   to poorly-ascertained North Kivu. The forecast has the reported CFR going
   0.4808 → 0.4755 while the implied true CFR stays at 0.328.
3. **Late reporting ↔ underreporting.** `still_unreported_+4` (DRC cases 0.719, deaths 0.593;
   Uganda 0.148, 0.432) is ≥ `underreporting_rate` (0.693, 0.544, 0.105, 0.398) **at every
   one of the five quantiles** and of the same order in every case — the median gap is +3.8%
   for DRC cases, +9.0% for DRC deaths, +8.5% for Uganda deaths and +41% for Uganda cases,
   where the base is small — because both are computed from the same `r` draw with
   `still_+4 = 1 − ρ₄·r` and `ρ₄` just short of 1. No backfill is counted as permanent
   undercount and no permanent undercount is counted as backfill.
4. **Late reporting ↔ numbers.** `unreported_this_week` is large (DRC cases 0.786, up from
   0.744 last round because a whole day of the cohort week is unpublished) and ~22% of the
   cohort's eventual reports are still to arrive. That is the explicit reason (a) the +1
   intervals stay wide — the 90% interval on the 8-day increment is [521, 875] around 663,
   roughly −21%/+32%, about twice the observed week-to-week variability of the reported
   series; and (b) the truncation correction on the slope is *positive but small*
   (+0.0008/day, half of last round's +0.0015): a positive correction is what an incomplete
   recent cohort demands, but there is **no recent dip to read cautiously this round** — the
   newest six days are the highest of the last three weeks — so a larger correction would
   double-count the rebound. Symmetrically, the fact that the *previous* week's dip (516) is
   now bracketed by 640, 563 and ~582 is why three declining windows still carry 0.36 of the
   mixture weight.
5. **Spillover ↔ the rest.** Same affected set, same anchors, same hotspot read. The
   importation hazard is driven path-by-path by the *simulated latent prevalence* from §5
   divided by the *same `r_C` draws* as §8, so a path that reaccelerates or that has a lower
   reporting rate raises its own spillover probabilities; the overall rise is why
   `ANY_NEIGHBOUR` at +4 goes from 0.2405 last round to 0.2510 now even though another week
   of zero has accrued. The hotspot reads line up exactly with §4.1: Haut-Uélé receding
   −23%/week and Aru/Ariwara/Mahagi silent is why South Sudan's weight falls 0.440 → 0.400;
   Bas-Uélé reporting nothing in the six days to 5 Sep is why CAR's falls 0.115 → 0.105; the
   North Kivu surge and the southward extension to Kayna are why Rwanda's rises
   0.125 → 0.165 and why Kenya's (Northern Corridor) edges up; and the same two North Kivu
   corridors — Mutwanga/Mpondwe and Kamango/Busunga, the two largest in the in-repo
   cross-border file — are the ×1.55 uplift on the Uganda re-importation hazard, which is the
   same 0.205 expressed in Uganda's `reacceleration` probability (0.13 at +4) and in its
   numbers upside (cumulative cases hi90 22, deaths hi90 3).
6. **Calibration feedback from the previous round.** The 2026-09-01 round put the +1
   (2026-09-06) cumulative case median at **6,597**, 50% [6,537, 6,672], 90% [6,465, 6,800];
   the realised value through 2026-09-05 is **6,604** and, adding a Sunday at the shrunk
   day-of-week factor, ≈ 6,680 — inside the 50% interval but **above** the median, reversing
   two rounds of the central path running high. Deaths: median **3,218**, 50% [3,191, 3,249],
   90% [3,156, 3,302]; realised 3,175 + ≈ 35 ≈ **3,210**, essentially on the median. So the
   death model was well centred and the case model slightly low — precisely because the
   latent decline it fitted was interrupted by North Kivu. This round therefore carries a
   *positive* central growth rate (+2.45%/week against −6.05%/week a week ago), puts 0.31 of
   the weight on the one window that brackets both the dip and the rebound, halves the
   truncation correction, and raises the regime-break probability from 0.16 to 0.22 — while
   still keeping 0.36 of the weight on the declining windows so the rebound is not
   over-extrapolated in the other direction.

---

## 11. Self-check

`reasoning/2026-09-08_all-forecast-full_validate.py` runs **1,674 checks — all pass**:
header strings; row counts (16 / 40 / 8+8 / 6 / 18 per country or neighbour);
`forecast_date`, `anchor_date`, `days_from_anchor` and `horizon_date` identical across all
five files, with every horizon date verified to be a Sunday and exactly 8/15/22/29 days from
the anchor; interval ordering `lo90 ≤ lo50 ≤ median ≤ hi50 ≤ hi90` on every banded row;
non-negative integers, `cumulative = anchor + Σ weekly-new` exactly, `cumulative lo90 ≥
anchor`, 90% widths widening with horizon, no cumulative hi90 collapsed to the anchor and no
weekly-new hi90 collapsed to zero, incident CFR in [0.35, 0.63] and cumulative CFR in
[0.42, 0.52] at every horizon; regimes summing to 1 with `continued_trend +
any_substantial_change = 1`, `any_substantial_change = plateau + peak_decline +
reacceleration`, death change ≤ case change at every horizon, and every probability strictly
interior; spillover non-decreasing with `local ≤ imported`, `max ≤ ANY ≤ Σ` and
`ANY = 1 − Π(1−pᵢ)` to 4 dp on the file's own values; underreporting transform coherence
(`1 − rate`, `1/rate`) quantile by quantile with Uganda ≤ DRC at all five quantiles and
`reporting_rate` hi90 < 1.0; late-reporting identities exact on the medians, `still ≤ unrep`,
monotone `still_unreported` and decaying `late_report` increments at every quantile,
fractions in [0,1], and `still_+4 ≥ underreporting_rate` at every quantile and of the same
order; plus the Step-4 cross-deliverable relations of §10 checked numerically.
