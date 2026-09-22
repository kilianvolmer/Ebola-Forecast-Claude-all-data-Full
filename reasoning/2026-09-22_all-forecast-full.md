# 2026 Bundibugyo virus disease — combined five-deliverable forecast, 2026-09-22

One pass, one shared frame, one Monte Carlo. All five CSVs are read off the same 200,000
simulated paths and the same reporting-rate draws, so the Step-4 coherence relations hold
structurally rather than by hand-adjustment.

| deliverable | file |
|---|---|
| numbers | `forecasts/all/numbers/2026-09-22_full.csv` |
| turning points | `forecasts/all/turning_points/2026-09-22_full.csv` |
| spillover | `forecasts/all/spread/2026-09-22_full.csv` |
| underreporting (nowcast) | `forecasts/all/underreporting/2026-09-22_full.csv` |
| late reporting (backfill) | `forecasts/all/future_underreporting/2026-09-22_full.csv` |

Scripts (re-runnable, seed `20260922`):

* `reasoning/2026-09-22_all-forecast-full_fit.py` — series integrity, weekly aggregation,
  day-of-week factors, negative-binomial log-linear trend fits over eight nested windows,
  growth→R, provincial decomposition, community-death share. Writes `…_fit.json`.
* `reasoning/2026-09-22_all-forecast-full_model.py` — the shared 200,000-path Monte Carlo
  producing all five deliverables. Writes `…_draws.json` and `…_frame.json`.
* `reasoning/2026-09-22_all-forecast-full_write_csv.py` — CSV writer with the coherence
  enforcement (identities, orderings, interior floors, non-collapse floors).
* `reasoning/2026-09-22_all-forecast-full_validate.py` — **1,210 automated checks, all pass**.

---

## 1. Sources

### 1.1 Outbreak data — in-repo only (no outbreak figure taken from the web)

| file | what was taken |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | INSP SitRep daily national cumulative confirmed cases / deaths / recoveries / suspects in isolation, 2026-05-14 → **2026-09-18** (7,614 / 3,676). Verified: strictly monotone over the whole series (`…_fit.py` reports `non-monotone steps: []`) |
| `data/spread-summaries/spread_summary.json` | the **one-day extension to 2026-09-19** (INSP SitRep **N°128**: 58 new confirmed cases, 13 community deaths confirmed by post-mortem swab + 10 intra-CTE deaths → **7,672 / 3,699**); the daily provincial splits for SitRep N°122–128; new/affected health zones (Dungu, Haut-Uélé, 18 Sep → 63 of 167 zones); Uganda status |
| `data/processed/uganda/numerical_data_uganda_{cases,numerical_values}.csv`, `…_metadata.json` | Uganda MoH dashboard, series 2026-05-15 → 2026-07-28 (as-of 2026-07-28, "updated 56 days ago"): **20 confirmed cases, 2 deaths**, 18 recoveries, 0 active contacts, 821/831 contacts completed 21-day follow-up, 3,525 persons tested |
| `data/context-summaries/context_summary.json` | laboratory positivity and testing volumes (13 and 19 Sep); alert-cascade indicators; contact-follow-up denominators; bed occupancy by province; Sud-Ubangi reporting gaps; security/funding constraints; Tshopo refusals |
| `data/npi-summaries/npi_summary.json`, `data/pharma-summaries/pharma_summary.json` | triage/decontamination coverage; Ervebo coverage and the 19 Sep Bunia launch; Tshopo experimental treatment (146 people); the 424 thawed doses expiring 24 Sep |
| `data/web_research/{flexible,effectiveness,acceptance,other_findings}_summary.json` | WHO 2nd IHR EC report (3–4× under-ascertainment; case-based Rt 1.24 / doubling 52 d vs mortality-based Rt 1.55 / doubling 21 d; contact-tracing performance; BDBV readiness scores for neighbours; cross-border importation ranking); **Africa CDC ECG independent review, 16–17 Sep**; **EID reanalysis of Uganda 2007 BDBV, 16 Sep**; MSF statements of 19–20 Sep; WHO/Tedros 16 Sep; BDBV CFR benchmarks; Chamla et al. (structure only) |
| `data/raw/bdbv2026_mobility_data/…/cross_border__poe_passengers__static.csv` + `data/processed/README_bdbv2026_mobility_data.md` | Uganda-bound point-of-entry passenger volumes by DRC health zone (Imperial College MRC GIDA, report 2026-05-18): Kamango/Busunga 1,308 daily, Mutwanga/Mpondwe 1,047, Mahagi/Goli 593, Aru/Vurra 566, Ariwara/Odramacaku 448, Boga/Ntoroko 264, Binza/Busanza 131 |
| `reasoning/2026-09-15_all-forecast-full.md` and `forecasts/all/*/2026-09-15_full.csv` | previous round, used **only** as a prior and for calibration feedback (§10.6) |

**Why the anchor is 2026-09-19 and not the CSV's last day.** The daily CSV ends 2026-09-18.
The spread summary carries INSP SitRep N°128 for the reporting day 2026-09-19. The two sources
reconcile *exactly* on all six overlapping days — N°122 7,258/3,510 = CSV 09-13; N°123
7,345/3,545 = 09-14; N°124 7,404/3,577 = 09-15; N°125 7,475/3,605 = 09-16; N°126 7,541/3,639 =
09-17; N°127 7,614/3,676 = 09-18 — and N°128's daily arithmetic closes (7,672 − 7,614 = 58 new
cases; 3,699 − 3,676 = 23 = 13 community + 10 CTE). Both are INSP; the SitRep is the more
authoritative of the two on its own reporting day, and using it makes `days_from_anchor`
8/15/22/29 from a Saturday anchor.

### 1.2 Methods and parameters — web (cited; **method / parameter only**)

| source | used for |
|---|---|
| Wallinga & Lipsitch, *Proc R Soc B* 274:599 (2007) — <https://royalsocietypublishing.org/doi/10.1098/rspb.2006.3754> | `R = (1 + r·Tg/κ)^κ` with a gamma generation interval, `κ = (Tg/sd)² = 2.707` |
| WHO Ebola Response Team, *NEJM* 371:1481 (2014) — <https://www.nejm.org/doi/full/10.1056/NEJMoa1411100> | generation interval = serial interval, mean **15.3 d, sd 9.3 d** |
| Nash et al., *Lancet Infect Dis* 7 Aug 2024 — <https://www.thelancet.com/article/S1473-3099(24)00374-8/abstract> | pooled EVD serial interval **15.4 d (13.2–17.5)**, incubation 8.5 d, **symptom-onset-to-death 9.3 d** (shape of the case→death delay kernel) |
| Lloyd-Smith et al., *Nature* 438:355 (2005) — <https://www.nature.com/articles/nature04153> | negative-binomial offspring law; `P(no onward case) = (1 + R/k)^−k` |
| Althaus, *Lancet Infect Dis* 15:507 (2015) — <https://www.thelancet.com/journals/laninf/article/PIIS1473-3099(15)70135-0/fulltext> | EVD offspring dispersion **k = 0.18** (95% CI 0.10–0.26) |
| Kucharski et al., *Emerg Infect Dis* 21(8) 2015 — <https://wwwnc.cdc.gov/eid/article/21/8/15-0170_article> | branching-process outbreak risk after an EVD introduction; control of the index case dominates |
| Höhle & an der Heiden, *Biometrics* 70:993 (2014) — <https://academic.oup.com/biometrics/article-abstract/70/4/993/7419962> | Bayesian nowcasting of the reporting triangle under right truncation; the `ρ_k` structure used in 3.5 |
| **EID (US CDC) early release, 16 Sep 2026** — <https://wwwnc.cdc.gov/eid/article/32/10/26-1175_article> | historical BDBV benchmark (Uganda 2007, 110 cases): **Rt 1.55 (1.02–2.36) pre-control, 0.50 (0.17–1.15) post-control**; under-ascertainment-adjusted **CFR 31.4% pre / 25.1% post**; case under-ascertainment ≈ 15%. Used as a *prior benchmark* for the true-CFR reweighting and as a sanity range on post-peak Rt |
| EClinicalMedicine BDBV evidence map (3 Sep 2026, in-repo record); BMC Infect Dis 9 Jul 2026; CDC MMWR 11 Jun 2026 | pooled BDBV CFR **32.8% (95% CI 25.8–40.2)** over 1,593 cases, outer envelope 25–51% — the true-CFR prior in 3.4 |
| Chamla et al., *Lancet Infect Dis* 25 Jun 2026 — <https://doi.org/10.1016/S1473-3099(26)00320-8> | **structure only** for 3.3: daily Poisson importation hazard = infectious prevalence × cross-border mobility × control. Its 12-week probabilities (Uganda 94.2%, South Sudan 69.3%, Rwanda 8.6%, Burundi 2.0%) are used only as a *relative ranking* prior, not as levels — they were calibrated at 598 cumulative cases (8 June) and the realised land-border outcome since is zero |
| Tambe preprint, Preprints.org 3 Aug 2026 — <https://doi.org/10.20944/preprints202608.0100.v1> | the operational framework for reading laboratory indicators: a **5-percentage-point positivity change combined with a 20% testing-volume change** requires contextual corroboration to separate selective testing, surveillance expansion and laboratory constraints. Applied to Ituri in §4.2 |

