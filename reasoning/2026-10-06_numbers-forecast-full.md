# Four-week-ahead reported-numbers forecast — 2026 Bundibugyo virus disease outbreak, DR Congo

**forecast_date** 2026-10-06 · **information cutoff** 2026-10-06T00:00:00Z · **country** DRC only
**Output** `forecasts/numbers/2026-10-06_full.csv` (16 rows: cases/deaths × new/cumulative × +1…+4)

This forecast is about **reported confirmed counts only** — the two national series
`national_cumulative_confirmed_cases` and `national_cumulative_confirmed_deaths`. It says nothing
about true incidence, about under-ascertainment, about spillover to other countries, or about
whether the epidemic curve has formally turned.

**Scripts — every CSV value is produced by these, none is typed in:**

| file | role |
|---|---|
| `reasoning/code/2026-10-06_numbers-forecast-full_fit.py` | reads the in-repo series and summaries; derives the anchor, the horizons, the anchor-aligned weekly blocks, the provincial case splits, the provincial laboratory denominators, the provincial death series and the national daily sample/positivity/death-stream diagnostics; scores the previous run; writes the frame |
| `reasoning/code/2026-10-06_numbers-forecast-full_frame.json` | the frame — the only source of outbreak numbers the model consumes |
| `reasoning/code/2026-10-06_numbers-forecast-full_model.py` | the joint predictive simulation and the CSV writer (`self-check: PASS`) |
| `reasoning/code/2026-10-06_numbers-forecast-full_sim.json` | parameters, deterministic central path, re-centring factors, the 16 rows |
| `reasoning/code/2026-10-06_numbers-forecast-full_validate.py` | independent re-derivation from the raw series, the full self-check, naive-benchmark placement, width calibration, and the scoring of past runs (`VALIDATION PASS`, 101 checks, 0 failures) |

---

## 1. Anchor and horizons

`data/processed/DRC_numerical_data_daily.csv` runs to **2026-10-02**, which is the last date on or
before the cutoff carrying either cumulative confirmed cases or cumulative confirmed deaths. The
validator re-derives this from the raw CSV rather than trusting the frame.

| | value |
|---|---|
| **anchor_date** | **2026-10-02** (a Friday) |
| **anchor cumulative confirmed cases** | **8,442** |
| **anchor cumulative confirmed deaths** | **4,080** |
| cumulative crude CFR at the anchor | 48.33% |

| horizon | date | days_from_anchor | block covered | block length |
|---|---|---|---|---|
| +1 | 2026-10-11 | **9** | 3 – 11 Oct inclusive | **9 days (bridging)** |
| +2 | 2026-10-18 | 16 | 12 – 18 Oct | 7 days |
| +3 | 2026-10-25 | 23 | 19 – 25 Oct | 7 days |
| +4 | 2026-11-01 | 30 | 26 Oct – 1 Nov | 7 days |

**Provenance and cross-checks.** The narrative in `data/spread-summaries/spread_summary.json`
reproduces INSP SitRep n°141 for the reporting day of 2 October: *66 new confirmed cases … taking
the national cumulative total to 8,442 confirmed cases and 4,080 confirmed deaths (case fatality
48.3%) with 2,213 people recovered; of 323 samples analysed, 66 were positive* — matching the CSV
row exactly. Two independent external checks also match the series exactly:

