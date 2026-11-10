# Four-week-ahead reported-numbers forecast — 2026 Bundibugyo virus disease outbreak, DR Congo

**forecast_date** 2026-11-10 · **information cutoff** 2026-11-10T00:00Z · **country** DRC
**anchor** 2026-11-07 — **10,920** cumulative confirmed cases, **5,323** cumulative confirmed deaths
**output** `forecasts/numbers/2026-11-10_full.csv` (16 rows)

| horizon | date | weekday | days from anchor | block |
|---|---|---|---|---|
| +1 | 2026-11-15 | Sunday | 8 | **8 days**, Sun 8 Nov – Sun 15 Nov (bridging) |
| +2 | 2026-11-22 | Sunday | 15 | 7 days, Mon 16 Nov – Sun 22 Nov |
| +3 | 2026-11-29 | Sunday | 22 | 7 days, Mon 23 Nov – Sun 29 Nov |
| +4 | 2026-12-06 | Sunday | 29 | 7 days, Mon 30 Nov – Sun 6 Dec |

This forecast is about **reported confirmed counts only**. It is not a statement about true
incidence, about under-ascertainment, about spread to new provinces or countries, or about
whether the epidemic curve has turned.

---

## 0. Sources

### 0.1 In repository — the only source of current-outbreak counts

| file | what is taken from it |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | **every** case and death figure in this forecast: the anchor, the weekly blocks, the daily increments, the day-of-week factors, the suspected-in-isolation pool. |
| `data/processed/DRC_numerical_data_daily_metadata.json` | column definitions. |
| `data/spread-summaries/spread_summary.json` | the INSP national SitRep sentence for each reporting day, which carries the **provincial split** of that day's new confirmations and the **community-death / treatment-centre-death split**. Parsed day by day and validated against the CSV. |
| `data/context-summaries/context_summary.json` | the **national laboratory denominator** (samples analysed and positivity per day), bed occupancy, strike and supply reporting, security and surveillance-quality narrative. |
| `data/npi-summaries/npi_summary.json` | the **national contact-follow-up rate** and the number of contacts under follow-up per day; ring opening, decontamination, safe-and-dignified-burial coverage. |
| `data/pharma-summaries/pharma_summary.json` | the Ervebo vaccination narrative (who is being vaccinated, how many, with what coverage). |
| `data/web_research/*` | screened external material; nothing from it enters the model as a number. |
| `data/raw/bdbv2026_mobility_data/`, `data/processed/README_bdbv2026_mobility_data.md` | read; **not used** — see §12. |
| `reasoning/2026-11-03_numbers-forecast-full.md`, `forecasts/numbers/*_full*.csv` | the previous rounds, scored in §2. Treated as a prior, not copied. |

### 0.2 Web — cross-check and context only; no model input

* ECDC, *Ebola disease outbreak in the Democratic Republic of the Congo and Uganda*,
  <https://www.ecdc.europa.eu/en/ebola-outbreak-democratic-republic-congo-and-uganda>,
  page last updated 6 November 2026, 16:10 — **10,741 confirmed cases and 5,230 deaths in DRC
  as of data up to 4 November 2026**. This matches the in-repo CSV row for 2026-11-04 exactly
  (10,741 / 5,230). *Fetched 2026-11-10.*
* `pathogens.vm.cesnet.cz`, *Ebola Bundibugyo 2026* dashboard,
  <https://pathogens.vm.cesnet.cz/en/dashboards/ebola-bundibugyo-2026/>, checked 6 November 2026 —
  **10,668 confirmed cases and 5,198 confirmed deaths as of 3 November 2026 (INSP/COUSP SitRep 173)**,
  again identical to the in-repo CSV; daily reported cases 96, 81, 52, 78, 77, 63, 53 (25–31 Oct),
  65 (1 Nov), 62 (3 Nov), and **"no report for 2 November was found"**. Also: a preliminary,
  non-peer-reviewed phylodynamic update of 5 November reporting that the estimated viral effective
  population size **has stabilised, possibly reflecting declines in some health zones alongside
  growth in others**, with the explicit caveat that this is not evidence that the whole outbreak is
  declining; and a **CDC scenario assessment of 2 November** under which a large, sustained outbreak
  with high-intensity transmission is the most likely scenario through January 2027 (a preparedness
  scenario, not a forecast). *Fetched 2026-11-10.*

The external sources are used for three things only: (i) to confirm that the in-repo series is the
same series the world is seeing; (ii) to confirm that the 2 November hole is a real missing INSP
reporting day rather than an in-repo omission; (iii) as qualitative corroboration that a
*near-flat* central path, rather than either sustained growth or a confident turn, is where
independent observers sit. No external number enters the model.

*Methods* cited for the model family (methods only, no outbreak number taken from them):
Chowell, Tariq & Hyman, *BMC Medicine* 2019;17:164 (sub-epidemic wave framework);
Roosa et al., *J R Soc Interface* 2020;17:20200447 (damped growth rates for short-term DRC Ebola
forecasts); Worden et al., *PLoS NTD* 2019;13(8):e0007512 (Monte-Carlo percentile intervals).

### 0.3 Scripts (all under `reasoning/code/`, all run with `/usr/bin/python3 -I`)

| script | role | output |
|---|---|---|
| `2026-11-10_numbers-forecast-full_fit.py` | frame: anchor, horizons, weekly blocks, paces, log-linear fits, day-of-week factors, provincial daily/weekly splits, laboratory denominators, isolation pool, contact follow-up, and a score of every past round | `..._frame.json` |
| `2026-11-10_numbers-forecast-full_scoreprior.py` | re-scores every past round's +1 with a **day-of-week-aware** completion of partly observed blocks | `..._scoreprior.json` |
| `2026-11-10_numbers-forecast-full_kappacheck.py` | walk-forward backtest of ten estimators of κ (confirmed deaths per confirmed case per block); community-death share | `..._kappacheck.json` |
| `2026-11-10_numbers-forecast-full_model.py` | the forecast: central path, width calibration, 400,000-path simulation, **writes the CSV** | `forecasts/numbers/2026-11-10_full.csv`, `..._sim.json` |
| `2026-11-10_numbers-forecast-full_validate.py` | independent self-check of the published CSV against the raw series | `..._validate.json` |
| `2026-11-10_numbers-forecast-full_sensitivity.py` | how far the answer moves under each alternative judgement | `..._sensitivity.json` |