---

## 2. Series integrity

No repair needed. The combined series is strictly monotone in both metrics; the six days of
overlap between the daily CSV and the SitRep narrative reconcile exactly (§1.1); every daily
death increment equals the published community + intra-CTE split.

The one documented artefact excluded from every trend fit is the **2026-07-22** interval
(+369 cases, +236 deaths in one day): WHO quantified that of the 839 cases and 470 deaths in the
week ending 2026-07-26, **272 cases (32.4%) and 174 deaths (37.0%)** came from data
reconciliation rather than new infections. Nothing comparable has occurred since 1 August — the
largest single-day increment from 2026-08-06 to 2026-09-19 is 117 — which is why the batch term
in the observation layer is smaller this round than last (§5).

---

## 3. Shared frame (Step 2) — identical in every CSV

* `forecast_date` = **2026-09-22** (Tuesday, from the run context).
* Reporting week ends **Sunday** (verified in code: 2026-09-20, 09-27, 10-04, 10-11 and 10-18
  are all Sundays; the INSP/WHO epidemiological-week convention).
* `anchor_date` = **2026-09-19** (Saturday) — INSP SitRep N°128, the latest reliable reporting
  day for both metrics.
* Anchors: **DRC 7,672 confirmed cases / 3,699 confirmed deaths** (cumulative CFR 48.21%);
  **Uganda 20 confirmed cases / 2 confirmed deaths**.
* Horizons: `+1` 2026-09-27 (**8** d), `+2` 2026-10-04 (**15**), `+3` 2026-10-11 (**22**),
  `+4` 2026-10-18 (**29**). `+0` = `anchor_date`, so cumulative = anchor + Σ weekly-new.
* `current_week_ending` = **2026-09-20** — the most recent reporting week (Mon 09-14 → Sun
  09-20), of which six of seven days (through 09-19) are published at the anchor. That is
  exactly the right-truncated cohort 3.5 asks about.
* Affected set = **DRC; Uganda**. Neighbour set = **Republic of the Congo, Central African
  Republic, South Sudan, Rwanda, Burundi, Tanzania, Zambia, Angola, Kenya**.

### Why `anchor_date = 2026-09-19` also carries the Uganda rows

`anchor_date` is a **single shared-frame field** — the brief requires `forecast_date`,
`anchor_date`, `days_from_anchor` and `horizon_date` to be identical across every CSV that
carries them — so it cannot be country-specific. The *provenance* of Uganda's dashboard snapshot
is 2026-07-28 (`numerical_data_uganda_metadata.json`: "Updated 56 days ago"), but the *value* it
reports is still the correct cumulative at 2026-09-19: the chain closed on 2026-06-21, the MoH
declared the outbreak over on 2026-07-28, and WHO's weekly external situation report 17 (data as
of 2026-09-06) still lists Uganda's status as **ended** with cumulative totals unchanged. The
56-day staleness is carried where it belongs — as a modelling input, not a frame field: it lowers
`ρ₀` in 3.5 and caps Uganda's `reporting_rate` below 1.0 in 3.4. It is recorded as
`uganda_data_as_of: 2026-07-28` in `…_frame.json`.

### Why Uganda stays in the affected set

Uganda's chain is closed, not merely contained. It is retained because the task frame fixes the
affected set and the neighbour set excludes Uganda, and because re-importation from an active DRC
outbreak next door is a live risk. **Consequence:** the DRC→Uganda re-importation hazard does
*not* appear in `spread/`; it is carried by Uganda's numbers upside and by its `reacceleration`
probabilities. The shadow value, comparable with the neighbour probabilities, is
**P(≥1 re-imported confirmed case in Uganda by +4) = 0.165** (by horizon 0.055 / 0.097 / 0.133 /
0.165; §7). Combined cross-border risk over the 29 days, Uganda plus the nine neighbours:
1 − (1 − 0.2175)(1 − 0.1652) = **0.347**.

---

## 4. Current state and regime — the read that drives everything

### 4.1 The series has turned down

Weekly reported confirmed cases and deaths, Sunday-ending:

| week ending | 07-26 | 08-02 | 08-09 | 08-16 | 08-23 | 08-30 | 09-06 | 09-13 | **09-20\*** |
|---|---|---|---|---|---|---|---|---|---|
| new cases | **839** | 540 | 579 | **640** | 563 | 516 | 586 | 572 | **414 (6 d)** |
| new deaths | **470** | 270 | 304 | 367 | 302 | 270 | 276 | 284 | **189 (6 d)** |
| death:case | 0.56 | 0.50 | 0.53 | 0.57 | 0.54 | 0.52 | 0.47 | 0.50 | **0.46** |

\* six of seven days published (2026-09-14 → 09-19). Correcting for the missing Sunday with the
shrunk day-of-week factors (Mon–Sat sum 6.074 of 7) gives a full-week equivalent of
414 / 6.074 × 7 = **477 cases** and 189 / 6.074 × 7 = **218 deaths**.

Trailing per-day rates (cases / deaths): 28 d **77.1 / 37.8**, 21 d **77.7 / 37.5**,
14 d **76.3 / 37.4**, **7 d 67.4 / 32.0**; the preceding seven days were **85.1 / 42.9**. That is
a **−20.8% week-on-week fall in cases and −25.4% in deaths**, the first unambiguous fall of the
outbreak, and it is echoed by WHO's 21-day comparison in external situation report 18 (data as of
13 Sep): national cases −6.1%, deaths −14.7%, Ituri −25.0% and −29.9%.

### 4.2 Where the fall comes from, and how much of it is real

Provincial new cases per day, from the SitRep N°116–128 provincial records:

| province | 7 d to 09-12 | 7 d to 09-19 | change |
|---|---|---|---|
| Ituri | 41.7 (250 in 6 d) | **42.6 (298)** | **+2.2%** |
| **North Kivu** | 38.3 (230 in 6 d) | **19.0 (133)** | **−50.4%** |
| Haut-Uélé | 4.3 | 4.0 (28) | −7% |
| Tshopo | 0.4 | 1.6 (11) | rebound |
| Bas-Uélé | ~0.3 | 0.3 (2) | sporadic |
| **national** | **85.1** | **67.4 (472)** | **−20.8%** |