- WHO Disease Outbreak News **DON618** (25 September 2026,
  <https://www.who.int/emergencies/disease-outbreak-news/item/2026-DON618>) gives **7,890 confirmed
  cases and 3,799 deaths as of 23 September 2026** — the series' 2026-09-23 row is 7,890 / 3,799.
- *World Socialist Web Site* (French, 4 October 2026,
  <https://www.wsws.org/fr/articles/2026/10/04/unua-o04.html>) gives 8,300 cases and 4,018 deaths —
  the series' 2026-09-30 row exactly. Actualité.cd (2 October 2026,
  <https://actualite.cd/2026/10/02/rdc-ebola-le-bilan-depasse-les-4-000-morts-selon-linstitut-national-de-sante-publique>)
  reports the toll passing 4,000, consistent with the 4,018 of 30 September.

**Disagreements with the series, flagged and not resolved.**
`data/web_research/other_findings_summary.json` records that wire-service cumulative pairs lag the
national series by days and that the prime minister told the UN General Assembly on 23 September of
"more than 3,300 deaths", some 500 below what national reporting carried for the same week. It also
records three incompatible framings of the outbreak's rank against the 2014–16 West Africa
epidemic. `data/context-summaries/context_summary.json` records (2 October) that Africa CDC has to
carry forward or drop components of the national situation report — the count of active health
zones was absent from reports n°136 and n°140 and the infected-health-worker total from n°141.
**None of these touch the two forecast metrics**, whose daily rows are internally consistent with
the SitRep narratives on every day of the anchor week. One in-repo data-quality note carried over
from the previous run still stands: the column `national_suspected_cases_in_isolation` holds
national-samples-analysed values rather than patients in isolation on 23–25 September; the two
forecast metrics are unaffected.

---

## 2. Scoring the previous run — what changed as a result

The 2026-09-29 run (`forecasts/numbers/2026-09-29_full.csv`, anchor 2026-09-26: 8,067 / 3,901) had
its +1 horizon at 2026-10-04. The series now reaches 2026-10-02, so six of those eight days are
observed. Computed by `..._fit.py` and re-checked by `..._validate.py`:

| metric | +1 forecast median (8-day block) | observed 27 Sep – 2 Oct (6 days) | pace extrapolated to 8 days | where that sits in the forecast |
|---|---|---|---|---|
| cases | 412 (51.5/day) | **375 (62.5/day)** | **500** | **~83rd percentile** |
| deaths | 205 (25.6/day) | **179 (29.8/day)** | **239** | **~78th percentile** |

**The previous run under-forecast.** It assumed a real and continuing decline of −8.7%/week,
anchored on the week ending 2026-09-26 (395 cases, Saturday-aligned) — which was the *lowest* week
of the outbreak since mid-July. The following week rebounded.

A longer audit, over all 60 scored DRC "new" points from this repo's past runs, shows the opposite
systematic error for most of the record:

| horizon | n | 50% coverage | 90% coverage | mean log(observed / median) | sd |
|---|---|---|---|---|---|
| +1 | 18 | 0.50 | 0.94 | −0.064 | 0.220 |
| +2 | 16 | 0.44 | 0.81 | −0.136 | 0.320 |
| +3 | 14 | 0.57 | 1.00 | −0.149 | 0.261 |
| +4 | 12 | 0.67 | 0.83 | −0.206 | 0.306 |

So the **interval widths have been well calibrated** (50% coverage 0.53, 90% coverage 0.90 overall)
but the **medians have chased the most recent week in both directions** — over-forecasting through
August–mid-September, then under-forecasting once the series dipped and rebounded.

**Three changes follow, each named in the code:**

1. **`TREND_WEIGHTS` — stop anchoring on the last week.** The anchor level is now an exponentially
   weighted geometric mean of the last three complete weekly blocks, detrended to the anchor week,
   instead of the raw anchor week. The residuals around an 8-week log-linear trend have a *negative*
   lag-1 autocorrelation (−0.17 for cases, −0.27 for deaths), so a high week tends to be followed
   by a lower one and vice versa; the anchor week (453) sits 5.6% *above* the 8-week trend level
   (428.8), exactly as the previous run's anchor sat below it.
2. **`CENTRAL_R` — a much shallower decline.** The mixture rate is **−0.0388/week**, against
   −0.0855/week last week.
3. **`RECENTRE_TO_CENTRAL_PATH` — the simulated median is pinned to the documented central path**
   (§6), so the mixture's own skew cannot silently move the forecast.

---

## 3. What the series says

Non-overlapping 7-day blocks ending at the anchor (a Friday), so every block is day-of-week
balanced. Printed by `..._fit.py`:

| block ending | new confirmed cases | ×prev | new confirmed deaths | ×prev | κ = D/C |
|---|---|---|---|---|---|
| 2026-07-24 | 808 | 2.051 | 461 | 2.086 | 0.571 |
| 2026-07-31 | 599 | 0.741 | 267 | 0.579 | 0.446 |
| 2026-08-07 | 535 | 0.893 | 295 | 1.105 | 0.551 |
| 2026-08-14 | 634 | 1.185 | 356 | 1.207 | 0.561 |
| 2026-08-21 | 615 | 0.970 | 334 | 0.938 | 0.543 |
| 2026-08-28 | 487 | 0.792 | 256 | 0.766 | 0.526 |
| 2026-09-04 | 577 | 1.185 | 272 | 1.062 | 0.471 |
| 2026-09-11 | 591 | 1.024 | 303 | 1.114 | 0.513 |
| 2026-09-18 | 501 | 0.848 | 239 | 0.789 | 0.477 |
| 2026-09-25 | 375 | **0.749** | 176 | 0.736 | 0.469 |
| **2026-10-02 (anchor)** | **453** | **1.208** | **228** | **1.295** | **0.503** |

The 2026-07-24 block contains the **22 July harmonisation lump** (+369 cases and +236 deaths on one
day), carried separately as artefact **A2** rather than smoothed away.

**The estimators have converged, and they now disagree much less than last week.** Mean log weekly
case ratio: last 2 **−0.050**, last 3 **−0.089**, last 4 −0.061, last 5 −0.015, last 8 −0.021.
Day-of-week-balanced log-linear fits ending at the anchor:

| window | cases r/week | fitted level at the anchor | residual sd | deaths r/week |
|---|---|---|---|---|
| last 4 blocks | −0.1087 | 402.3 | 0.157 | −0.1159 |
| last 5 blocks | −0.0939 | 408.3 | 0.131 | −0.0896 |
| last 6 blocks | −0.0520 | 431.8 | 0.152 | −0.0606 |
| **last 8 blocks** | **−0.0562** | **428.8** | **0.125** | −0.0764 |
| last 10 blocks | −0.0371 | 448.9 | 0.127 | −0.0440 |

A WHO-style 21-day comparison on the same series: **1,329 confirmed cases in 12 Sep – 2 Oct against
1,655 in 22 Aug – 12 Sep, −19.7%, i.e. −0.0731/week**; deaths 643 against 831, −22.6%,
−0.0855/week.

So the plausible range for the current national rate is roughly **−0.02 to −0.11/week**, against a
factor-of-eight spread last week. The single week-to-week ratio is the noisy part: sd of the log
weekly case ratio over the last eight ratios is **0.192** (deaths 0.219).

**There is no single-day lump in the anchor week.** Daily new confirmed cases 26 Sep – 2 Oct ran
78, 49, 55, 53, 76, 76, 66 (= 453) and deaths 49, 23, 30, 28, 36, 24, 38 (= 228). The rebound is
spread across the week, and the week's *last four days* (53, 76, 76, 66 = 67.8/day) ran above its
first three (78, 49, 55 = 60.7/day).

---

## 4. Is the rebound real, or is it detection? — the denominator test

Provincial case splits are parsed out of the INSP SitRep narratives in `spread_summary.json`;
**all 7 days of the anchor week parse and the splits sum to 453 exactly**, matching the national
block (prev week likewise, 7/7 days, sum 375). Laboratory denominators are parsed out of
`npi_summary.json`. Both parsers and the sum check are in `..._fit.py`.

| province | cases prev wk → anchor wk | samples/day prev → anchor | positivity prev → anchor | volume test (20%) | positivity test (5 pp) | Chiu index | reading |
|---|---|---|---|---|---|---|---|
| **Ituri** | 223 → **272** (+22.0%) | 200.4 → **199.3** (−0.6%) | 15.89% → **19.50%** (**+3.60 pp**) | not crossed | not crossed | **+22.3%** | **genuine rise, not a testing artefact** |
| **North Kivu** | 118 → **151** (+28.0%) | 167.1 → **148.6** (**−11.1%**) | 10.09% → **14.52%** (**+4.43 pp**) | not crossed | not crossed | **+35.7%** | **genuine rise, and probably understated** |
| **Haut-Uélé** | 26 → **24** (−7.7%) | 15.6 → 16.7 (+7.3%) | 23.85% → 20.51% (−3.34 pp) | not crossed | not crossed | −10.9% | mild genuine decline |
| Tshopo | 5 → **5** | 6.3 → 7.7 (+22.7%) | 11.36% → 9.26% | — | — | −9.7% | single digits; INSP reports a "lull" 1–2 Oct |
| Bas-Uélé | 2 → **1** | 6.4 → 7.2 | 4.44% → 2.78% | — | — | −33.9% | sporadic |

The 5-percentage-point / 20%-volume threshold framework is the one used in the in-repo laboratory
study (`flexible_summary.json` entry 71, Preprints.org, 3 August 2026, Elvis Akem Tambe,
<https://doi.org/10.20944/preprints202608.0100.v1>). The ascertainment index of Chiu &
Ndeffo-Mbah (*PLoS Comput Biol* 2021;17(9):e1009374,
<https://doi.org/10.1371/journal.pcbi.1009374>; undiagnosed prevalence ∝ √(positivity × case rate))
is computed on matched days only.

**The conclusion is the opposite of last week's.** Last week Ituri's positivity *fell* 6.56 pp on
*rising* test volume — the clean signature of a real fall, which is why the previous run set a
−0.105/week Ituri rate. This week Ituri's positivity *rose* 3.60 pp on *flat* volume and North
Kivu's rose 4.43 pp on *falling* volume. More cases on the same or fewer tests is not a detection
artefact; it is a genuine rise in the detected infection pressure, and in North Kivu's case the
reported count is the one most likely to be detection-limited.

**Three corroborations:**

1. **National positivity is rising while national testing falls.** National matched samples
   2,771 → **2,642** across the two weeks. Daily national positivity across the anchor week ran
   14.5%, 16.2%, 16.0%, 16.8%, **20.4%** (28 Sep – 2 Oct), the last being the highest of the series
   on only 323 samples.
2. **The community post-mortem share of confirmed deaths rose 60.8% → 70.4%** (matched 6 days each
   week). A larger share of confirmations arriving via post-mortem swab of community deaths, rather
   than via living cases, is the signature of ascertainment of living cases weakening relative to
   the epidemic.
3. **North Kivu overtook Ituri for the first time.** SitRep n°141 (2 October) records North Kivu
   (33) above Ituri (28) and one newly affected health zone, **Alimbongo in North Kivu**, taking the
   outbreak to 64 of 167 health zones in seven provinces. *WSWS* (4 October 2026) reports North
   Kivu's share of newly detected cases rising from 9% to 36% over four reporting periods and the
   centre of gravity shifting ~61 km south-west along National Route 4 from Bunia to Beni, Butembo
   and Katwa, with all 29 beds at the MSF-run Kitatumba treatment centre in Butembo occupied.

**And one that cuts the other way.** WHO DON618 (25 September, data to 23 September) describes *"a
resurgence in early September followed by a decline over the most recent reporting days"*, with
Ituri declining gradually from its mid-August peak and North Kivu declining from a mid-September
peak. Radio Okapi (27 September, via `effectiveness_summary.json`) reports the health ministry
describing a "globally favourable evolution" nationally — falling cases, deaths, positivity and
reproduction number, with seven health zones past 42 days without a case on data to 22 September.
**Both of those readings predate the anchor week by 7–10 days**, and the series has since rebounded
in exactly the two provinces they named as declining. They are the main reason the central rate
stays negative rather than going flat.

---

## 5. Reporting artefacts carried explicitly

Each is a named parameter in `..._model.py` with its own probability and magnitude. None is applied
to the central path; all of them shape the bands.

| id | process | parameterisation | evidence |
|---|---|---|---|
| **A1** | **Reporting suppression** from a responder stoppage or an access/security incident — transient (one block), not given back, because a community death not swabbed at the time is never confirmed later | P = **0.20** per block, multiplier U(0.80, 0.95) | WHO reported as saying the country "is running out of health workers", repeated strikes over delayed or missing payments, and 50 health-worker deaths since 15 May (AP copy via ABC/NBC, 28 Sep 2026, `effectiveness_summary.json`); fatal clash at a Beni burial on 24 Sep with street protests (`acceptance_summary.json`); a ruling-party official beaten to death in Butembo on 27 Sep after a radio programme in which he affirmed Ebola's existence (`other_findings_summary.json`, motive unestablished); ICRC recording ≥11 violent incidents against Movement volunteers (`flexible_summary.json`) |
| **A2** | **Backlog / harmonisation lump** — an additive one-off | P = **0.05** per block, size U(60, 320) cases, deaths at 0.55 × the case lump | the single observed event, 22 July 2026: +369 confirmed cases and +236 confirmed deaths on one day (deaths/cases 0.64); ten weeks with no repeat |
| **A3** | **North Kivu detection catch-up** — persistent (a level shift on the North Kivu component only, never given back) | P = **0.12** per block, multiplier U(1.05, 1.20) | NK samples/day −11.1% while positivity +4.43 pp and the Chiu index +35.7%; Butembo's MSF treatment centre reported full; Africa CDC repeatedly calling for increased CTE/CT capacity in North Kivu and for rapid transfer of suspected cases (`pharma_summary.json`, 1–2 Oct) |
| **A4** | **National ascertainment catch-up** — persistent | P = **0.07** per block, multiplier U(1.03, 1.15) | national matched samples 2,771 → 2,642 while the community post-mortem share of deaths rose 60.8% → 70.4%; WHO quoted as saying ~420,000 contacts should be expected but only ~30,000 are listed (Al Jazeera 25 Sep, via `other_findings_summary.json`) |

**Intervention effects within the forecast window — assessed and excluded from the central path.**
`data/pharma-summaries/pharma_summary.json` records that the only vaccine deployed is ERVEBO, used
for frontline and compassionate vaccination at very small scale: Bas-Uélé had reached **1,147 people
vaccinated, 8.7% of a provincial target of 13,202, on 2 October**; Ituri's frontline target "remains
to be redefined"; a temporary ERVEBO stock-out halted vaccination in Ituri on 30 September; and an
"Ervebo/Bundibugyo cross-immunity study" was still being *evaluated* with MSF support on 2 October.
Standing gaps reported alongside it are non-operational ultra-cold-chain units, no validated
micro-plan and no available vaccination funds in Bas-Uélé. **On that evidence there is no basis for
assuming any measurable vaccine effect on reported confirmed counts over the next 30 days**, and
none is applied. Non-pharmaceutical capacity is expanding (CTE construction at Buta, Bafwasende,
Kongakonga and Mangina; a free-care project under preparation in four Ituri health zones) but every
one of those is recorded as *under way* rather than operational, so they enter only through the
damping parameter φ, which lets the decline continue and decelerate, not through a step change.

---

## 6. The central path, with arithmetic

### 6.1 Structure

A **damped-rate sub-epidemic mixture** over five provincial components of *reported confirmed
cases*. Each component *p* carries a weekly notification rate λ_p and a weekly log growth rate r_p;
over a block of Δ weeks it contributes `λ_p·(e^{r_pΔ}−1)/r_p`, then `λ_p ← λ_p·e^{r_pΔ}` and
`r_p ← r_p·φ_p^Δ`, so each component's rate decays geometrically toward zero rather than being held
constant over a 30-day horizon.

Sub-epidemic decomposition follows Chowell, Tariq & Hyman (*BMC Medicine* 2019;17:164,
<https://doi.org/10.1186/s12916-019-1406-6>), which on 2018–19 DRC Ebola data beat single-curve
growth models on mean interval score and 95% PI coverage. The damped-rate rather than saturating
choice follows Roosa, Tariq, Yan, Hyman & Chowell (*J R Soc Interface* 2020;17(169):20200447,
<https://doi.org/10.1098/rsif.2020.0447>), whose weekly 1-to-4-week-ahead forecasts of the 2019 DRC
outbreak found logistic and Richards models at 0% 95%-PI coverage in the oscillating phase.
Monte-Carlo percentile intervals follow Worden, Wannier, Hoff et al. (*PLoS Negl Trop Dis*
2019;13(8):e0007512). **400,000 paths, seed 20261006.**

For context on independent published work: the CDC MMWR modelled scenario projections for this
outbreak (<https://www.cdc.gov/mmwr/volumes/75/wr/mm7522e1.htm>) are three-month scenarios run from
24 May 2026 data and are far too stale to inform a four-week-ahead count forecast; the Epiforecasts
real-time outbreak-size analysis (<https://epiforecasts.io/BVDOutbreakSize/v1/analysis>) was last
updated 9 September 2026 on data to 6 September and targets *true* outbreak size rather than
reported counts. Neither is used numerically here.

### 6.2 Level — the anchor level of each component

`TREND_WEIGHTS = (0.18, 0.22, 0.60)` over the last three **complete** provincial weekly blocks
(ends 2026-09-18, 2026-09-25, 2026-10-02 — earlier weeks are dropped because only 2/7 and 5/7 of
their SitRep days parse). Each older block is detrended forward to the anchor week at that
component's own central rate, then the weighted geometric mean is taken:

`L_p = exp( Σ_k w_k · [ ln(block_k) + r_p·(weeks from block k to the anchor) ] )`

The middle block is deliberately down-weighted relative to a plain 0.20/0.30/0.50 ramp: **the week
ending 2026-09-25 is the week in which the downward reporting artefact A1 demonstrably occurred** —
the Beni responder stoppage from 21 September over unpaid bonuses, the fatal clash at a Beni burial
on 24 September, and 19 of Ituri's 104 death alerts left unswabbed on 22 September at Fataki and
Mandima for want of inputs and teams. It would be inconsistent to carry A1 as a forecast risk while
treating the week it struck as a clean reading of the level.

| component | weekly blocks 09-18 / 09-25 / 10-02 | **L (EWMA level)** | central **r** /week |
|---|---|---|---|
| **Ituri** | 304 / 223 / **272** | **257.3** | **−0.055** |
| **North Kivu** | 156 / 118 / **151** | **143.0** | **−0.010** |
| **Haut-Uélé** | 26 / 26 / **24** | **24.1** | **−0.050** |
| **Tshopo** | 13 / 5 / **5** | **5.9** | **0.000** |
| **Other** (Bas-Uélé + Sud Ubangi) | 2 / 3 / **1** | **1.5** | **+0.020** |
| **total** | 501 / 375 / **453** | **431.8** | **−0.0388** |

Worked example, Ituri: ln 304 + 2(−0.055) = 5.60703; ln 223 + (−0.055) = 5.35217; ln 272 = 5.60580.
0.18(5.60703) + 0.22(5.35217) + 0.60(5.60580) = 1.00926 + 1.17748 + 3.36348 = **5.55022**;
exp = **257.3**.

The total level is **431.8 against an observed anchor week of 453, i.e. −4.68%** — almost exactly
the 8-block log-linear trend level of 428.8, which is an independent estimator. Case-share-weighted
mixture rate: (257.3(−0.055) + 143.0(−0.010) + 24.1(−0.050) + 5.9(0) + 1.5(0.020)) / 431.8 =
**−16.756 / 431.8 = −0.0388/week**.

**Half-week calibration.** An observed weekly *total* is the integral of the rate over the preceding
week, `λ_A·(1−e^{−r})/r`, not the rate at the week's end. `HALFWEEK_CALIBRATION = True` backs λ_A out
properly: Ituri 257.3 / 1.02800 = **250.3**; North Kivu 143.0 / 1.00502 = **142.3**.

### 6.3 Why each rate was chosen

- **Ituri −0.055/week.** Complete-week slopes: 2-week ln(272/304)/2 = **−0.0556**, 4-week
  ln(272/366)/4 = −0.0742, 5-week ln(272/339)/5 = −0.0441. The 2-week slope is taken as the estimate
  of the *current* rate (the damping already shrinks it further across the horizon), and the
  positivity rise of +3.60 pp on flat volume is why it is not set at the steeper 4-week value. WHO's
  own 21-day grid to 20 September had given Ituri −25.8%, i.e. −0.099/week (recorded in the in-repo
  prior `reasoning/2026-09-29_numbers-forecast-full.md` §5.2); the province has since rebounded
  +22.0%.
- **North Kivu −0.010/week.** Weekly counts 102 → 169 → 156 → 118 → **151**; 2-week slope
  ln(151/156)/2 = −0.0163, 4-week ln(151/169)/4 = −0.0282, 5-week ln(151/102)/5 = **+0.0784**. The
  slopes are mildly negative, the denominator test is strongly positive (+28.0% cases on −11.1%
  testing, Chiu +35.7%), the province has just overtaken Ituri in daily count and added a new health
  zone, and its acceptance signals are deteriorating (Beni burial clash, Butembo killing, "nurses
  kill people" rumour in Lubero). Shrunk hard toward zero and given a **wide rate sd of 0.195** with
  a truncation (−0.55, +0.50) that keeps both a repeat of the August surge and a collapse alive.
- **Haut-Uélé −0.050/week.** 2-week slope −0.0400, 4-week −0.1148, 5-week −0.1022, with positivity
  falling 3.34 pp on 7.3% more testing — a genuine decline. Shrunk toward zero from the raw slopes
  because a 24-a-week series mean-reverts and the province keeps acquiring new zones (Dungu).
- **Tshopo 0.000/week.** 4 → 3 → 13 → 5 → 5. INSP describes a lull on 1–2 October. Single digits;
  the sd (0.280) dominates the rate.
- **Other +0.020/week.** Bas-Uélé 3 of 11 zones affected with vaccination just started at Aketi and
  Viadana, Sud Ubangi seeded. Single digits; the sd (0.330) dominates.

Damping φ: 0.90 for Ituri / North Kivu / Haut-Uélé, 0.85 for Tshopo / Other, each with its own sd.

### 6.4 The resulting deterministic central mixture

Printed by `..._model.py`:

| block | Ituri | North Kivu | Haut-Uélé | Tshopo | other | **total** | weekly-equiv | ×prev week |
|---|---|---|---|---|---|---|---|---|
| anchor week (7 d) | 272 | 151 | 24 | 5 | 1 | **453** | 453 | 1.208 |
| **+1** 2026-10-11 (**9 d**) | 310.7 | 181.8 | 29.2 | 7.6 | 1.9 | **531.3** | **413.2** | 0.912 |
| **+2** 2026-10-18 (7 d) | 227.7 | 139.9 | 21.5 | 5.9 | 1.5 | **396.6** | 396.6 | 0.960 |
| **+3** 2026-10-25 (7 d) | 217.5 | 138.7 | 20.7 | 5.9 | 1.6 | **384.4** | 384.4 | 0.969 |
| **+4** 2026-11-01 (7 d) | 208.8 | 137.7 | 19.9 | 5.9 | 1.6 | **373.9** | 373.9 | 0.973 |

Worked example, Ituri at +1: λ_A = 257.3 / [(1−e^{0.055})/(−0.055)] = 257.3 / 1.02800 = **250.29**;
Δ = 9/7 = 1.285714 weeks; block = 250.29 × (e^{−0.055×1.285714} − 1)/(−0.055) = 250.29 × 1.241307 =
**310.7**. Then λ ← 250.29 × e^{−0.070714} = 233.2 and r ← −0.055 × 0.90^{1.285714} = **−0.04801**,
so the +2 block is 233.2 × (e^{−0.04801} − 1)/(−0.04801) = 233.2 × 0.97633 = **227.7**.

The path declines **−8.8%, −4.0%, −3.1%, −2.7%** per week (the first figure is against the
unusually high anchor week), ending at **0.825 ×** the anchor week — a shallow, decelerating decline
in which Ituri's share falls from 60.0% to 55.8% and North Kivu's rises from 33.3% to 36.8%.

**Median cumulative confirmed cases:** 8,442 → **8,973 → 9,377 → 9,768 → 10,147**.

### 6.5 Median re-centring — a named correction, not a free parameter

Summing five components whose rates vary **independently** makes the national total right-skewed,
so the raw simulated median of the sum sits *above* the sum evaluated at the central rates. This was
verified directly: with the component rate sds switched off and only a common national rate shock
left, the simulated median lands on the central path exactly (drift 1.000 at every horizon); with
the component rate sds on, the drift is 1.006 / 1.033 / 1.061 / 1.095. Left uncorrected it would
have dragged the median national path to *flat* after +1 — away from every empirical estimator in
§3. `RECENTRE_TO_CENTRAL_PATH = True` therefore rescales the case paths by a per-horizon factor
**[0.9874, 0.9489, 0.9083, 0.8641]** so the simulated median reproduces the documented central path;
only the *shape* of the distribution around it comes from the simulation. The additive backlog lump
A2 is held out of the rescaling, because a reporting lump's size does not scale with the level.

### 6.6 Deaths

New deaths in a block are `κ · Δ · (0.82·c_block + 0.18·c_previous_block)` in weekly-equivalent case
rates, derived from the **re-centred** case paths so cases and deaths stay coherent on every path.

**Why the lag is short.** **70.4% of the anchor week's confirmed deaths were community post-mortem
swabs** (126 of 179 over the 6 matched reporting days, up from 60.8% the week before). A community
death confirmed by post-mortem swab *is* one of that day's new confirmed cases — death and case are
reported on the same day and carry no lag at all. Only the intra-CTE stream lags the case
confirmation, and by days. Hence `LAG_W_CURRENT, LAG_W_PREV = 0.82, 0.18`, against 0.65/0.35 last
week. The clinical anchors behind that remain median onset-to-death **8 days (IQR 7–11)** in
laboratory-confirmed EVD (Bah EI et al., *NEJM* 2014) against a mean serial interval of
**15.3 ± 9.3 days** (WHO Ebola Response Team, *NEJM* 2014;371(16):1481–95,
<https://www.nejm.org/doi/full/10.1056/NEJMoa1411100>).

**κ level.** Three estimators, blended 0.40 / 0.35 / 0.25:

- lagged anchor: 228 / (0.82×453 + 0.18×375) = 228 / 438.96 = **0.5194**
- 28-day trailing: **0.4927**
- mean of the last five weekly blocks (0.4714, 0.5127, 0.4770, 0.4693, 0.5033): **0.4867**

κ_base = 0.40(0.5194) + 0.35(0.4927) + 0.25(0.4867) = 0.20776 + 0.17245 + 0.12168 = **0.5019** —
just above the anchor week's raw 0.5033 and inside the 0.47–0.51 band the series has held for ten
weeks. **No drift is imposed**: the last five blocks show no trend in κ.

**A provincial κ structure was tested and deliberately dropped.** The previous run weighted North
Kivu's κ at 1.367 × Ituri's, from a cumulative-CFR comparison. Parsing each province's own
cumulative series shows that ratio is now stale: North Kivu's *incident* weekly κ has fallen from
0.75–0.88 in early August to 0.448 / 0.435 / 0.446 / 0.545 / 0.488 / **0.517** across 27 Sep – 2
Oct, essentially equal to the national 0.49–0.50 and to Ituri's residual anchor-week 0.511
(= 228 − 78 North Kivu − 11 Haut-Uélé − 0 Tshopo, over 272 Ituri cases). North Kivu's *cumulative*
CFR of 59.1% reflects its earlier phase, not current ascertainment. **So the rising North Kivu case
share is not assumed to push deaths up**, and κ is modelled nationally. No clinical interpretation
is placed on κ: `flexible_summary.json` entry 38 (medRxiv,
<https://doi.org/10.64898/2026.07.28.26359162>) finds health-zone fatality ratios in this outbreak
"index surveillance heterogeneity, ascertainment and administrative reporting rather than
biological severity or care quality".

κ uncertainty: common log-sd 0.075 per path, a per-block random walk of log-sd 0.045 scaled by
√(days/7), truncated to [0.33, 0.68].

Worked example at +1: lagged measure = 0.82(413.2) + 0.18(453) = 338.8 + 81.5 = **420.4**
weekly-equivalent; deaths = 0.5019 × 420.4 × 1.285714 = **271.3**. At +2:
0.82(396.6) + 0.18(413.2) = 399.6; × 0.5019 = **200.5**.

**Median new confirmed deaths:** **272 (9 days), 202, 195, 190.**
**Median cumulative confirmed deaths:** 4,080 → **4,352 → 4,556 → 4,754 → 4,946**.

Path-consistent implied cumulative CFR at +4 (percentiles taken *within* each simulated path, not
across band corners): **48.74%** at the median against 48.33% at the anchor, with a 5th–95th range
of **47.50–50.01%**. The 95th percentile stays below the **53.8%** recorded in the 2012 Isiro BDBV
outbreak in DRC (Kratz T et al., *PLoS ONE* 2015;10(6):e0129333,
<https://doi.org/10.1371/journal.pone.0129333>) and the 5th stays above the **40%** of 2007 Uganda
(MacNeil A et al., *Emerg Infect Dis* 2010;16(12):1969–1972,
<https://doi.org/10.3201/eid1612.100627>).

---

## 7. Dependence across horizons, and how the bands widen

The four intervals come from **one joint predictive distribution** — 400,000 complete sample paths —
and the CSV reports its marginal quantiles. Dependence is deliberate and comes from five sources
that persist along a path:

1. a **persistent common national rate shock** ε ~ N(0, **0.095**) added to every component's rate,
   so the provinces stay positively coupled through national financing, workforce, security and
   reporting policy;
2. **component rate draws** (sd 0.105 Ituri, 0.195 North Kivu, 0.200 Haut-Uélé, 0.280 Tshopo, 0.330
   Other) and **damping draws** φ, both fixed for the whole path;
3. a **common level shock** (log-sd 0.070) plus component level shocks, fixed for the whole path;
4. **persistent artefacts A3 and A4**, which are level shifts that are never given back once drawn;
5. the **κ random walk**, which carries forward from block to block.

Only the per-block process noise (common log-sd 0.075 plus component, each scaled by √(days/7)) and
the transient artefacts A1 and A2 are independent across blocks. Because cumulative counts are
accumulated *on each path*, `cumulative = anchor + Σ new` holds path-by-path, and the cumulative
quantiles are automatically ≥ the anchor and non-decreasing. **Quantiles do not add**: only at +1
does each cumulative quantile equal anchor + the matching new quantile (8,442 + 531 = 8,973 at the
median, and likewise at every other level — enforced and checked). At +2 the cumulative median is
9,377, whereas naively adding the two new medians gives 8,442 + 531 + 397 = 9,370.

**How the width changes, and why:**

| horizon | cases 90% width / median | deaths 90% width / median | historically calibrated |
|---|---|---|---|
| +1 (9 days) | **0.74** | 0.65 | 0.86 |
| +2 | **1.16** | 1.09 | 1.21 |
| +3 | **1.55** | 1.51 | 1.61 |
| +4 | **1.99** | 1.94 | 2.07 |

The +1 band is the narrowest because only one block of process noise has accumulated — but it is
not as narrow as a 7-day block would be, because the bridging interval is **9 days**, and the
process noise is scaled by √(9/7) = 1.134 to reflect that. From +2 onward the bands widen roughly
in proportion to the accumulated rate uncertainty: a path's rate error compounds, so by +4 a
share-weighted rate spread of roughly ±0.17/week contributes on the order of ±0.6 in log before damping. The persistent artefacts A3 and A4
compound the same way, which is why the upper tail is fatter than the lower (at +4, hi90/median =
2.41 against lo90/median = 0.42).

The widths are set against the **realised** calibration of this repo's own past runs (§2): mean 90%
widths of 0.86 / 1.21 / 1.61 / 2.07 produced 90% coverage of 0.90 and 50% coverage of 0.53 across 60
scored points. This run sits 4–14% inside those (the widest gap is at +1), which is the one place the forecast is slightly
more confident than history warrants — justified by the level shrinkage of §6.2 removing one source
of past error (chasing the last week), and checked by the validator, which also confirms that the
**persistence, 14-day-pace and 21-day-pace naive benchmarks all fall inside the +1 90% band** for
both metrics.

---

## 8. The forecast

`forecasts/numbers/2026-10-06_full.csv` — anchor 2026-10-02, 8,442 cases / 4,080 deaths.

| metric | type | +1 (2026-10-11, 9 d) | +2 (2026-10-18) | +3 (2026-10-25) | +4 (2026-11-01) |
|---|---|---|---|---|---|
| cases | **new** median [50%] (90%) | **531** [460–615] (374–766) | **397** [317–499] (230–690) | **385** [286–519] (189–787) | **375** [261–538] (157–904) |
| cases | **cumulative** median [50%] (90%) | **8,973** [8,902–9,057] (8,816–9,208) | **9,377** [9,234–9,549] (9,069–9,848) | **9,768** [9,535–10,058] (9,275–10,600) | **10,147** [9,808–10,589] (9,447–11,478) |
| deaths | **new** median [50%] (90%) | **272** [239–310] (201–379) | **202** [163–250] (121–341) | **195** [147–260] (98–392) | **190** [134–270] (81–450) |
| deaths | **cumulative** median [50%] (90%) | **4,352** [4,319–4,390] (4,281–4,459) | **4,556** [4,488–4,638] (4,410–4,780) | **4,754** [4,642–4,894] (4,517–5,155) | **4,946** [4,781–5,161] (4,605–5,592) |

Placed against naive benchmarks (printed by `..._validate.py`): the +1 case median of 531 is
**0.91 ×** 9 days at the 7-day persistence pace, **1.00 ×** the 14-day pace and **0.93 ×** the
21-day pace. The +4 weekly case median of 375 is **0.828 ×** the anchor week, i.e. **−0.047/week**
averaged over four weeks — between the last-2-block mean (−0.050) and the last-8-block log-linear
slope (−0.056), and shallower than the 21-day comparison (−0.073).

---

## 9. Key assumptions, and where the data are too thin

1. **The anchor week is treated as a local high, not a new level.** The whole forecast turns on
   `TREND_WEIGHTS`. If the rebound is the start of a renewed rise rather than oscillation around a
   shallow decline, the medians are low — the realised path would track the upper half of the bands.
   This is the single largest judgment call, and it rests on the negative lag-1 autocorrelation of
   the weekly residuals (−0.17) plus the documented A1 suppression in the 2026-09-25 block.
2. **North Kivu's rate is the second largest.** It is set at −0.010/week — essentially flat — with
   the widest rate sd of the three substantial components. The province supplies a third of the
   anchor week and is rising on falling test volume. If it reverts to its August surge rate
   (+0.41/week, observed twice) the national total rises instead of falling; that path is inside the
   truncation and inside the bands.
3. **No vaccine or treatment effect is assumed** (§5). The evidence supports neither assuming one
   nor excluding one as impossible — it supports saying the deployment is too small and too recent
   to move reported counts within 30 days.
4. **κ is modelled nationally and held flat.** The provincial κ structure was dropped because North
   Kivu's incident κ has converged on the national value; if it diverges again, the deaths bands
   absorb it through the common κ shock and the random walk rather than through structure.
5. **Where the data are too thin for a defensible component forecast.** Tshopo (5 a week), Bas-Uélé
   (1) and Sud Ubangi (0–1) are modelled essentially as flat with very wide dispersion, and their
   rates carry no information. The same applies to the Ituri weekly κ, whose own cumulative series
   has a 19-day gap (8 Sep → 27 Sep), so the anchor-week Ituri κ of 0.511 is a residual rather than
   a direct measurement and is used only as a cross-check, not in the model. Provincial weekly case
   blocks before 2026-09-18 are discarded wherever fewer than 7 of the 7 SitRep days parse (the
   weeks ending 2026-08-14 at 2/7, 2026-08-21 at 6/7 and 2026-09-11 at 5/7), which is why the level uses three blocks
   and not more.
6. **Right-truncation is not a factor in this series.** The national cumulative figures are reported
   as a daily running total in the INSP SitReps and are not retrospectively back-filled by onset
   date, so a horizon-date value is what was reported on that date. The artefacts that do distort
   the curve — backlog lumps, suppression episodes, testing-volume swings — are carried explicitly
   as A1–A4.

---

## 10. Self-check

Run by `reasoning/code/2026-10-06_numbers-forecast-full_validate.py`, which re-derives the anchor,
the horizons and `days_from_anchor` from the raw `DRC_numerical_data_daily.csv` rather than from the
frame: **101 checks passed, 0 failed — VALIDATION PASS.**

- header matches the required schema exactly; **16 rows**; `country` = DRC on every row
- anchor re-derived as 2026-10-02 / 8,442 / 4,080; horizons 2026-10-11, -10-18, -10-25, -11-01 with
  `days_from_anchor` 9 / 16 / 23 / 30
- `new` covers the **9-day bridging interval** at +1 and **7 days** at +2…+4
- every value a non-negative integer, ascending `lo90 ≤ … ≤ median ≤ … ≤ hi90` on all 16 rows
- cumulative ≥ anchor and non-decreasing across horizons at every quantile level
- **+1 cumulative = anchor + +1 new at every one of the 19 quantile levels**, both metrics
- every current-outbreak figure traces to an in-repo file; every web input is cited with URL and date