No forecast value is typed into any script. Every published number is produced by
`..._model.py` from named constants.

---

## 1. Anchor and horizons — verified, with the 2 November gap handled

`..._validate.py` re-derives the anchor from `DRC_numerical_data_daily.csv` without reference to the
runtime contract: the latest date on or before the cutoff reporting either cumulative confirmed
cases or cumulative confirmed deaths is **2026-11-07**, with **10,920 cases / 5,323 deaths**. This
agrees with the pipeline contract. All four horizon dates are Sundays (checked with `date -d` and
again in code), and `days_from_anchor` is 8 / 15 / 22 / 29.

Because the anchor is a **Saturday**, the +1 block spans **eight** days (Sun 8 Nov – Sun 15 Nov) and
carries **two Sundays**. Sunday is the heaviest reporting day in this series. Both facts are handled
explicitly (§7.1).

**The 2026-11-02 gap.** The series has no row at all for 2 November — the 3 November row
(10,668 / 5,198) absorbs both days, 136 cases and 72 deaths over two days. Two independent external
dashboards show the same hole ("no report for 2 November was found"), so this is a missing INSP
reporting day, not a missing in-repo row, and **the weekly totals are complete**: the week ending
7 November is 10,920 − 10,467 = 453 cases and 5,323 − 5,103 = 220 deaths regardless of how those
two days are split. Three downstream places do care, and each is handled:

1. **Day-of-week factors.** The factors are built only from single-day increments, so both 2 Nov
   (Monday) and 3 Nov (Tuesday) drop out. The estimation window is therefore widened from 28 days
   to **35** (`DOW_WINDOW_DAYS = 35`), which restores four or five observations for every weekday:
   Sun 1.184 (n=5), Mon 1.118 (4), Tue 0.914 (4), Wed 1.023 (4), Thu 0.954 (4), Fri 0.968 (4),
   Sat 0.839 (5).
2. **Provincial split of the anchor week.** The INSP national sentence exists for six of the seven
   days (1, 3, 4, 5, 6, 7 Nov), totalling 374 narrative cases against the CSV's 453.
   `MIN_PROV_DAYS = 6` admits the block and rescales the six parsed days by 453/374 = **1.2112**,
   which imputes the missing day at the same provincial mix as the rest of the week. That is the
   assumption; it is recorded in the frame as `days_parsed: 6`, `rescale: 1.2112`, and it is why
   `SIGMA_COMP_LEVEL` was widened for Ituri and Tshopo.
3. **Calendar slippage.** The gap is the direct evidence behind artefact A5 (§6).

Two further gaps exist earlier in the 10-week window (7 and 8 October, where recoveries were
reported but cases and deaths were not); they predate every block used.

One disagreement to note. For 7 November the INSP narrative records **41** new confirmed cases
nationally while the CSV increment is **42**; similar one- to three-case disagreements occur on
21 and 28 October and 6 November. **The CSV wins everywhere**: the provincial components are always
rescaled to the CSV weekly total, so the narrative is used only for the *shares*, never the levels.

---

## 2. Scoring the previous rounds, and what actually changed as a result

### 2.1 The two most recent rounds

`..._scoreprior.py` completes a partly observed block with **day-of-week weights** rather than
linearly, because the 2026-11-03 round's +1 block (1–8 Nov) is observed only to 7 November and the
missing day is a **Sunday**, the heaviest reporting day — a linear completion understates it.

| round | horizon | metric | published median | observed (dow-completed) | percentile |
|---|---|---|---|---|---|
| 2026-10-27 | +1 (1 Nov) | cases | 574 | **568** (exact) | 48 |
| 2026-10-27 | +1 (1 Nov) | deaths | 297 | **285** (exact) | 42 |
| 2026-11-03 | +1 (8 Nov) | cases | 580 | **529.6** (7 of 8 days) | 34 |
| 2026-11-03 | +1 (8 Nov) | deaths | 303 | **257.2** (7 of 8 days) | 20 |

The 10-27 round was close to perfect. The 11-03 round ran **hot**: cases −8.7 % (ln 0.913),
deaths −15.1 % (ln 0.849). The deaths miss decomposes cleanly:

* case miss: 529.6 / 580 = 0.913 → −8.7 %
* κ miss: its implied κ was 303/580 = **0.5224**; realised was 257.2/529.6 = **0.4857**;
  0.4857/0.5224 = 0.930 → **−7.0 %**
* 0.913 × 0.930 = 0.849 ✓ — the whole deaths miss is those two factors.

### 2.2 The whole record, by horizon

| horizon | n | cov 50 % | cov 90 % | mean log ratio | rms log ratio | mean percentile |
|---|---|---|---|---|---|---|
| +1 (all rounds) | 32 | 0.50 | 0.97 | +0.003 | **0.194** | 51.5 |
| +1 (last 8 rounds) | 18 | 0.44 | 1.00 | +0.020 | 0.172 | 53.9 |
| +2 (last 6 rounds) | 12 | 0.67 | 1.00 | **+0.132** | 0.198 | 64.9 |
| +3 (last 6 rounds) | 10 | 0.50 | 1.00 | **+0.244** | 0.297 | 70.6 |
| +4 (last 6 rounds) | 8 | 0.75 | 1.00 | **+0.303** | 0.366 | 70.9 |
| +2 / +3 / +4 (all rounds) | 30 / 28 / 26 | 0.57 / 0.54 / 0.69 | 0.90 / 1.00 / 0.92 | −0.020 / −0.016 / −0.055 | 0.279 / 0.294 / **0.348** | — |

Two findings, pointing in opposite directions, and both have to be respected:

* **+1 is well calibrated.** Mean percentile 51.5 over 32 scored forecasts, 50 % coverage exactly
  nominal. The +1 machinery is not what needs changing.
* **+2 to +4 of the last six rounds were biased LOW by 13 %, 24 % and 30 %**, and their 90 %
  intervals covered **100 %** of outcomes — too wide, not too narrow. Those were the rounds that
  projected a decline which did not arrive. The two most recent rounds already flattened their long
  horizons and are not yet scorable there.