**The national fall is entirely North Kivu, and in North Kivu it is real.** Three independent
in-repo indicators move together there: laboratory positivity **33.1% (9 Sep, 46/139) and 31.6%
(10 Sep, 43/136) → 7.3% (13 Sep, 12/164) → 12.1% (19 Sep, 14/116)** on a stable-to-larger
denominator; hospitalised patients **287 (8 Sep) → 332 (13 Sep) → 217 (17 Sep) → 224 (18 Sep) →
218 (19 Sep)**, so provincial occupancy fell from 150.0% over-saturation to 95.6% of the
standards-compliant 228 beds; and deaths fell with cases. A positivity collapse by a factor of
three on an unchanged denominator, with a third fewer patients in the beds, is not a testing
artefact.

**Ituri is flat in reported terms but its ascertainment is deteriorating.** Samples received and
analysed: **294 (10 Sep) → 211 (13 Sep) → 151 (19 Sep)**, a −49% volume change, while positivity
rose **10.2% → 20.9% → 25.2%**, a +15-point change. Both cross the Tambe framework's thresholds
(5 points / 20%) in the direction that means laboratory constraint or selective testing, not
falling incidence. Ituri's reported count is flat only because positivity rose as volume fell; its
true incidence could be flat or rising.

**The rest of the cascade is degrading too.** Alert verification fell from 89.4% to 82.9% in the
week 7–13 Sep (WHO); validated suspected cases swing implausibly day to day (1,329 on 17 Sep →
360 on 18 Sep, Ituri's own 1,058 → 232); investigation coverage fell below 100% for the first time
in this stretch (97.7% on 19 Sep); national contact-follow-up fell to **79.9% on 19 Sep** on a
denominator that moved 30,541 → 32,958 in a day; Sud-Ubangi's alert indicators were "not
available" again on 19 Sep; South Kivu was absent from the 18 Sep alert table.

**Institutional reads, both logged, neither adopted wholesale.**
*Africa CDC's Emergency Consultative Group* (20 independent African scientists, met 16 Sep,
published 17 Sep) kept the PHECS in place with "cautious optimism": declines in Ituri are
encouraging but "the available data do not yet confirm that the outbreak has reached its peak",
and it cautioned explicitly against reading short-term declines as sustained interruption. It also
quantifies that contact tracing's headline ~87% "should be less than 25%" against expected
contacts, and that community deaths remain around 60% of reported deaths (the in-repo daily split
gives 61.2% over the last seven days).
*MSF* (19–20 Sep) says undetected transmission chains "appear already established in the main
epidemic hotspots" and that judging the epidemic controlled because treatment centres receive
fewer patients would be a mistake; it puts North Kivu at "close to half of new confirmed cases"
with positivity risen sharply — which the INSP daily data for 13–19 Sep does **not** support
(North Kivu is 28.2% of national cases and 12.1% positivity on 19 Sep), so the MSF read is carried
as uncertainty, not as a datapoint.
*WHO* (Tedros, 16 Sep) reports encouraging signs in the most affected parts of Ituri while warning
the epidemic still grows and kills; the UN humanitarian coordinator called it premature to declare
the peak passed.

**Geographic expansion has not stopped.** **Dungu** (Haut-Uélé) became the 63rd affected health
zone on 18 Sep and **borders South Sudan**; INSP added "strengthen cross-border surveillance with
South Sudan" to its key messages on 18 and 19 Sep. Tshopo is rebounding (5 cases on 17 Sep) with
five resistances notified and only two broken. Sud-Ubangi had two community deaths with samples
still awaiting INRB results on 18 Sep.

### 4.3 Trend fit (`…_fit.py`)

Negative-binomial log-linear fits to interval increments (exposure = interval length, so reporting
gaps merge with their catch-up day), `t = 0` at the anchor 2026-09-19, the 2026-07-22 batch
interval excluded.

| window | n | cases: level at anchor (/day) | growth/week | Rt | | deaths: level | growth/week |
|---|---|---|---|---|---|---|---|
| from 07-13 | 64 | 80.5 | **+0.53%** | 1.012 | | 39.0 | −0.83% |
| from 07-27 | 52 | 75.5 | −1.61% | 0.965 | | 35.8 | −3.68% |
| from 08-03 | 47 | 73.6 | −2.71% | 0.941 | | 34.3 | −5.40% |
| from 08-10 | 41 | 72.4 | −3.49% | 0.924 | | 32.8 | −7.35% |
| from 08-17 | 34 | 74.2 | −2.07% | 0.955 | | 34.2 | −5.16% |
| from 08-24 | 27 | 74.7 | −1.85% | 0.960 | | 34.6 | −4.55% |
| from 08-31 | 20 | 68.8 | **−9.19%** | 0.803 | | 32.3 | −10.10% |
| from 09-07 | 13 | 64.2 | **−17.15%** | 0.640 | | 27.8 | −23.86% |

**Every window except the longest is now negative.** This is the mirror image of the 2026-09-15
round, where every short window was positive.

**Bayesian model averaging** with weights **0.10 / 0.09 / 0.12 / 0.14 / 0.17 / 0.13 / 0.16 / 0.09**
(07-13 / 07-27 / 08-03 / 08-10 / 08-17 / 08-24 / 08-31 / 09-07):

* **0.25 on the two shortest windows** (08-31 and 09-07), up from 0.23 last round and now placed
  on declining rather than rising estimates — they carry the turn, corroborated by the North Kivu
  bed and positivity evidence, but they are deliberately not dominant because the Ituri testing
  contraction inflates the apparent decline;
* **0.17 on 08-17** — five weeks, the only window bracketing the mid-August level, the early
  September rebound and the new fall;
* 0.12 / 0.14 / 0.13 on 08-03 / 08-10 / 08-24 — the medium windows, all at −1.9% to −3.5%/week;
* 0.10 / 0.09 on the two longest — the guard against reading one week as a regime.

Weighted mean log-growth = **−0.006792/day = −4.64%/week**; the *median* of the mixture sits in
the 08-03 window at −0.00392/day = −2.71%/week. Both are reported because the mixture is skewed:
the median drives the published median path, the mean drives the lower tail.

**Corrections applied to the reported-count slope.**
`trunc ~ N(+0.0003, 0.0010)/day` — the DRC series is a *confirmation-date* cumulative, so it is
not right-truncated the way an onset-date series is; a late confirmation simply lands in a later
published day. The residual bias is only the tendency of the newest published days to be
supplemented by reconciliation, and the explicit batch term in the observation layer already
carries most of that, so the correction is halved relative to last round to avoid double-counting.
`δ_asc ~ N(+0.0008, 0.0050)/day` — future ascertainment drift, mean slightly **positive** because
Ituri's 151 samples/day is near the floor of its whole-outbreak range (202–400 through August)
against a national network of 26 laboratories and >4,700 samples/day of stated capacity, so a
volume rebound (which would raise reported counts) is more likely than a further halving.

> **Reported regime: ĝ = −0.00567/day = −3.89%/week, Rt ≈ 0.916.**
> **Latent regime: ĝ = −0.00548/day, Rt ≈ 0.918** — the latent decline is *shallower* than the
> reported one (`asc_offset ~ N(+0.0010, 0.0012)/day`) precisely because Ituri's ascertainment is
> falling, so part of the reported fall is not a fall in transmission.

Both sit between the EID 2007 BDBV post-control benchmark (Rt 0.50, 95% CrI 0.17–1.15) and the
in-repo medRxiv provincial estimates for the week of 6 August (Ituri 0.91, North Kivu 1.23,
Haut-Uélé 1.79), and are reproduced by a two-component reconstruction: Ituri 42.6/day flat plus
North Kivu 19.0/day falling ~30–50%/week and damping gives −3% to −6%/week nationally.

### 4.4 No pharmaceutical effect is assumed

Ervebo frontline vaccination was **officially launched at the Grand Laboratoire in Bunia on 19
September** — the anchor day itself — with MSF support; Tshopo has vaccinated 3,576 of 11,703
targets (30.6%) with 424 thawed doses expiring on 24 September, Bas-Uélé 987. Ervebo is licensed
against *Zaire* ebolavirus; WHO restricted it to research protocols on 31 August; MSF's own BRAVO
observational study (launched 19 Sep, 20,000 frontline workers, 9–12 months) quotes its
investigator: "this vaccine will not end the current outbreak". INRB experimental treatment in
Tshopo covers 146 people. Zero in-window efficacy is assumed, as the brief requires and as the
evidence supports.