### 2.3 What I changed, and — honestly — how little of the revision that explains

Five changes, each a named constant in `..._model.py`:

1. **`DETREND_WITH = "r_hat"`** (was, implicitly, the shrunk rate). When the EWMA detrends older
   blocks forward at the *shrunk* rate while the blocks were generated at something nearer the
   unshrunk rate, the level is pushed **above** the anchor block. Detrending with `r_hat` makes the
   EWMA of a clean log-linear run evaluate to the anchor block itself. Worth **−2.3 %**.
2. **κ estimator re-chosen by backtest** → `mean6` (§8). As both estimators stand *today* this is
   worth **+1.2 %** on new deaths (0.49773 against `published_hedge`'s 0.4917) — the switch is made
   because the backtest ranks `mean6` first, not because it moves the answer; what moved the answer
   was κ itself falling from 0.5209 to 0.4857 in the anchor week.
3. **`SHRINK["Ituri"]` 0.55 → 0.45**, **`SHRINK["Tshopo"]` 0.20 → 0.12**, `RATE_SD["North Kivu"]`
   widened, `PHI["North Kivu"]` relaxed 0.86 → 0.88 (§7.2).
4. **A new artefact A8** carrying the end-of-week collapse in contact tracing and ring opening as an
   *upper-tail* mechanism at +2…+4 (§6) — the explicit answer to the +2…+4 low bias in §2.2.
5. **An explicit width calibration** against the scored rms log error by horizon (§9). This is the
   substantive change: the previous rounds' +4 90 % interval implied a predictive log sd of about
   **0.49** when the record supports about **0.35**, and covered 100 % of outcomes.

The sensitivity run (`..._sensitivity.json`) settles how much of this round's downward revision is
"a better model" and how much is "different data". Re-running **all four** of the previous round's
conventions together on today's data gives a +4 cumulative of **12,732 cases / 6,217 deaths**
against this round's **12,718 / 6,222** — a difference of **0.1 %**. So:

> **Almost none of the revision is the model.** The revision is the data: the anchor week printed
> **453** cases where the previous round's path implied about 502 (its +1 median of 580 over eight
> days, un-scaled for the day-of-week term), and κ printed **0.4857** where
> the previous round carried 0.5224. The convention changes are worth one to two per cent. The one
> change that really matters for what is published is the **width** calibration, which narrows the
> long-horizon fan by about a quarter without moving the median.

---

## 3. What the series says

### 3.1 Saturday-ending weekly blocks (from the CSV alone)

| week ending | confirmed cases | confirmed deaths | κ = deaths/cases |
|---|---|---|---|
| 2026-08-29 | 527 | 269 | 0.5104 |
| 2026-09-05 | 563 | 264 | 0.4689 |
| 2026-09-12 | 596 | 300 | 0.5034 |
| 2026-09-19 | 472 | 224 | 0.4746 |
| 2026-09-26 | 395 | 202 | 0.5114 |
| 2026-10-03 | 477 | 213 | 0.4465 |
| 2026-10-10 | 434 | 222 | 0.5115 |
| 2026-10-17 | 477 | 225 | 0.4717 |
| 2026-10-24 | 509 | 280 | 0.5501 |
| 2026-10-31 | 503 | 262 | 0.5209 |
| **2026-11-07 (anchor)** | **453** | **220** | **0.4857** |

This is a **noisy plateau with a shallow downward tilt**, not a decline. Fitting a log-linear trend
to the last eight blocks gives a slope of **+0.0144/week** with a residual sd of **0.0808**
(computed in `..._validate.py`); the series has already done 596 → 395 (−34 % in two weeks) and then
395 → 509 (+29 % in four) inside this same plateau.

### 3.2 Everything the CSV says about the level, and everything it says about the direction

| estimator | level at the anchor (cases/week) | slope (log/week) |
|---|---|---|
| anchor week itself | 453.0 | — |
| 14-day pace (956 vs 986) | 478.0 | −0.0154 |
| 21-day pace (1,465 vs 1,388) | 488.3 | +0.0180 |
| 28-day pace (1,942 vs 1,778) | 485.5 | +0.0221 |
| 3-block log-linear | 460.1 | −0.0583 |
| 4-block log-linear | 473.0 | −0.0167 |
| 6-block log-linear | 483.3 | +0.0071 |
| 8-block log-linear | 487.6 | +0.0144 |
| 10-block log-linear | 455.3 | −0.0139 |

The **level** estimators are tight: sd of logs 0.028, full range ln(488.3/453.0) = 0.075. The
**slope** estimators are not: they run from −0.058 to +0.022 depending only on how many blocks you
use. Any forecast that asserts a direction with confidence here is asserting more than the national
series contains. That is the single most important fact about this round, and it is why the central
rate ends up at **−2.1 %/week** — a tilt, not a turn.

### 3.3 The provincial decomposition (INSP narrative, rescaled to the CSV)

| week ending | Ituri | North Kivu | Haut-Uélé | Tshopo | Other | CSV total | days parsed |
|---|---|---|---|---|---|---|---|
| 2026-10-17 | 279.4 | 152.7 | 28.9 | 14.0 | 2.0 | 477 | 7 |
| 2026-10-24 | 256.0 | 220.7 | 27.5 | 3.9 | 1.0 | 509 | 7 |
| 2026-10-31 | 234.4 | 229.4 | 24.1 | 15.1 | 0.0 | 503 | 7 |
| **2026-11-07** | **207.1** | **216.8** | **26.6** | **2.4** | **0.0** | **453** | **6** (×1.2112) |

* **Ituri** has now printed **three consecutive weekly declines**, −26 % over three weeks, and all
  three rate estimators agree (2-block −0.106, 4-block OLS −0.099, alignment-free −0.111).
* **North Kivu** has overtaken Ituri in share (47.8 % of the anchor week) and has **no direction**:
  the three estimators are −0.009, +0.109 and −0.080.
* **Haut-Uélé** is flat at ~25–29 a week. **Tshopo** is pure noise on a laboratory-capped base.
  **Other** is at or below one a week.

---

## 4. Is the fall real, or is it detection? — the test, province by province

The anchor week is 10 % below the week before it. Three in-repo denominators decide how much of
that to believe.

**(a) National laboratory throughput and positivity** (parsed from the INSP narrative in
`context_summary.json`; note that INSP changed the wording on 3 November, which is why the frame
script carries two extra regular expressions — without them the anchor week would have had a single
parsed day instead of four):

| week ending | days parsed | samples analysed / day | positivity | confirmed / day |
|---|---|---|---|---|
| 2026-10-17 | 5 | 445.6 | 0.1387 | 68.1 |
| 2026-10-24 | 4 | 494.0 | 0.1670 | 72.7 |
| 2026-10-31 | 6 | 448.8 | 0.1660 | 71.9 |
| **2026-11-07** | **4** | **453.8** | **0.1460** | **64.7** |

Testing effort is **flat** (448.8 → 453.8 samples a day) and positivity **fell 12 %**. The same
number of swabs finding a smaller positive fraction is the signature of **less disease**, not of
less looking. This is the strongest single argument that the 453 is at least partly real, and it is
why the central path tilts down rather than staying flat.

**(b) The suspected-cases-in-isolation pool**, the leading indicator (CSV column
`national_suspected_cases_in_isolation`), weekly means: 911.1 → 1036.3 → 1011.7 → **1014.8**. Flat
for three weeks. The pipeline into confirmation is not emptying — which argues **against** a steep
decline continuing.

**(c) Contact follow-up** (parsed from `npi_summary.json`), weekly means: 0.8735 (4 days) → 0.8509
(7 days) → **0.8172** (5 days), with the number of contacts under follow-up averaging 33,893 →
34,426 → **36,853**. The *pool* grew; the *proportion seen* fell, and fell hard on the last day:
**75.4 % on 6 November, down 7.2 points in a day**, with contacts under follow-up dropping from
38,054 to 33,053.

**The verdict.** (a) says part of the fall is real. (b) says it is not a collapse. (c) says the
machinery that converts transmission into reported confirmations degraded sharply at the very end
of the anchor week — which pushes reported counts down now and true counts up later. All three are
carried: (a) into the central rate, (b) into the damping, (c) into artefacts A6/A7 (down, near term)
and A8 (up, later horizons).

A caution against over-reading (c): Ituri reported 8,956 of ~11,1xx contacts seen on 6 November
against 13,378 of 15,229 on 4 November, and Bafwasende's contact-follow-up data were simply
unavailable. A good part of the one-day fall is a province failing to **transmit**, not 5,000
contacts being lost. That is why A8 is sized to move the median by only a few per cent (§6).

---

## 5. Intervention effects inside the window — assessed, and excluded from the central path

**Pharmaceutical.** The in-repo `pharma_summary.json` is unambiguous about what the Ervebo campaign
*is*: vaccination of **frontline providers (PPL)**, not population or contact ring vaccination at
scale. At 1 November: North Kivu 1,191 of 7,105 targeted in Beni (16.8 %), rising to 1,617 (22.8 %)
by 3 November; Ituri a cumulative 2,699 persons; Bas-Uélé 1,972 of 13,202 (14.9 %). WHO noted on
1 November that implementation "remained affected by **intermittent vaccine availability**". Several
trials (TUMAINI, Partners, EBO-PEP, Oracle) are running, and the vaccine's effectiveness against
*Bundibugyo* virus is itself under study. A health-worker campaign at 15–23 % coverage in three
provinces cannot bend a national reported-case curve inside four weeks. **No pharmaceutical effect
is put in the central path.**

**Non-pharmaceutical.** The response is not strengthening in the window; it is weakening. Ring
opening in the Ituri epicentre went 22/22 (100 %) on 4 November to **15/29 (51.7 %)** on 5 November;
North Kivu opened 18/27 (66.7 %) on 4 Nov, 9/16 (56.3 %) on 5 Nov and 17/20 on 6 Nov with "a
significant gap in the Beni health zone" and 8 of 26 households decontaminated. Safe-and-dignified
burial coverage in Ituri ran 53 of 90 alerts (58.9 %) on 4 Nov and 69 of 102 (67.6 %) on 5 Nov.
**No NPI improvement is put in the central path either.** The deterioration is carried as A8.

---

## 6. Named reporting artefacts

None of A1–A7 moves the central path; they shape the distribution around it. A8 is an upper-tail
mechanism sized so that it moves the published median by at most ~2 %.

| | artefact | probability | effect | in-repo basis |
|---|---|---|---|---|
| **A1** | transient reporting suppression, not given back | 0.30 per block | ×U(0.82, 0.97) on the national block | four provinces carrying industrial action at the anchor |
| **A2** | additive backlog / harmonisation lump | 0.05 per block | +U(60, 320) cases, and ×(236/369) of that in deaths | the one unambiguous lump in the series, 22 Jul 2026 (ΔC = 369, ΔD = 236) |
| **A3** | persistent **detection** catch-up | 0.07 per block | ×U(1.03, 1.15), persists | **cut** from 0.09: samples/day flat 448.8 → 453.8 while positivity fell 0.166 → 0.146 |
| **A4** | persistent **ascertainment** catch-up | 0.05 per block | ×U(1.03, 1.15), persists | isolation pool flat at 1,011.7 → 1,014.8 |
| **A5** | reporting-calendar slippage | 0.12 per boundary | moves one reporting day's counts into the next block; applied **into** +1 out of the anchor week and **out of** +4 past the window | **no row at all for 2026-11-02**; 7 Nov printed the week's lowest count (42), which INSP itself called "a 42.3 % decrease on the previous day" |
| **A6** | **Ituri responder-pay strike** | 0.62, continuing at 0.55 into +2 and 0.30 into +3 | ×U(0.86, 1.00) on Ituri, decaying | Kasenyi treatment centre transmitted no case-management data on 30, 31 Oct **and again 5 Nov**; on 5 Nov the three Nia-Nia points of control did not function at all over **two months of unpaid wages**; IPC disrupted at Mangala |
| **A7** | **Kisangani laboratory constraint** | 0.45, continuing at 0.45 into +2 | ×U(0.70, 1.00) on Tshopo | 5 Nov: stock-out of Ebola buffer reagent, two Radione platform modules out of order, close to running out of diesel. Last round's North Kivu leg is **dropped** — Beni and Butembo analysed 232 then 298 samples on 5–6 Nov, normal throughput |
| **A8** | **control degradation (upward, +2…+4 only)** | 0.25 | ×U(1.03, 1.20) at +2, compounding to the powers 1.5 and 1.9 at +3 and +4; one draw per path | contact follow-up 86.6 % → 75.4 %; contacts under follow-up 38,054 → 33,053 in a day; Ituri rings 100 % → 51.7 %; NK rings 56–67 % with a Beni gap; **ADF attack on the night of 5–6 November caused the flight of patients, among them high-risk Ebola contacts, from an observation centre in Baswagha-Madiwe (Beni territory)**; Bafwasende (Tshopo) response suspended for insecurity since 5 Nov; dry strike paralysing care across Bas-Uélé; Tshopo public-establishment agents on strike with the country's lowest contact follow-up, 46.1 % |