---

## 5. Deliverable 3.1 — Numbers

Simulation: 200,000 paths of daily reported new confirmed cases,
`log μ(t) = α + β·τ(t) + step(t) + RW(t) + δ_asc·t + log dow(t)`, where

* `(α, β, φ)` are drawn from the eight-window mixture (window drawn with its BMA weight, then a
  joint normal draw from that window's asymptotic posterior), plus
  **`ε_level ~ N(−0.045, 0.065)`** on `α`. The negative mean shrinks the BMA level (72.9/day)
  toward the realised, day-of-week-adjusted current level (68.2/day), landing at **69.7/day**;
  the sd is **wider than last round's 0.055** because the cohort week is right-truncated *and*
  the ascertainment signal is ambiguous (§9, §10.4);
* `τ(t) = 60(1 − e^{−t/60})` damps the fitted exponential (τ(29)/29 = 0.79). Damping a *decline*
  means the decline flattens rather than accelerates — the conservative choice in an outbreak
  that has reignited provinces three times (Tshopo, Bas-Uélé, and now Dungu on the South Sudan
  border);
* `RW` is a latent random walk, σ = 0.020/day, anchored exactly at zero on the anchor day so that
  the "now" window and the horizon windows in 3.2 share a level;
* `step` is a regime break: probability **0.25** of a growth-rate step of N(0, 0.016)/day at a
  uniformly chosen day 5–25 — the outbreak remains genuinely bimodal, with a collapsing North Kivu
  on one side and a deteriorating Ituri cascade, a new South Sudan-facing zone and MSF's
  undetected chains on the other;
* Observation layer: negative binomial with the window's φ, a shrunk day-of-week factor
  (empirical-Bayes shrinkage 0.5 toward 1, estimated on single-day intervals from 1 August:
  Mon 0.983, Tue 1.008, Wed 1.052, Thu 0.980, Fri 1.056, Sat 0.995, Sun 0.926), a **10%**/week
  chance of a positive batch reconciliation (lognormal, median 8% of that week's baseline) and a
  6%/week chance of a downward harmonisation (~5%). The batch term is **smaller than last round's
  15%/13%** because the post-1-August series shows no batch at all (largest single-day increment
  117); the previous setting added ~+1.9%/week to the reported path, which would have masked most
  of the fitted decline.

Deaths: `new_deaths(t) ~ NB(cfr_inc(t) · conv(latent_cases, kernel)(t))` with
`cfr_inc(0) ~ N(0.478, 0.042)` truncated to [0.36, 0.64], a slow log random walk (σ 0.005/day) and
a **case-mix drift** `δ_mix ~ N(0.0000, 0.0006)/day`. The kernel is a discretised gamma over lags
0–9 days with mean 3.8 d, because **137 of the 224 confirmed deaths in the seven days to 19
September (61.2%) were community deaths confirmed by post-mortem swab** — for those the death *is*
the detection event. `cfr_inc(0) = 0.478` is the lag-deconvolved recent ratio (trailing 7-day
0.475, 14-day 0.491, 21-day 0.483, deflated by exp(g·3.8) for the decline). The mix drift is now
near zero — unlike last round — because the provincial incident ratios have **converged**:
over 13–19 Sep Ituri 144/298 = **0.483** and North Kivu 64/133 = **0.481**, so the Ituri↔North
Kivu share shift no longer moves the national ratio.

**Result (medians; full intervals in the CSV).** Weekly-new medians are the differences of the
cumulative medians, so `cumulative = anchor + Σ weekly-new` holds exactly.

| | +1 (8 d) | +2 (15 d) | +3 (22 d) | +4 (29 d) |
|---|---|---|---|---|
| DRC new cases | **547** | 478 | 471 | 465 |
| DRC cumulative cases | 8,219 [8,086–8,364] | 8,697 [8,410–8,984] | 9,168 [8,691–9,641] | **9,633 [8,939–10,341]** |
| DRC new deaths | **264** | 225 | 222 | 218 |
| DRC cumulative deaths | 3,963 [3,899–4,040] | 4,188 [4,061–4,334] | 4,410 [4,204–4,635] | **4,628 [4,330–4,943]** |

(Square brackets are 90% intervals; 50% intervals are in the CSV.) The +1 increment covers **eight**
days, so it contains Sunday 2026-09-20 plus the whole week to 09-27. On a published-week basis the
path runs 572 (wk 09-13) → ≈478 (wk 09-20, six days observed) → 479 → 478 → 471 → 465, i.e. a
**gentle continued decline of about −1% to −1.5%/week after the step down that has just occurred**
— deliberately shallower than the −3.9%/week reported regime because τ damps it and because the
BMA median sits in the 08-03 window rather than in the two steep short windows. Implied incident
death:case ratio at each horizon **0.483 / 0.471 / 0.471 / 0.469** — inside the [0.36, 0.64] band
and just below `cfr_inc` because deaths lag cases in a falling epidemic. Cumulative CFR drifts
0.4821 → 0.4822 → 0.4815 → 0.4810 → **0.4804**: essentially flat with a hair of downward creep,
which is what an incident ratio slightly below the cumulative CFR produces.

**Uganda:** medians 0 new cases and 0 new deaths at every horizon, cumulative held at 20 / 2.
Upper bounds are deliberately not collapsed: hi90 on cumulative cases **21** and on cumulative
deaths **3** at every horizon, with weekly-new hi90 = 1. Simulated exceedance probabilities:
P(≥1 new case by +k) = 0.055 / 0.097 / 0.133 / **0.165**; P(≥1 new death by +k) = 0.018 / 0.032 /
0.046 / **0.060**. The bound stays at 21 rather than rising because P(≥2 cases by +4) = **0.039 <
0.05** — forcing 22 would manufacture a quantile the draws do not support. The mechanical "width
must widen with horizon" rule is *not* applied to Uganda: its bound is a genuine exceedance
quantile of a rare re-importation, not a width. It is instead required to be non-decreasing and
never to collapse onto the anchor. The death bound carries an explicit **non-collapse floor**
(hi90 = anchor + 1 throughout) because the strict 95th percentile of a 1.8% event at +1 is the
anchor itself.

---

## 6. Deliverable 3.2 — Turning points

Regimes are classified on the **latent transmission path** (day-of-week factors, NB observation
noise, batch reconciliation and ascertainment drift all removed), because the deliverable asks to
separate reporting artefacts from real turns. The latent path is built on an extended grid
t = −12 … +29 with the random walk pinned at zero on the anchor day, so the "now" window and the
horizon windows use the same construction and level uncertainty cancels exactly. Let `W_k` be the
7-day latent incidence ending at horizon k, `W_now` the same window ending at the anchor,
`x_k = ln(W_k/W_now)`, and `m_k` the log change the current regime alone delivers:
**m = −0.0426 / −0.0759 / −0.1056 / −0.1319** (ratios 0.958 / 0.927 / 0.900 / 0.876).

**The regime map is re-centred this round, because the current regime is a decline, not a rise.**
With `U = ln(1.05)` and `w_k = 0.60·(|m_k| + U)`:

| regime | rule | reading at +4 (latent weekly incidence relative to now) |
|---|---|---|
| `peak_decline` | `x_k ≤ m_k − w_k` | ends **≤ 0.786** — the peak is confirmed and the decline is decisively faster than the current drift |
| `continued_trend` | `m_k − w_k < x_k ≤ m_k + w_k` | ends **0.786–0.976** — today's mild-decline regime persists |
| `plateau` | `m_k + w_k < x_k ≤ U` | ends **0.976–1.050** — the decline stalls; net change near zero |
| `reacceleration` | `x_k > U` | ends **> 1.050** — net upward rebound |

The partition is exhaustive and mutually exclusive by construction, and it implements the endpoint
rule the brief specifies (the *net* change at the end of +k, not the extreme touched; up-then-down
classifies as plateau). Under a declining regime the semantic content of `peak_decline` is "the
turn is real and sustained rather than the shallow, partly-artefactual drift the fit shows" — which
is exactly the open question §4.2 poses. A floor of 0.01 is applied to every regime and the
remainder renormalised, so no regime is ruled out.

Deaths ride the **same** latent path convolved with the case→death detection-delay kernel, and are
classified with the **same band half-widths `w_k` measured as deviations from their own regime
centre `m_k^D`** (= −0.0156 / −0.0508 / −0.0823 / −0.1103, shallower than the case centres because
deaths lag). Using deviations rather than absolute thresholds is what makes the two metrics
comparable: the only thing that then differs is the predictive variance of the latent path, which
is genuinely smaller for the lagged, smoothed death series — and that is why the death regime
change comes out at or below the case one at every horizon without any hand adjustment.

| DRC cases | +1 | +2 | +3 | +4 | | DRC deaths | +1 | +2 | +3 | +4 |
|---|---|---|---|---|---|---|---|---|---|---|
| continued_trend | 0.55 | 0.46 | 0.42 | 0.39 | | continued_trend | 0.57 | 0.46 | 0.43 | 0.39 |
| any_substantial_change | 0.45 | 0.54 | 0.58 | 0.61 | | any_substantial_change | 0.43 | 0.54 | 0.57 | 0.61 |
| plateau | 0.15 | 0.15 | 0.15 | 0.14 | | plateau | 0.15 | 0.16 | 0.15 | 0.15 |
| peak_decline | 0.20 | 0.23 | 0.24 | 0.25 | | peak_decline | 0.19 | 0.22 | 0.23 | 0.24 |
| reacceleration | 0.10 | 0.16 | 0.19 | 0.22 | | reacceleration | 0.09 | 0.16 | 0.19 | 0.22 |

Read plainly at +4: **P(latent incidence at or below today's level) = 0.39 + 0.25 + 0.14 = 0.78**;
P(a net rise of more than 5%) = **0.22**. `peak_decline` (0.20 → 0.25) sits **above**
`reacceleration` (0.10 → 0.22) at every horizon — the reverse of the 2026-09-15 round, where a
rising median put reacceleration 0.09 above peak_decline at every horizon. That flip is the honest
reading of a series that has fallen 21% in a week with its largest province's positivity down by a
factor of three. `reacceleration` is nevertheless substantial and rises steadily with horizon,
which is where the Ituri testing contraction, MSF's undetected chains, the ECG's refusal to confirm
the peak, the Tshopo rebound and the new Dungu front are carried.

**Uganda** has zero current incidence, so the regimes are computed in closed form from the same
Gamma-mixed Poisson re-importation hazard as §7: `reacceleration` = P(a confirmed case falls inside
the 14 days — one generation interval — ending at +k), `plateau` = P(a case appeared earlier in the
window and none in the last 14 days, the spec's up-then-down rule), `continued_trend` = P(no case at
all by +k), and `peak_decline` is definitionally unreachable from zero and sits at the 0.01 interior
floor. Uganda cases: continued_trend 0.93 / 0.89 / 0.86 / 0.83, reacceleration 0.05 / 0.09 / 0.09 /
0.09 (flat from +2 because the 14-day window saturates), plateau 0.01 / 0.01 / 0.04 / 0.07. Uganda
deaths use the same hazard thinned by `Q_death = 0.30`, the probability that a re-imported confirmed
case ends in a confirmed death (between Uganda's own realised 2/20 — 3/21 counting the probable
pair — and the BDBV pooled 32.8%; the EID 2007 reanalysis puts post-intervention BDBV CFR at 25.1%):
continued_trend 0.96 / 0.95 / 0.94 / 0.93.

---

## 7. Deliverable 3.3 — Spillover

Method after Chamla et al. 2026 (structure only): a daily Poisson importation hazard proportional
to DRC infectious prevalence, weighted per neighbour by proximity of active transmission × movement
corridor × control/preparedness. Prevalence is taken from the **same simulated latent paths** as §5
and divided by the **same `r_C` draws** as §8, so a path that reaccelerates — or that has a lower
reporting rate and therefore a larger true prevalence — raises its own importation probabilities,
and a path that declines lowers them.

**Total calibration.** Zero land-border exportations to any of the nine in the whole outbreak (the
only realised land-border spillover was to Uganda in May–June; the two other exportations were a
medevac to Germany and an air traveller to France). Expressed in current-week-equivalent exposure
the outbreak has run 7,672 / 477 = **16.08 current-weeks**, so a Jeffreys Gamma(0.5, 16.08)
posterior on the combined weekly hazard gives 0.0311/week and a 29-day P(any) ≈ **0.121** — lower
than last round's 0.158 purely because the current weekly rate has fallen, which is the correct
arithmetic: relative to *today's* incidence the outbreak has now accumulated more exposure with a
realised zero. Against that, three things raise the hazard above the raw base:

1. **Dungu (Haut-Uélé) became the 63rd affected health zone on 18 September and borders South
   Sudan**, and INSP put "strengthen cross-border surveillance with South Sudan" in its key
   messages on both 18 and 19 September — a new cross-border front at the northern edge;
2. **Sud-Ubangi remains affected** on the Ubangi river opposite the Republic of the Congo and one
   province from CAR, with two further community deaths whose samples were still awaiting INRB
   results on 18 September, and its index case demonstrated that a traveller can cross two
   international borders and a third of the country undetected;
3. **Tshopo is rebounding** at the Kisangani river hub, and INSP repeated its call for Fluvial
   Corridor preparedness every day through 19 September.

The combined 29-day hazard at anchor prevalence is therefore set to **Λ = 0.26** (from 0.315 last
round — down, because the national trajectory has turned and North Kivu, which faces Rwanda and
Uganda, has halved). Because the simulated prevalence falls over the window, the realised
`ANY_NEIGHBOUR` imported comes out at **0.2175** at +4 rather than 1 − e^−0.26 = 0.229.

**Weights `w` (share of Λ) and controlled `Rc`.** `Rc` is anchored on the BDBV-specific readiness
scores in the 2nd IHR EC report (Q3 2026 WHO AFRO self-assessment, 11 domains): **Rwanda 94%,
Zambia 70%, South Sudan 65%, Angola 64%, Tanzania 53%, Republic of Congo 50%, CAR 38%; no data for
Burundi or Kenya**, cross-read against the medRxiv finding that readiness gaps are largest in South
Sudan, Burundi and CAR.

| neighbour | w (prev) | Rc | why |
|---|---|---|---|
| South Sudan | **0.398 (0.355)** | 0.80 | **the round's largest change** — Dungu, newly affected on 18 Sep, borders South Sudan and INSP has made cross-border surveillance with South Sudan a key message; Haut-Uélé holds 4.0/day across Wamba, Pawa, Boma Mangbetu, Isiro and now Dungu; WHO's own ranking already put South Sudan top after Uganda. Readiness 65% but concurrent mpox, cholera, measles and polio outbreaks |
| Republic of the Congo | 0.144 (0.150) | 0.60 | Sud-Ubangi still affected on the Ubangi opposite Likouala with two community deaths pending results; Congo-River barge traffic from Kisangani (Tshopo), where notifications have rebounded; "Fleuve Congo Sans Ebola" and INSP's daily Fluvial Corridor call. Readiness 50% |
| Rwanda | **0.134 (0.165)** | 0.25 | **weight cut**: North Kivu, the province that faces Rwanda down the Butembo–Goma axis, has halved, Goma has reported nothing since May, and Kasindi (the North Kivu–Uganda border town) recorded no case in September. Readiness 94%, the best of any neighbour |
| Central African Republic | 0.124 (0.120) | 0.90 | Bas-Uélé notified on 15 Sep then nothing for 48 h but remains active; IOM's SitRep 17 flags high risk to Haut-Mbomou and Mbomou; Sud/Nord-Ubangi sit on the CAR frontier. Detection weakest of any neighbour (readiness 38%); WHO notes CAR was not even included when its modelled estimates were calculated |
| Kenya | 0.060 (0.060) | 0.30 | no DRC land border; Northern Corridor trucking through Uganda — >3,000 crossings a day at Busia, where screening runs only 08:00–18:00 (WHO Kenya, 10 Sep) |
| Burundi | 0.055 (0.058) | 0.65 | borders South Kivu (1 cumulative case, ended in May); IFRC names the Bujumbura–Goma, Bujumbura–Kivu and Bujumbura–Entebbe corridors; no readiness score, flagged among the largest gaps |
| Tanzania | 0.045 (0.047) | 0.50 | borders South Kivu; IOM DTM records travellers leaving Ituri for Tanzania; readiness 53% |
| Zambia | 0.022 (0.025) | 0.40 | no affected province adjacent; readiness 70% |
| Angola | 0.018 (0.020) | 0.45 | no affected province adjacent; readiness 64% |

**Local transmission.** `P(≥1 onward case | importation) = 1 − (1 + Rc/k)^{−k}` with k = 0.18
(Althaus 2015; Lloyd-Smith 2005 for the law): 0.276 at Rc 0.90, 0.263 at 0.80, 0.233 at 0.60, 0.145
at 0.25. This is then delayed by the generation interval — the importation must occur early enough
for a secondary infection to occur inside the horizon — using the distribution of the *first* of
`Rc/P(≥1)` offspring infection times, `1 − (1 − F(t))^m` with F the gamma CDF (mean 15.3, sd 9.3),
thinning the importation hazard day by day.

| | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| South Sudan imported | 0.0276 | 0.0503 | 0.0721 | **0.0930** |
| South Sudan local | 0.0017 | 0.0068 | 0.0128 | 0.0188 |
| Rep. of the Congo imported | 0.0101 | 0.0185 | 0.0268 | **0.0348** |
| Rwanda imported | 0.0094 | 0.0173 | 0.0249 | **0.0324** |
| CAR imported | 0.0087 | 0.0160 | 0.0231 | 0.0301 |
| Kenya imported | 0.0042 | 0.0077 | 0.0112 | 0.0145 |
| Burundi imported | 0.0039 | 0.0071 | 0.0103 | 0.0133 |
| Tanzania / Zambia / Angola imported (+4) | | | | 0.0109 / 0.0054 / 0.0044 |
| **ANY_NEIGHBOUR imported** | 0.0678 | 0.1216 | 0.1714 | **0.2175** |
| **ANY_NEIGHBOUR local** | 0.0039 | 0.0139 | 0.0271 | **0.0403** |

Bounds at +4: max 0.0930 ≤ ANY 0.2175 ≤ Σ 0.2388 ✓, and `ANY = 1 − Π(1−pᵢ)` is **recomputed from
the written 4-dp values**, so the identity holds on the file's own numbers ✓.

**Uganda (inside the affected set, so outside this CSV).** Zero re-importations in the 90 days
(12.86 weeks) since 2026-06-21 under the screened-entry regime → Jeffreys Gamma(0.5, 12.86) per
week, uplifted **×1.35** (against ×1.65 last round) because the two largest Uganda-bound corridors
in the in-repo cross-border file — **Kamango/Busunga** (1,308 daily passengers, Beni territory) and
**Mutwanga/Mpondwe** (1,047) — sit in a North Kivu that has halved, and because Kasindi recorded no
case in September; Uganda's 21-day supervised quarantine for pupils arriving from DR Congo remains
in force. `λ ~ Gamma(0.5, scale 0.105)/week` ⇒ P(≥1 by +k) = **0.055 / 0.097 / 0.133 / 0.165**.

---

## 8. Deliverable 3.4 — Underreporting (nowcast at 2026-09-19)

### DRC cases

Three in-repo official anchors: the **WHO 2nd IHR Emergency Committee report** (28 Aug 2026,
indicators as of 12 Aug) states that "triangulation across multiple methods and data sources
further estimated that the **true size of the epidemic is 3 to 4 times larger** than reflected by
surveillance data" ⇒ `r_C ∈ [0.25, 0.333]`; Africa CDC's Yap Boum (21 Aug) put detection at
**30–40%** ⇒ [0.30, 0.40]; Africa CDC **restated on 2 September that the true number may be 3×
recorded** ⇒ 0.333. Their central values average 0.32. The prior is shrunk below that to
**`r_C ~ logNormal(ln 0.295, 0.30)`** — marginally below last round's ln 0.298 — for reasons
specific to this week:

* **Ituri's testing volume has halved while its positivity has more than doubled** (294 → 211 →
  151 samples; 10.2% → 20.9% → 25.2%), which under the in-repo Tambe framework is a laboratory-
  constraint / selective-testing signature, not falling incidence — and Ituri is 63% of national
  cases;
* the **alert cascade is degrading**: verification 89.4% → 82.9% over the week to 13 Sep,
  investigation below 100% for the first time (97.7% on 19 Sep), validated suspects swinging
  1,329 → 360 in a day;
* **Africa CDC's ECG (16 Sep)** states that the headline ~87% contact-tracing rate "taking into
  considerations the expected contacts should be less than 25%";
* **MSF (20 Sep)**: undetected transmission chains "appear already established in the main
  epidemic hotspots", and falling treatment-centre admissions cannot be read as falling
  transmission;
* Sud-Ubangi transmits no alert data at all on most days; Tshopo has five notified resistances of
  which only two were broken.

Against these, **North Kivu's ascertainment is visibly improving** (cumulative CFR 61.9% on 12 Sep
→ **60.6%** on 19 Sep; incident ratio 0.481, now level with Ituri's 0.483) and national diagnostic
capacity has expanded to 26 laboratories and >4,700 samples/day — which is why the prior is not
pushed lower still.

### DRC deaths — community-death arithmetic

With `s` the share of confirmed deaths that are community deaths confirmed by post-mortem swab,
`D_f` facility (CTE) deaths fully ascertained and `a_c` the ascertainment of community deaths,
reported community deaths = `s/(1−s)·D_f` regardless of `a_c`, true deaths =
`D_f(1 + s/((1−s)a_c))`, so

> **`r_D = a_c / (a_c(1−s) + s)`.**

From the INSP daily community/CTE split, the seven days to 19 September: 23/12, 26/9, 16/16, 18/10,
16/18, 25/12, 13/10 ⇒ **137/224 = 0.612**; over the fortnight 0.649. Africa CDC's ECG independently
puts community deaths "around 60% of reported deaths". `s ~ N(0.625, 0.035)` — **materially lower
than last round's 0.695**, and mechanically that raises `r_D`, because a smaller share of deaths is
occurring outside the facilities where ascertainment is complete. Swab yield `~ N(0.600, 0.080)`;
alert capture `~ Beta(8.5, 5.5)` (mean 0.607), held down by documented refusals of post-mortem
sampling. `a_c = capture × yield` (mean 0.364) ⇒ `r_D ≈ 0.364/(0.364·0.375 + 0.625) = 0.478`.

### Joint reweighting

The two are reweighted by the requirement that the implied **true CFR** `= 0.4821 · r_C/r_D` be
plausible for BDBV. Prior: logNormal(median 0.330, σ 0.25) truncated to [0.20, 0.60] — anchored on
EClinicalMedicine's pooled **32.8% (95% CI 25.8–40.2)** over 1,593 cases, with BMC Infect Dis's
25–51% and CDC MMWR's 25–50% as the outer envelope, and cross-checked against the EID 16 Sep
reanalysis of Uganda 2007 (**31.4% pre-intervention, 25.1% post-intervention**, adjusted for ~15%
under-ascertainment).

| country | metric | reporting_rate | underreporting_rate | factor |
|---|---|---|---|---|
| DRC | cases | **0.301** [0.260–0.348] (90% 0.210–0.429) | 0.699 | **3.32** [2.87–3.85] (90% 2.33–4.75) |
| DRC | deaths | **0.474** [0.416–0.534] (90% 0.336–0.618) | 0.526 | **2.11** [1.87–2.40] |
| Uganda | cases | **0.895** [0.847–0.926] (90% 0.757–0.947) | 0.105 | **1.12** |
| Uganda | deaths | **0.602** [0.546–0.638] (90% 0.444–0.661) | 0.398 | **1.66** |

Implied true DRC burden at the anchor: **≈ 25,500 cases** (50% CI 22,000–29,500; 90% CI
17,900–36,500) and **≈ 7,800 deaths**, true CFR **0.306** implied by the published median rates
(simulated median 0.308) — inside the 25.8–40.2% meta-analysed range and close to the EID 2007
post-intervention benchmark of 25.1%. The case multiplier 3.32× sits squarely inside WHO's stated
3–4× and just above Africa CDC's 3×.

**Uganda** is anchored on a hard in-repo datapoint rather than a hidden-chain prior alone:
**WHO's weekly external situation reports 12–17 record 20 confirmed cases and 2 confirmed deaths
*plus 1 probable case and 1 probable death* — 21 total cases and 3 total deaths.** So the confirmed
counts already fall short of the officially recognised burden by at least one case and one death,
capping `r_C ≤ 20/21 = 0.952` and `r_D ≤ 2/3 = 0.667`. Further hidden cases `H ~ Gamma(1.1, 1.7)`
(mean 1.9) give `r_C = 20/(21+H)` and `r_D = 2/(3 + H·CFR_true)` with `CFR_true ~ N(0.26, 0.09)`.
Deaths score much worse than cases in Uganda purely because the denominator is 3: one unrecognised
death moves the ratio far more than one unrecognised case. `reporting_rate` never reaches 1.0
(hi90 0.947). **Uganda underreporting ≤ DRC underreporting at every one of the five quantiles, for
both metrics** ✓.

---

## 9. Deliverable 3.5 — Late reporting (cohort week ending 2026-09-20)

**Cohort convention.** The cohort is the **occurrence week** — cases that truly became cases in the
week 14–20 September — not the publication week. This is the only reading under which "that week's
*true* cases" is meaningful, and it is what makes 3.5 distinct from 3.4: `ρ₀` absorbs
onset-to-confirmation delay as well as publication completeness. It also means the published
increments are not predicted to be revised downward: the DRC series is a confirmation-date
cumulative, so late arrivals show up as extra cases in *later* published weeks, which is exactly
what the batch-reconciliation term in §5 does.

Structure follows Höhle & an der Heiden. With `ρ_k` the share of the cohort's *eventual* reports in
the published national stream by the end of horizon k,

`unreported_this_week = 1 − ρ₀·r`,  `still_unreported_+k = 1 − ρ_k·r`,
`late_report_+k = (ρ_k − ρ_{k−1})·r`,

with `r` the **same reporting-rate draw as §8** — which is why 3.4 and 3.5 cannot double-count and
why `still_unreported_+4 → underreporting_rate` by construction.

`ρ₀` for DRC cases ~ N(0.690, 0.090): the anchor is Saturday 2026-09-19, so one of the cohort's
seven days (Sunday 09-20) is missing from the series altogether — 0.868 (the dow-weighted Mon–Sat
share, 6.074/7) × ≈ 0.795 (onset-to-confirmation and reconciliation) ≈ 0.69. It is **lower than
last round's 0.700** because Ituri's halved testing volume means more of the cohort's specimens are
still queued. Deaths get `ρ₀ ~ N(0.668, 0.095)` — a larger recoverable delay, matching WHO's
174/470 = 37% retrospective share for deaths against 272/839 = 32% for cases in the reconciliation
week. The weekly catch-up hazard is drawn per path (Beta with mean 0.55 for cases, 0.47 for deaths,
concentration 8, sd ≈ 0.17) — the deliverable asks explicitly to weigh fast lab catch-up against a
dragged backlog, and the in-repo evidence supports both simultaneously (26 active laboratories with
>4,700 samples/day of capacity, against Sud-Ubangi transmitting nothing, South Kivu absent from the
18 September alert table, and a body at CM Horizon in Makiso-Kisangani that could not be swabbed on
15 September because no sampling team could be mobilised). A residual `~ Beta(2, 60)` never closes.
Uganda gets `ρ₀` 0.875 (cases) / 0.850 (deaths): the dashboard has been dormant since the
end-of-outbreak declaration ("updated 56 days ago") but a new case would be announced immediately,
as every case in May–June was. For Uganda these are structural (conditional) quantities — the cohort
week's true count is almost certainly zero.

| | DRC cases | DRC deaths | Uganda cases | Uganda deaths |
|---|---|---|---|---|
| unreported_this_week | **0.794** [0.755–0.826] (90% 0.689–0.866) | **0.687** [0.635–0.734] | 0.226 | 0.497 |
| late_report +1 / +2 / +3 / +4 | 0.043 / 0.018 / 0.008 / 0.004 | 0.061 / 0.031 / 0.016 / 0.009 | 0.046 / 0.017 / 0.006 / 0.002 | 0.033 / 0.015 / 0.007 / 0.003 |
| still_unreported +1 / +2 / +3 / +4 | 0.751 / 0.733 / 0.725 / **0.721** | 0.626 / 0.595 / 0.579 / **0.570** | 0.180 / 0.163 / 0.157 / **0.155** | 0.464 / 0.449 / 0.442 / **0.439** |

Arithmetic check, DRC cases: 0.043 + 0.018 + 0.008 + 0.004 + 0.721 = 0.794 ✓ (the identity is
enforced *exactly on the written 3-dp medians* in the writer, and the validator re-derives it row by
row). The recoverable part is 0.794 − 0.721 = **0.073 of the week's true cases**, which is
0.073/0.301 = **24.3% of that cohort's eventual reports arriving after the week closed** — as it
must be when one of the seven days is not yet published, and still smaller than WHO's 32%
retrospective share for the exceptional batch week to 26 July. For deaths: 0.687 − 0.570 = 0.117,
i.e. 0.117/0.474 = **24.6% of eventual reports** arriving late, against WHO's 37% for that batch
week.

**A note on the intervals.** The two coherence identities are enforced *exactly on the medians*.
They cannot also hold column-by-column at the other quantiles while every row stays ascending,
because `late_report_fraction` is **negatively rank-correlated** with the two residual quantities:
a path with a high reporting rate has less permanently unreported but *more* to backfill, so the
q-th quantile of the residuals pairs with the (1−q)-th quantile of the increment. The lo/hi columns
are therefore the honest marginal quantiles of each quantity, shifted onto the identity-consistent
median; the validator checks the identities on the medians and, at every quantile, the relations
that are well posed (still ≤ unrep, still non-increasing, late ≥ 0.001 and decaying, fractions in
[0,1], still_+4 ≥ underreporting_rate).

---

## 10. Cross-deliverable coherence (Step 4)

1. **Numbers ↔ turning points.** The weekly-equivalent median runs ≈478 (current week) → 479 → 478
   → 471 → 465, a decline of about −1%/week on top of a step already taken, and the latent regime
   is Rt ≈ 0.918. The rule's second clause therefore binds and is satisfied: `plateau` +
   `peak_decline` is substantial at every horizon (0.35 / 0.38 / 0.39 / **0.39** for cases) and
   `peak_decline` alone (0.20 → 0.25) exceeds `reacceleration` (0.10 → 0.22) at every horizon — the
   exact reverse of the 2026-09-15 round, as a median that has flipped from rising to falling
   demands. `continued_trend` remains the single largest regime at +1 (0.55) because the current
   regime *is* a mild decline, and it decays to 0.39 at +4 as four weeks of regime uncertainty
   accumulate. Both the median path and the regime probabilities come from the same simulated
   paths, so no turning point is imposed that the paths do not produce: the mild decline *is* the
   fitted current regime (§4.3), and the steep short-window decline is not extrapolated because τ
   damps it and the two shortest windows carry only 0.25 of the mixture weight between them.
2. **Numbers ↔ underreporting.** The reporting rate is wide (DRC cases 90% CI 0.210–0.429, a
   2.04-fold span) and that width is carried into the numbers: the +4 cumulative increment 90%
   interval is **[1,267, 2,669] around a median of 1,961**, i.e. [0.65×, 1.36×]. The
   ascertainment-drift term (σ 0.0050/day, ±15% over four weeks) is the explicit channel by which
   detection uncertainty widens the reported-count intervals. The CFR path matches the
   case-versus-death ascertainment gap: `r_D/r_C = 0.474/0.301 = 1.575`, so the *reported* CFR must
   exceed the true CFR by about that factor. The true CFR implied by the two published median rates
   is `0.4821 × 0.301/0.474 = 0.3062`, and 0.3062 × 1.575 = **0.4821**, reproducing the observed
   reported CFR to four decimals. The forecast has the reported CFR drifting 0.4821 → 0.4804 while
   the implied true CFR stays at 0.31 — the two moving parts (a falling incident ratio in a
   declining epidemic, and now-converged provincial ratios that no longer push the mix) very nearly
   cancel.
3. **Late reporting ↔ underreporting.** `still_unreported_+4` (DRC cases 0.721, deaths 0.570;
   Uganda 0.155, 0.439) is ≥ `underreporting_rate` (0.699, 0.526, 0.105, 0.398) **at every one of
   the five quantiles** and of the same order in every case — the median gap is +2.2 points for DRC
   cases, +4.4 for DRC deaths, +4.1 for Uganda deaths and +5.0 for Uganda cases — because both are
   computed from the same `r` draw with `still_+4 = 1 − ρ₄·r` and `ρ₄` just short of 1. No backfill
   is counted as permanent undercount and no permanent undercount is counted as backfill.
4. **Late reporting ↔ numbers.** `unreported_this_week` is large (DRC cases 0.794) and ~24% of the
   cohort's eventual reports are still to arrive. That is the explicit reason (a) `ε_level` was
   widened from 0.055 to **0.065**, widening the near-term intervals — the 90% interval on the
   8-day increment is [414, 692] around 547, roughly −24%/+27%, about 2× the observed week-to-week
   variability of the reported series; and (b) the level shrinkage stops at −4.5% rather than
   adopting the observed last week outright: the model's anchor level of 69.7/day is 2.2% **above**
   the day-of-week-adjusted realised level of 68.2/day, precisely because the cohort week is
   right-truncated and its missing Sunday and queued Ituri specimens have yet to land. Symmetrically
   the dip is *not* dismissed: 0.25 of the mixture weight now sits on the two steepest declining
   windows, and the completeness slope correction was **halved** (to +0.0003/day) so that a positive
   correction and an explicit batch term do not double-count the same backfill.
5. **Spillover ↔ the rest.** Same affected set, same anchors, same hotspot read. The importation
   hazard is driven path-by-path by the *simulated latent prevalence* from §5 divided by the *same
   `r_C` draws* as §8, so a path that reaccelerates or that has a lower reporting rate raises its
   own spillover probabilities; the falling prevalence is why `ANY_NEIGHBOUR` at +4 comes out at
   0.2175 rather than the 0.229 that Λ = 0.26 would give at a flat anchor prevalence, and why it
   falls from 0.2702 last round. The hotspot reads line up exactly with §4.2: Dungu newly affected
   on the South Sudan border is why South Sudan's weight rises 0.355 → 0.398 and why it alone
   accounts for 43% of the combined hazard; the halving of North Kivu, Goma silent since May and
   Kasindi case-free in September are why Rwanda's weight falls 0.165 → 0.134 and why the Uganda
   re-importation uplift falls ×1.65 → ×1.35; Sud-Ubangi's two pending community deaths and the
   Tshopo/Kisangani rebound are why the Republic of the Congo and CAR hold their weights while the
   total hazard falls. Uganda's 0.165 re-importation probability is the same number that appears in
   its `reacceleration` column (0.09 at +4, the 14-day-window form of it) and in its numbers upside
   (cumulative cases hi90 21, deaths hi90 3).
6. **Calibration feedback from the previous round — a miss that this round acts on.** The
   2026-09-15 round put the +1 (2026-09-20) cumulative case median at **7,894**, 50%
   [7,841, 7,955], 90% [7,775, 8,069]. The realised value through 2026-09-19 is **7,672** and,
   adding a Sunday at the shrunk day-of-week factor (0.926 × ≈69 ≈ 64), ≈ **7,736** — **below the
   90% lower bound**. Deaths: median **3,816**, 90% [3,743, 3,909]; realised 3,699 + ≈ 30 ≈
   **3,729** — also below lo90. Both metrics therefore came in under the prior round's whole 90%
   interval, in the opposite direction to the two rounds before it. The prior round over-read the
   early-September North Kivu surge (which has since collapsed) and under-weighted the declining
   windows. This round consequently: puts 0.25 of the BMA weight on the two steepest *declining*
   windows; shrinks the level 4.5% toward the realised week rather than 3.5%; cuts the batch
   reconciliation term that had been adding ~+1.9%/week to the reported path; widens `ε_level` from
   0.055 to 0.065; and flips `peak_decline` above `reacceleration` at every horizon. It stops short
   of adopting the −17%/week short-window estimate, because the Ituri testing contraction, the
   degrading alert cascade, MSF's undetected chains and the ECG's explicit refusal to confirm the
   peak all say that part of the reported fall is not a fall in transmission.

---

## 11. Self-check

`reasoning/2026-09-22_all-forecast-full_validate.py` runs **1,210 checks — all pass**: header
strings; row counts (16 / 40 / 8+8 / 6 / 18 per country or neighbour); `forecast_date`,
`anchor_date`, `days_from_anchor` and `horizon_date` identical across all five files, with every
horizon date verified to be a Sunday and exactly 8/15/22/29 days from the anchor; interval ordering
`lo90 ≤ lo50 ≤ median ≤ hi50 ≤ hi90` on every banded row; non-negative integers,
`cumulative = anchor + Σ weekly-new` exactly, `cumulative lo90 ≥ anchor`, DRC 90% widths widening
with horizon, no cumulative hi90 collapsed to the anchor and no weekly-new hi90 collapsed to zero,
incident death:case ratio in [0.36, 0.64] and cumulative CFR in [0.44, 0.52] at every horizon;
regimes summing to 1 with `continued_trend + any_substantial_change = 1`,
`any_substantial_change = plateau + peak_decline + reacceleration`, death change ≤ case change at
every horizon, and every probability strictly interior at 2 dp; spillover non-decreasing with
`local ≤ imported`, `max ≤ ANY ≤ Σ` and `ANY = 1 − Π(1−pᵢ)` to 4 dp on the file's own values;
underreporting transform coherence (`1 − rate`, `1/rate`) quantile by quantile with Uganda ≤ DRC at
all five quantiles and `reporting_rate` hi90 < 1.0; late-reporting identities exact on the written
medians, `still ≤ unrep`, monotone `still_unreported` and decaying `late_report` increments,
fractions in [0, 1], and `still_+4 ≥ underreporting_rate` at every quantile; plus the anchors
themselves re-read from `DRC_numerical_data_daily.csv` (7,614 / 3,676 at 2026-09-18),
`spread_summary.json` (the literal string "7,672 confirmed cases and 3,699 confirmed deaths" from
INSP SitRep N°128) and the Uganda dashboard snapshot (20 / 2).

Every outbreak figure in this document traces to a file under `data/`; every method or parameter
brought from outside is cited in §1.2 with its URL and date.