A8 is the mechanism by which this forecast answers the +2…+4 low bias of §2.2 **without** asserting
a rebound in the median: transmission missed now surfaces about one to two generations later, so it
belongs at +2 and beyond, and at a 25 % path probability it lives almost entirely in the upper half
of the fan.

---

## 7. The central path, with arithmetic

### 7.1 Structure

Each province *p* carries an instantaneous weekly rate λ_p and a log growth rate r_p that damps
geometrically, r_p ← r_p · φ_p per week. A block of length *d* days contributes

&nbsp;&nbsp;&nbsp;&nbsp;`block_p = λ_p · (exp(r_p · d/7) − 1) / r_p · DOW(d)`

and the national block is the sum over the five components. `HALFWEEK_CALIBRATION` converts an
observed weekly **total** L into the instantaneous rate at the end of that week,
λ = L / ((1 − e^(−r))/r), so that integrating the rate back over the week reproduces L.

**Day-of-week term.** Factors renormalised to mean exactly 1 over the seven weekdays, then shrunk
halfway to 1 because each rests on only 4–5 observations. A full-week block therefore gets exactly
1.000. The 8-day +1 block (Sun … Sun, two Sundays) gets
mean(1.184, 1.118, 0.914, 1.023, 0.954, 0.968, 0.839, 1.184) = 1.0230, shrunk to
**1 + 0.5 × 0.0230 = 1.0115**.

### 7.2 Component rates, and why each shrinkage was chosen

| province | 2-block | 4-block OLS | alignment-free | r̂ (mean) | shrink | **r** |
|---|---|---|---|---|---|---|
| Ituri | −0.1059 | −0.0986 | −0.1105 | −0.1050 | 0.45 | **−0.0473** |
| North Kivu | −0.0088 | +0.1091 | −0.0803 | +0.0067 | 0.45 | **+0.0030** |
| Haut-Uélé | −0.0150 | −0.0376 | +0.0360 | −0.0055 | 0.45 | **−0.0025** |
| Tshopo | −0.2410 | −0.3909 | −0.7754 | −0.4691 | 0.12 | **−0.0563** |
| Other | −0.3368 | −0.4826 | −0.1488 | −0.3227 | 0.00 → floor | **+0.0200** |

* **Ituri 0.45** (down from 0.55). The decline is unanimous across three estimators, which argues
  for believing it. Against that: Ituri's **own** laboratory positivity *rose* across the same week
  — 11.3 % (1 Nov), 11.4 % (3 Nov), 15.1 % (5 Nov), 14.3 % (6 Nov) — while its notification
  environment deteriorated (A6, and rings 100 % → 51.7 %). *Falling counts with rising positivity
  is the signature of less testing, not less disease.* Just under half the measured fall is carried.
* **North Kivu 0.45.** The three estimators disagree in sign and net to about zero, so the shrink
  barely matters; it is set equal to Ituri's for want of a reason to differ. NK's direction is the
  largest single unknown in this forecast and the uncertainty is carried in `RATE_SD` (widened
  0.176 → 0.185), not in the central rate. On one side: positivity collapsed to 4.7 % (14 of 298)
  on 6 November, and the province notified only 12 confirmations on 7 November. On the other: beds
  at **90.8 % of 434** on 5 November with 184 of 578 patients cared for outside the centres, ring
  opening at 56–67 % with a Beni gap, and the ADF attack of 5–6 November.
* **Haut-Uélé 0.45** — no direction to shrink; a flat ~25–29/week series.
* **Tshopo 0.12** — 14.0 → 3.9 → 15.1 → 2.4 is noise; what the low anchor week really rests on is a
  hard laboratory limit, which is carried as A7 rather than as a rate. `TSHOPO_RATE_FLOOR = −0.20`
  stops the component running to zero: two confirmed cases who absconded from Bafwasende were still
  to be found on 4 Nov, the 84th confirmed case had refused hospitalisation for eight days, and
  response activities there have been suspended since 5 Nov.
* **Other 0.00 with a +0.020 floor** — the geographic frontier has not closed; Nord-Ubangi and
  Sud-Ubangi were still transmitting no alert data at all in the anchor week.

Damping φ: Ituri 0.90, North Kivu 0.88 (relaxed from 0.86 — with r_NK ≈ 0 there is nothing to damp,
and harder damping would pretend to knowledge of a turning point), Haut-Uélé / Tshopo / Other 0.85.

### 7.3 Levels — the EWMA, detrended with r̂

Weights (0.08, 0.15, 0.27, 0.50) oldest → anchor week, on `ln(block) + r̂ · k` with k = 3, 2, 1, 0.
Worked through for Ituri (r̂ = −0.1050):

```
0.08 × (ln 279.4 − 0.3151) + 0.15 × (ln 256.0 − 0.2101)
  + 0.27 × (ln 234.4 − 0.1050) + 0.50 × ln 207.1
= 0.08 × 5.3176 + 0.15 × 5.3351 + 0.27 × 5.3521 + 0.50 × 5.3332
= 5.3374                        →  exp = 207.96
```

| province | level L_p | r_p |
|---|---|---|
| Ituri | 207.96 | −0.0473 |
| North Kivu | 215.77 | +0.0030 |
| Haut-Uélé | 26.12 | −0.0025 |
| Tshopo | 3.36 | −0.0563 |
| Other | 0.48 | +0.0200 |
| **total** | **453.69** | **mixture rate −0.02077/week** |

L_total is **100.15 %** of the anchor week's 453 — the level sits essentially *on* the anchor week,
which is the whole point of detrending with r̂, and it sits inside the tight cluster of national
level estimators in §3.2 (455–488). The mixture rate, −2.08 %/week, is a weighted average of the
component rates; it is the only place a direction is asserted, and it is milder than Ituri's fall
and gentler than the 3-block national slope of −5.8 %.

### 7.4 The resulting deterministic central path

λ at the anchor = 453.69 / ((1 − e^0.02077)/0.02077) = 453.69 / 1.01046 = 449.0/week.

| block | days | arithmetic | **central new cases** | weekly-equivalent |
|---|---|---|---|---|
| +1 | 8 | 449.0 × (e^(−0.02077×8/7) − 1)/(−0.02077) × 1.0115 | **513.1** | 449.0 |
| +2 | 7 | λ and r advanced one block, then integrated over 7 days | **435.0** | 435.0 |
| +3 | 7 | ″ | **428.0** | 428.0 |
| +4 | 7 | ″ | **422.0** | 422.0 |

Against the anchor week's 453, the central path is: **flat for the bridging week, then −2.7 %,
−1.4 %, −1.1 %** as the damping bites. Cumulative at +4: 10,920 + 1,798.1 = **12,718**.

### 7.5 Why the published median is 1–3 % above the central path

The published medians (518, 441, 435, 430) sit 1.0 %, 1.4 %, 1.6 %, 1.9 % above the central path.
This gap is **entirely A5 and A2**, both of which are applied after the median is re-centred: A5
adds one reporting day of the anchor week into +1 on 12 % of paths and shuffles a day across each
later boundary, and A2 adds an occasional lump. Nothing else moves the median
(`published_median_over_central_path` in `..._validate.json` records the ratios).

A note on the re-centring convention itself. `RECENTRE_TO_CENTRAL_PATH = True` forces the simulated
median onto the deterministic path. This is not neutral: the raw simulated median at +4 is about
**8.9 %** higher (`recentring_factors` = 1.045, 0.985, 0.949, 0.919), mostly because the median of a
*sum* of five components with uncertain rates drifts above the sum of their point projections, and
partly because of A8. I keep the convention because it is the one under which the +1 record of §2.2
is calibrated, and because the alternative — publishing a median that rises from 441 at +2 to 460 at
+4 — would assert a re-acceleration the data do not support. The premium is not discarded: it
reappears as a fatter right tail.

---

## 8. Deaths

### 8.1 κ, decided by backtest

κ is confirmed deaths per confirmed case in the **same** Saturday-ending block. Ten estimators were
run through a walk-forward, one-block-ahead backtest over 15 scorable blocks
(`..._kappacheck.py`):

| estimator | rms log error | mean abs log error | bias | value now |
|---|---|---|---|---|
| **mean6** | **0.0757** | **0.0649** | −0.0071 | **0.49773** |
| pooled6 | 0.0780 | 0.0678 | −0.0142 | 0.4984 |
| ewma(0.35) | 0.0800 | 0.0710 | −0.0045 | 0.5030 |
| all | 0.0812 | 0.0670 | +0.0218 | 0.4979 |
| mean4 | 0.0817 | 0.0717 | −0.0136 | 0.5071 |
| published_hedge *(last round's choice)* | 0.0860 | 0.0731 | −0.0086 | 0.4917 |
| mean2 | 0.0877 | 0.0731 | −0.0118 | 0.5033 |
| mean3 | 0.0887 | 0.0765 | −0.0121 | 0.5189 |
| mean8 | 0.0919 | 0.0771 | −0.0008 | 0.4965 |
| last | 0.1079 | 0.0933 | −0.0089 | 0.4857 |

`mean6` wins on both criteria, so **κ = 0.49773**. Note what this is *not*: it is not a reaction to
last round's miss. Last round's estimator now reads 0.4917, only 1.2 % below `mean6`; had I simply
kept it, deaths would move by about one per cent. κ was high in the two weeks before the anchor
(0.5501, 0.5209) and has reverted (0.4857); `mean6` is the estimator that handles that reversion
best, on the record.

### 8.2 The lag

64.0 % of the anchor week's parsed confirmed deaths were **community deaths confirmed by post-mortem
swab** (64 of 100 over the four days the INSP national sentence covers), against 67.9 % the week
before (148 of 218 over seven days) and 75.6 % the week before that. Such a death is notified as a
case and as a death on the *same* day; only treatment-centre deaths lag. The weights follow that
split, with a small allowance for centre deaths of cases confirmed inside the same block:
**`LAG_W_CURRENT = 0.78`, `LAG_W_PREV = 0.22`** (0.80/0.20 last round — the community share fell).

### 8.3 The central death path

`deaths_h = κ · (0.78 · weekly_h + 0.22 · weekly_{h−1}) · days_h/7`, with weekly_{−1} = 453
(the anchor week).

| block | arithmetic | **central new deaths** |
|---|---|---|
| +1 | 0.49773 × (0.78 × 449.0 + 0.22 × 453) × 8/7 = 0.49773 × 449.9 × 1.1429 | **255.9** |
| +2 | 0.49773 × (0.78 × 435.0 + 0.22 × 449.0) × 1 | **218.1** |
| +3 | 0.49773 × (0.78 × 428.0 + 0.22 × 435.0) × 1 | **213.8** |
| +4 | 0.49773 × (0.78 × 422.0 + 0.22 × 428.0) × 1 | **210.7** |

Cumulative at +4: 5,323 + 898.5 = **6,222**. The published medians (259, 223, 220, 217) are 1.2–3.0 %
above these for the A5/A2 reason of §7.5 plus the small convexity of the κ random walk. Implied
cumulative CFR moves from 0.4875 at the anchor to 0.4908 at +4 — a drift of a third of a percentage
point, consistent with κ (0.498) sitting a little above the cumulative ratio.

**Assessed and not carried:** a provincial case-mix term. North Kivu's cumulative case fatality
exceeds Ituri's, so a rising NK share would mechanically lift national κ. But the mix argument has
to survive the weekly data, and κ *fell* to 0.4857 in exactly the week NK's share rose to 47.8 %.
No mix term is added.

---

## 9. Dependence across horizons, and how the bands widen

All sixteen rows come from **one** simulation of 400,000 joint paths (seed 20261110). On every path
`cumulative_h = 10,920 (or 5,323) + Σ_{j≤h} new_j`; the CSV reports the marginal quantiles of that
single joint distribution. Quantiles do not add, which is why only at +1 does
`cumulative = anchor + new` quantile by quantile — and the code enforces that identity exactly.

**What is shared across horizons** (and so makes the cumulative fan narrower than four independent
blocks would): the national rate shock `eps_common`, the national level shock `lev_common`, each
component's own rate and damping draw, the persistent catch-ups A3/A4, the κ level and its random
walk, the A6/A7 strike-and-laboratory states, and A8's single per-path draw.
**What is independent across horizons:** the per-block process noise and the per-block A1/A2/A5
draws.

**Width calibration.** The marginal log-variance of new cases is, to a good approximation, additive
in its sources, so three probe runs — (0,0), (1,0), (0,1) in (rate dispersion, block noise) — pin
down the whole surface, and the two scalars are the non-negative least-squares fit to a target
vector. The target is the **scored rms log error of the published median by horizon** (§2.2):

&nbsp;&nbsp;&nbsp;&nbsp;`WIDTH_TARGET_LOGSD = (0.190, 0.265, 0.315, 0.365)`

— the record's 0.194 / 0.279 / 0.294 / 0.348, rounded up at +3 and +4 because the record there is
thin (n = 28, 26) and the control situation at the anchor is deteriorating rather than stable. The
solution is **rate_scale 0.6415, noise_scale 1.0123**: the prior rate dispersions were far too
generous (uncalibrated they give a +4 log sd of 0.52, matching previous rounds and their 100 %
coverage), the block noise was about right. Achieved:

| horizon | target | achieved, cases | achieved, deaths |
|---|---|---|---|
| +1 | 0.190 | 0.199 | 0.213 |
| +2 | 0.265 | 0.256 | 0.276 |
| +3 | 0.315 | 0.314 | 0.332 |
| +4 | 0.365 | 0.370 | 0.386 |

Deaths are uniformly a little wider than cases, which is correct: they inherit the whole case
distribution and add κ's level and random-walk uncertainty on top.

**So the bands widen because** (i) the rate shock integrates over more weeks the further out you go,
(ii) independent block noise accumulates, (iii) A8 adds a compounding right tail at +2…+4, and
(iv) κ's random walk adds to deaths. They widen **less than previous rounds'** because the scored
record says previous rounds' long-horizon intervals covered 100 % of outcomes against a nominal
90 %. The +1 band is the widest it is relative to its horizon because that block is **eight days,
not seven**, and because it sits inside an active strike (A6) and a laboratory stock-out (A7) whose
size is genuinely unknown.

---

## 10. The forecast

**New confirmed cases** (+1 covers 8 days, +2…+4 cover 7)

| h | date | lo90 | lo70 | lo50 | lo30 | **median** | hi30 | hi50 | hi70 | hi90 |
|---|---|---|---|---|---|---|---|---|---|---|
| +1 | 2026-11-15 | 376 | 424 | 455 | 481 | **518** | 559 | 592 | 637 | 725 |
| +2 | 2026-11-22 | 293 | 340 | 373 | 401 | **441** | 487 | 525 | 578 | 681 |
| +3 | 2026-11-29 | 263 | 316 | 353 | 386 | **435** | 491 | 539 | 606 | 737 |
| +4 | 2026-12-06 | 238 | 295 | 336 | 373 | **430** | 497 | 554 | 635 | 800 |

**Cumulative confirmed cases** (anchor 10,920)

| h | date | lo90 | lo50 | **median** | hi50 | hi90 |
|---|---|---|---|---|---|---|
| +1 | 2026-11-15 | 11,296 | 11,375 | **11,438** | 11,512 | 11,645 |
| +2 | 2026-11-22 | 11,636 | 11,774 | **11,889** | 12,021 | 12,248 |
| +3 | 2026-11-29 | 11,935 | 12,151 | **12,333** | 12,545 | 12,917 |
| +4 | 2026-12-06 | 12,202 | 12,508 | **12,770** | 13,085 | 13,663 |

**New confirmed deaths**

| h | date | lo90 | lo70 | lo50 | lo30 | **median** | hi30 | hi50 | hi70 | hi90 |
|---|---|---|---|---|---|---|---|---|---|---|
| +1 | 2026-11-15 | 193 | 215 | 229 | 241 | **259** | 278 | 294 | 318 | 378 |
| +2 | 2026-11-22 | 149 | 173 | 189 | 203 | **223** | 246 | 266 | 295 | 368 |
| +3 | 2026-11-29 | 133 | 159 | 178 | 195 | **220** | 249 | 274 | 312 | 399 |
| +4 | 2026-12-06 | 120 | 149 | 169 | 188 | **217** | 252 | 283 | 329 | 430 |

**Cumulative confirmed deaths** (anchor 5,323)

| h | date | lo90 | lo50 | **median** | hi50 | hi90 |
|---|---|---|---|---|---|---|
| +1 | 2026-11-15 | 5,516 | 5,552 | **5,582** | 5,617 | 5,701 |
| +2 | 2026-11-22 | 5,680 | 5,750 | **5,810** | 5,884 | 6,045 |
| +3 | 2026-11-29 | 5,828 | 5,941 | **6,039** | 6,161 | 6,385 |
| +4 | 2026-12-06 | 5,963 | 6,124 | **6,267** | 6,442 | 6,760 |

The full ladder (10 %…90 % central intervals) is in the CSV.

**In words.** The median says the outbreak keeps reporting a little over 430 confirmed cases and a
little over 215 confirmed deaths a week through early December — about 5 % below the anchor week's
453 and about a quarter below the September peak weeks (596 in the week ending 12 September), with
no turning point asserted. The 90 % interval for the week ending 6 December runs from **238** cases
(47 % below the anchor week — a decline this series has never sustained for four consecutive weeks)
to **800** (77 % above it: the A8 world, in which the ADF attack, the widening strikes and the
collapse in ring opening convert into reported cases).

---

## 11. Sensitivity — how far the answer moves under each alternative judgement

From `..._sensitivity.json`. Cumulative at +4 under the published settings: **12,718 cases /
6,222 deaths**.

| alternative judgement | +4 cum cases | +4 cum deaths |
|---|---|---|
| **published** | **12,718** | **6,222** |
| `DETREND_WITH = "r"` (the previous rounds' convention) | 12,758 (+0.3 %) | 6,240 |
| `SHRINK[Ituri] = 0.55` (last round's value) | 12,699 | 6,213 |
| `SHRINK[Ituri] = 0.30` (believe Ituri's fall less) | 12,747 | 6,235 |
| `SHRINK[Ituri] = 0.75` (take it nearly at face value) | 12,663 (−0.4 %) | 6,196 |
| `SHRINK[North Kivu] = 0.80` | 12,723 | 6,224 |
| `TREND_WEIGHTS = (0,0,0,1)` — anchor block only | 12,718 | 6,222 |
| `TREND_WEIGHTS` flatter (0.15, 0.20, 0.27, 0.38) | 12,699 | 6,212 |
| `PHI = 1.00` everywhere (no damping) | 12,712 | 6,219 |
| `PHI = 0.75` everywhere (hard damping) | 12,726 | 6,225 |
| no day-of-week term | 12,712 | 6,219 |
| raw (unshrunk) day-of-week factors | 12,724 | 6,224 |
| `HALFWEEK_CALIBRATION = False` | 12,736 | 6,230 |
| κ = `last` (0.4857) | 12,718 | 6,200 (−0.4 %) |
| κ = `mean3` (0.5189) | 12,718 | **6,260 (+0.6 %)** |
| κ = `published_hedge` (0.4917) | 12,718 | 6,210 |
| lag 1.00/0.00 — no case→death lag | 12,718 | 6,218 |
| lag 0.60/0.40 — a longer lag | 12,718 | 6,224 |
| **all four of the 2026-11-03 round's conventions together** | **12,732 (+0.1 %)** | **6,217 (−0.1 %)** |

The central path is extraordinarily insensitive: the full span across every alternative is
**12,663–12,758 cases (±0.4 %)** and **6,196–6,260 deaths (±0.5 %)**. That is reassuring about the
level and a warning about the slope — the level is pinned by the data, and none of these knobs is
where the real uncertainty lives. The real uncertainty is in the **spread**, where the choices do
bite:

| spread scenario | +1 lo90–med–hi90 | +4 lo90–med–hi90 |
|---|---|---|
| **published** (rate_scale 0.642, noise_scale 1.012) | 375–518–725 | 237–429–802 |
| A8 off | 375–518–725 | 241–429–781 |
| A8 doubled (`A8_P = 0.50`) | 375–518–725 | 234–429–807 |
| A6 off (no Ituri strike suppression) | 377–518–723 | 237–429–802 |
| **uncalibrated** (both scales = 1) | 361–519–755 | **188–431–1031** |
| widths 20 % wider than the record supports | 361–519–752 | 216–430–883 |

Dropping the calibration would widen the +4 90 % interval from 237–802 to 188–1031 — a 60 % wider
fan on a record that already says previous rounds' long-horizon intervals were too wide. At a fixed
total width, A8 shifts the +4 upper bound by about 3 %; its real work is on the shape, not the size.

---

## 12. Where the data were too thin for a defensible forecast

* **Which province is actually driving the fall.** The anchor week's provincial split rests on
  **six** of seven INSP reporting days rescaled by 1.2112, and the narrative disagrees with the CSV
  by one to three cases on several days. Ituri's unanimous decline and North Kivu's sign-ambiguous
  flatness are both read off four weekly blocks. I would not defend a provincial forecast from this;
  it is used only to decompose a national level and a national rate.
* **North Kivu's direction.** Its three rate estimators are −0.009, +0.109 and −0.080. Its
  positivity collapsed on one day (4.7 %, 6 Nov) and was 13.8–17.8 % on the three days before. One
  day is not a trend. This is carried as uncertainty, not as a rate.
* **Whether the 6 November contact-tracing collapse is real.** It coincides with Ituri reporting a
  smaller contact denominator and Bafwasende reporting none, so an unknown part of it is
  non-transmission of data. A8 is deliberately sized small for this reason.
* **Tshopo and "Other".** Blocks of 2.4 and 0 are not a series. Both are floored rather than
  projected.
* **Mobility data.** `data/raw/bdbv2026_mobility_data/` was read; its newest layers (Flowminder
  relocations to April 2026, IOM DTM Ituri round 14 January 2026, static point-of-entry passenger
  counts) all predate this outbreak's current phase by six months or more. There is no defensible
  way to map them onto *reported confirmed counts* four weeks ahead, and nothing from them enters
  the model.
* **The 2 November hole** is imputed at the week's average provincial mix. The weekly totals are
  unaffected, but the day-of-week factors lost a Monday and a Tuesday, which is why the window was
  widened to 35 days.
* **Not forecast here at all:** true incidence, under-ascertainment, whether the curve has turned,
  and spread to other countries. This file is about reported confirmed counts in DRC.

---

## 13. Self-check

`..._validate.py` re-reads the published CSV and the raw series and confirms:

* **16 rows**; header matches the required field list exactly, in order.
* `country` = DRC, `forecast_date` = 2026-11-10, `anchor_date` = 2026-11-07 on every row; the anchor
  is **independently re-derived** from `DRC_numerical_data_daily.csv` as 10,920 / 5,323.
* All four `horizon_date`s are **Sundays**, with `days_from_anchor` = 8 / 15 / 22 / 29 matching the
  date arithmetic; `new` at +1 covers the 8-day bridging interval, at +2…+4 seven days.
* All values are **non-negative integers** and every row's quantile ladder is
  lo90 ≤ lo80 ≤ … ≤ median ≤ … ≤ hi90.
* **+1 cumulative = anchor + +1 new at every one of the nineteen quantile levels**, for both metrics.
* Cumulative quantiles are ≥ the anchor and **non-decreasing across horizons** at every level.
* Every current-outbreak figure traces to `data/processed/DRC_numerical_data_daily.csv` or to the
  in-repo INSP summaries; every web input is cited with URL and date in §0.2 and enters only as
  cross-check or qualitative context.

```
ALL CHECKS PASSED
```
