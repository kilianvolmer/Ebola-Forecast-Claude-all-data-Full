# Four-week-ahead reported-numbers forecast — 2026 Bundibugyo virus disease outbreak, DR Congo

**forecast_date** 2026-09-29 · **information cutoff** 2026-09-29T01:00Z · **country** DRC only
**Output** `forecasts/numbers/2026-09-29_full.csv` (16 rows: cases/deaths × new/cumulative × +1…+4)

**Scripts (every CSV value is produced by these, none is typed in):**

| file | role |
|---|---|
| `reasoning/code/2026-09-29_numbers-forecast-full_fit.py` | reads the in-repo series and summaries; derives the anchor, the horizons, the anchor-aligned weekly blocks, the provincial case splits and the provincial laboratory denominators; writes the frame |
| `reasoning/code/2026-09-29_numbers-forecast-full_frame.json` | the frame — the only source of outbreak numbers the model consumes |
| `reasoning/code/2026-09-29_numbers-forecast-full_model.py` | the joint predictive simulation and the CSV writer (`self-check: PASS`) |
| `reasoning/code/2026-09-29_numbers-forecast-full_sim.json` | parameters, deterministic central path, re-centring factors, the 16 rows |
| `reasoning/code/2026-09-29_numbers-forecast-full_validate.py` | independent re-derivation of the frame, the full self-check, the scenario coverage audit and the scoring of the previous run (`VALIDATION PASS`) |

This forecast is about **reported confirmed counts only**. It says nothing about true incidence, about
under-ascertainment, about spillover, or about whether the curve has formally turned.

---

## 1. Anchor and horizons

`data/processed/DRC_numerical_data_daily.csv` runs to **2026-09-26**, which is the last date on or
before the cutoff carrying either cumulative confirmed cases or cumulative confirmed deaths.

| | value |
|---|---|
| **anchor_date** | **2026-09-26** |
| **anchor cumulative confirmed cases** | **8,067** |
| **anchor cumulative confirmed deaths** | **3,901** |
| cumulative crude CFR at the anchor | 48.36% |

Provenance: `DRC_numerical_data_daily_metadata.json` records the GitHub mirror
`https://raw.githubusercontent.com/INRB-UMIE/BDBV2026-Data/main/data/insp_sitrep/processed/` as
current to **2026-09-21** (7,773 / 3,759) and an INSP fallback for **2026-09-26**,
`https://insp.cd/sitrep-n135-mve-bdbv-26-09-2026/` (PDF
`https://insp.cd/wp-content/uploads/2026/09/SitRep_MVEBDB_135_26_09_2026.pdf`). The narrative in
`data/spread-summaries/spread_summary.json` reproduces SitRep n°135 for the reporting day of
26 September: **78 new confirmed cases, 49 confirmed deaths, cumulative 8,067 / 3,901**, which
matches the CSV row exactly.

Horizons are the first four Sundays strictly after forecast_date:

| horizon | date | days_from_anchor | block covered | block length |
|---|---|---|---|---|
| +1 | 2026-10-04 | **8** | 27 Sep – 4 Oct inclusive | **8 days (bridging)** |
| +2 | 2026-10-11 | 15 | 5 – 11 Oct | 7 days |
| +3 | 2026-10-18 | 22 | 12 – 18 Oct | 7 days |
| +4 | 2026-10-25 | 29 | 19 – 25 Oct | 7 days |

---

## 2. What the series says

Non-overlapping 7-day blocks ending at the anchor (a Saturday), so every block is day-of-week
balanced. Printed by `..._fit.py`:

| block ending | new confirmed cases | ×prev | new confirmed deaths | ×prev | κ = D/C |
|---|---|---|---|---|---|
| 2026-07-25 | 856 | 2.048 | 475 | 2.083 | 0.555 |
| 2026-08-01 | 548 | 0.640 | 252 | 0.531 | 0.460 |
| 2026-08-08 | 546 | 0.996 | 303 | 1.202 | 0.555 |
| 2026-08-15 | 651 | 1.192 | 365 | 1.205 | 0.561 |
| 2026-08-22 | 569 | 0.874 | 317 | 0.868 | 0.557 |
| 2026-08-29 | 527 | 0.926 | 269 | 0.849 | 0.510 |
| 2026-09-05 | 563 | 1.068 | 264 | 0.981 | 0.469 |
| 2026-09-12 | 596 | 1.059 | 300 | 1.136 | 0.503 |
| 2026-09-19 | 472 | **0.792** | 224 | 0.747 | 0.475 |
| **2026-09-26 (anchor)** | **395** | **0.837** | **202** | 0.902 | **0.511** |

The 2026-07-25 block contains the **22 July harmonisation lump** (+369 cases and +236 deaths on one
day), which is why the ×2.048 and the ×0.640 rebound sit next to each other. That pair inflates the
full-sample sd of the log weekly ratio to 0.2965; over the eight ratios since 1 August the sd is
**0.139** for cases and **0.178** for deaths. The lump is not smoothed away — it is carried
separately as artefact **A3**.

Mean log weekly case ratio: last 1 **−0.178**, last 2 **−0.206**, last 3 **−0.118**,
last 4 **−0.072**, last 8 −0.041. Day-of-week-balanced log-linear fits ending at the anchor:

| window | cases r/week | fitted current level | deaths r/week | fitted level |
|---|---|---|---|---|
| last 4 blocks | **−0.1296** | 412 | −0.1095 | 208 |
| last 5 blocks | **−0.0753** | 435 | −0.0737 | 215 |
| last 6 blocks | −0.0600 | 444 | −0.0764 | 214 |
| last 8 blocks | −0.0437 | 459 | −0.0650 | 220 |

A WHO-style 21-day comparison on the same series gives **1,463 confirmed cases in 6–26 September
against 1,583 in 16 August – 5 September, −7.6%, i.e. −0.026/week** — much shallower, because a
21-day window still averages over the August plateau.

**So the estimators disagree by a factor of eight** (−0.026/wk to −0.206/wk) depending on how much
weight the last two weeks carry. That spread is the single largest source of uncertainty in this
run, and it is what the growth-rate sd is calibrated to.

---

## 3. Is the fall real, or is it detection? — the denominator test

Last week's run concluded that the fall was **partly a detection artefact**, because Ituri's
laboratory throughput had collapsed 38.8% while its positivity rose 8.58 points. **That conclusion
does not survive this week's data.** Ituri's testing recovered and its positivity fell anyway.

Provincial case splits are parsed out of the INSP SitRep narratives in
`data/spread-summaries/spread_summary.json` (SitReps n°129–n°135, reporting days 20–26 September);
all seven days parse and the seven splits sum to **395 exactly**, matching the national block.
Laboratory denominators are parsed out of `data/npi-summaries/npi_summary.json`. Both parsers, and
the sum check, are in `..._fit.py`.

| province | cases prev wk → anchor wk | samples/day prev → anchor | positivity prev → anchor | volume test (20%) | positivity test (5 pp) | Chiu index | reading |
|---|---|---|---|---|---|---|---|
| **Ituri** | 298 → **242** (−18.8%) | 183.3 → **209.1** (+14.1%) | 23.09% → **16.53%** (**−6.56 pp**) | not crossed | **crossed, falling** | **−23.5%** | **genuine decline** |
| **North Kivu** | 133 → **121** (−9.0%) | 156.4 → **176.1** (+12.6%) | 12.15% → **9.81%** (−2.33 pp) | not crossed | not crossed | −14.3% | mild, weakly corroborated |
| **Haut-Uélé** | 28 → **24** (−14.3%) | 22.4 → **14.1** (**−36.9%**) | 17.83% → **24.24%** (**+6.41 pp**) | **crossed** | **crossed, rising** | **+7.9%** | **detection-limited** |
| Tshopo | 11 → **4** (−63.6%) | 6.9 → 6.7 (−2.1%) | 22.92% → 8.51% (−14.41 pp) | not crossed | crossed, falling | −63.3% | genuine but single digits |
| Bas-Uélé | 2 → **3** | 3.8 → 8.3 | 8.70% → 5.17% | — | — | — | sporadic |

The 5-percentage-point / 20%-volume threshold framework is the one used in the in-repo laboratory
study (`flexible_summary.json` entry 71, Preprints.org, 3 August 2026, Elvis Akem Tambe,
`https://doi.org/10.20944/preprints202608.0100.v1`): a province must cross one threshold and not
the other before positivity may be read as transmission. **Ituri now crosses the positivity
threshold and not the volume threshold, in the falling direction** — the clean signature of a real
fall. The ascertainment index of Chiu & Ndeffo-Mbah (*PLoS Comput Biol* 2021;17(9):e1009374,
`https://doi.org/10.1371/journal.pcbi.1009374`; undiagnosed prevalence ∝ √(positivity × case rate))
falls **−23.5%** in Ituri against a reported −18.8%: the underlying signal is falling *faster* than
the count, the opposite of last week's +25.8%.

Nationally, on matched days, samples rose from **376/day to 414/day (+10.1%)** while positivity
fell from **17.9% to 13.6% (−4.30 pp)** — a fall just under the 5-point threshold, on more testing.
Ituri's 13 September denominator is not in the parsed set (SitRep n°122's laboratory sentence is
not captured by the parser), so the previous week's Ituri figures are a 6-day average; the
13 September value of 211 samples is taken from the in-repo prior
(`reasoning/2026-09-22_numbers-forecast-full.md` §5.2, Ituri 13–19 Sep = 1,311 samples) only to
form the national total quoted in this paragraph, and is not used in the model.

**Two further corroborations that were absent last week:**

1. **Both death streams fell.** Anchor-week confirmed deaths split **127 community post-mortem
   swabs + 75 intra-CTE** (62.9% community) against **137 + 87** the week before. Last week the
   intra-CTE stream *rose* while community confirmations fell, which was the strongest single
   argument that the fall was ascertainment. This week intra-CTE deaths — which do not depend on
   community swabbing at all — fell **−13.8%**.
2. **The care denominators fell.** Ituri hospitalisations **439 (19 Sep) → 385 (25 Sep)** of 1,015
   beds; national patients in isolation/CTE **886 (19 Sep) → 773 (26 Sep)**; cumulative recoveries
   1,902 (20 Sep, WHO) → **2,070 (26 Sep)**, with 32–37 discharges a day at the end of the week.
   Ituri admissions ran 85, 77, 92, 77, 63, 72, 71 across 19–25 September — flat to slightly down.

**And two that cut the other way:**

- **The week ended on a jump.** 26 September recorded **78 confirmed cases at 18.5% national
  positivity**, the highest of the week, with the rise "most marked in Mandima health zone" and
  **34 of the 78 (43.6%) confirmed by community post-mortem swab**. A week that ends on its highest
  day is not a week to extrapolate steeply.
- **Living-case confirmations fell faster than community-death confirmations.** Non-post-mortem
  confirmations 335 → 268 (−20.0%) against community post-mortem confirmations 137 → 127 (−7.3%).
  The community-death share of new confirmations rose 29.0% → 32.2%. If detection of living cases
  is weakening faster than the epidemic, part of the fall is ascertainment after all.

---

## 4. Reporting artefacts carried explicitly

Each is a named parameter in `..._model.py` with its own probability and magnitude; none is applied
to the central path, all of them shape the bands.

| id | process | parameterisation | evidence |
|---|---|---|---|
| **A1** | **Haut-Uélé detection recovery** — one-sided uplift on the Haut-Uélé component only, persistent (a level shift, never given back) | P = **0.30** per block, multiplier U(1.05, 1.30) | samples/day −36.9% with positivity +6.41 pp; Chiu index +7.9% against a reported −14.3%; the province "appears in the day's point-of-entry indicator table not at all" on 24 and 26 September and "only three of the province's seven health zones transmit their reports regularly" (25 September) |
| **A2** | **Reporting suppression** from a responder stoppage or an access/security incident — transient (one block), not given back, because a community death not swabbed at the time is never confirmed later | P = **0.22** per block, multiplier U(0.80, 0.95) | Beni responder strike from **21 September** over 3–4 months of unpaid bonuses, suspending community engagement, psychosocial and community-relay work (`effectiveness_summary.json` 76, Actualité.cd 23 Sep); fatal clash at a Beni burial on **24 September** followed by four swab failures at Beni on 25 September; 19 of Ituri's 104 death alerts unswabbed on 22 September at Fataki and Mandima "for want of inputs and of teams"; Ituri safe-burial completion 78.2 / 80.9 / 73.1 / **60.4** / 75.0% across 20–24 September; no safe-burial or IPC data reported at all for Ituri or Haut-Uélé on 26 September; AP/WHO (28 Sep) that the country "is running out of health workers", Africa CDC 50 health-worker deaths since 15 May |
| **A3** | **Backlog / harmonisation lump** — an additive one-off | P = **0.06** per block, size U(60, 320) cases, deaths at 0.55 × the case lump | the single observed event, 22 July 2026: +369 confirmed cases and +236 confirmed deaths on one day (deaths/cases 0.64); nine weeks with no repeat |
| **A4** | **National ascertainment catch-up** — one-sided, persistent | P = **0.18**, multiplier U(1.03, 1.15) | 26 active laboratories with a stated combined capacity of **>4,700 samples/day** (WHO, 20 Sep) running at ~414/day; national samples analysed up 10% in the anchor week; WHO IHR Emergency Committee triangulation putting the true epidemic at **3–4×** the surveillance figure (`flexible_summary.json` 150) |

**A data-quality note, flagged and not used.** In `DRC_numerical_data_daily.csv` the column
`national_suspected_cases_in_isolation` holds **453 / 446 / 474** for 23 / 24 / 25 September. Those
are the *national samples analysed* on those days (SitReps n°132–134), not patients in isolation —
the SitReps give 893 / 848 / 828 in isolation. The forecast metrics
(`national_cumulative_confirmed_cases`, `national_cumulative_confirmed_deaths`) are unaffected.

---

## 5. The central path, with arithmetic

### 5.1 Structure

A damped-rate sub-epidemic mixture over five provincial components. Each component *p* carries a
weekly notification rate λ_p and a weekly log growth rate r_p; over a block of Δ weeks it
contributes `λ_p·(e^{r_pΔ}−1)/r_p` cases, then `λ_p ← λ_p·e^{r_pΔ}` and `r_p ← r_p·φ_p^Δ`, so each
component's growth rate decays geometrically toward zero rather than being held constant.

The sub-epidemic decomposition follows Chowell, Tariq & Hyman (*BMC Medicine* 2019;17:164,
`https://doi.org/10.1186/s12916-019-1406-6`), which on 2018–19 DRC Ebola data beat single-curve
growth models on both mean interval score and 95% prediction-interval coverage. The damped-rate
rather than saturating choice follows Roosa, Tariq, Yan, Hyman & Chowell (*J R Soc Interface*
2020;17(169):20200447, `https://doi.org/10.1098/rsif.2020.0447`), whose 29 weekly 1-to-4-week-ahead
forecasts of the 2019 DRC outbreak found logistic and Richards models at **0% 95%-PI coverage in
the oscillating phase**. Monte-Carlo percentile intervals follow Worden, Wannier, Hoff et al.
(*PLoS Negl Trop Dis* 2019;13(8):e0007512); ensemble parameter uncertainty follows Chowell
(*Infect Dis Model* 2017;2(3):379–398). 400,000 paths, seed 20260929.

**Half-week calibration (new this run, and it moves the numbers).** An observed weekly *total* is
the integral of the rate over the preceding week, `λ_A·(1−e^{−r})/r`, not the rate at the week's
end. Previous runs used the anchor-week total directly as λ_A, which over-states the level by
`e^{|r|/2}` — **+4.4% at r = −0.086**, compounding across four blocks. This run backs λ_A out
properly (`HALFWEEK_CALIBRATION = True`, function `anchor_level`). Ituri: 242 → **λ_A = 229.5**;
North Kivu: 121 → **116.8**.

### 5.2 Component parameters and why each rate was chosen

| component | λ₀ (anchor week) | **central r /week** | r sd | truncation | φ | φ sd | level log-sd | process log-sd |
|---|---|---|---|---|---|---|---|---|
| **Ituri** | 242 | **−0.105** | 0.105 | [−0.50, +0.30] | 0.90 | 0.08 | 0.055 | 0.055 |
| **North Kivu** | 121 | **−0.070** | 0.200 | [−0.62, +0.55] | 0.88 | 0.10 | 0.090 | 0.095 |
| **Haut-Uélé** | 24 | **−0.020** | 0.190 | [−0.80, +0.70] | 0.90 | 0.14 | 0.150 | 0.160 |
| **Tshopo** | 4 | **+0.120** | 0.280 | [−0.85, +0.85] | 0.85 | 0.16 | 0.260 | 0.250 |
| **Other** (Bas-Uélé 3 + Sud Ubangi 1) | 4 | **+0.030** | 0.330 | [−0.95, +0.95] | 0.90 | 0.16 | 0.280 | 0.250 |

plus a **persistent common national rate shock** ε ~ N(0, **0.085**) added to every component (so
the provinces stay positively coupled through national financing, workforce, security and reporting
policy) and a **common per-block process noise** of log-sd **0.070**.

- **Ituri −0.105/week.** Its four weekly log ratios are −0.172, −0.001, −0.208 over the last three
  transitions; the three-week net is −0.127/week. WHO external situation report 19 (data as of
  20 September) independently gives Ituri **−25.8% over 21 days = −0.0994/week**. −0.105 sits
  between the two, shrunk slightly toward the WHO grid. The positivity test licenses a genuinely
  negative rate here; the 26 September Mandima jump and the swabbing gaps at Fataki and Mandima are
  why it is not set at the raw −0.127.
- **North Kivu −0.070/week.** Weekly counts 172 → 261 → 133 → **121**; log ratios +0.417, −0.675,
  **−0.094**. Three-week net −0.117/week. The positivity fall (−2.33 pp) crosses *neither*
  threshold, so the corroboration is weak; WHO's 21-day grid to 20 September still reports
  **+72.7%**; MSF said on 20 September that North Kivu accounts for "close to half" of new
  confirmed cases with positivity "risen sharply" (it is 30.6% of the anchor week's cases at 9.81%
  positivity in the INSP series — see §8, disagreements). The province surged at +0.41/week twice
  and halved once. The rate is therefore shrunk hard toward zero and given the **widest rate sd in
  the model (0.200)** with a truncation that keeps both a repeat of the surge and a repeat of the
  collapse alive.
- **Haut-Uélé −0.020/week.** The raw three-week net is −0.106/week, but the province is the one
  that fails the denominator test this week (−36.9% volume, +6.41 pp positivity, Chiu index
  **+7.9%**), Dungu was newly affected on 18 September, and its reporting is intermittent. Near
  flat, with the upside carried by A1 rather than by the rate.
- **Tshopo +0.120/week.** 6 → 11 → **4**, with positivity 22.9% → 8.5% on flat volume, so the fall
  is real — but four is one week of a single-digit series in a province where a response physician
  died on 24 September, where five of seven confirmed patients in isolation are front-line
  providers, where contact follow-up collapsed to **34.8% on 24 September**, and where the Ervebo
  hub depot was in stock-out on 25 and 26 September. Mean-reverting upward; the sd dominates.
- **Other +0.030/week.** Bas-Uélé notified 3 and Sud Ubangi 1; Bas-Uélé still had **no
  standards-compliant treatment or transit centre and no ambulance on 26 September**. Single
  digits; the sd dominates the rate.

Case-share-weighted central national rate at the anchor: **−0.0855/week**
( = [242(−0.105) + 121(−0.070) + 24(−0.020) + 4(+0.120) + 4(+0.030)] / 395 ).
That sits between the four-week mean (−0.072) and the three-week mean (−0.118), and almost exactly
on the five-block log-linear slope (−0.075). **It is deliberately shallower than the last two
observed weeks (−0.206 mean).** The reason is the outbreak's own record: after the two declining
weeks to 22 and 29 August (×0.874, ×0.926) it rebounded to ×1.068 and ×1.059. A two-week fall in
this series has not previously been the start of a monotone decline.

### 5.3 The resulting deterministic central mixture

Printed by `..._model.py`:

| block | Ituri | North Kivu | Haut-Uélé | Tshopo | other | **total** | weekly-equivalent | ×prev week |
|---|---|---|---|---|---|---|---|---|
| anchor week (7 d) | 242 | 121 | 24 | 4 | 4 | **395** | 395 | 0.837 |
| **+1** 2026-10-04 (**8 d**) | 247.2 | 128.3 | 26.8 | 5.2 | 4.7 | **412.2** | **360.7** | 0.913 |
| **+2** 2026-10-11 (7 d) | 194.4 | 104.6 | 23.0 | 5.1 | 4.3 | **331.4** | 331.4 | 0.919 |
| **+3** 2026-10-18 (7 d) | 177.9 | 98.9 | 22.6 | 5.6 | 4.4 | **309.4** | 309.4 | 0.934 |
| **+4** 2026-10-25 (7 d) | 164.3 | 94.0 | 22.3 | 6.1 | 4.5 | **291.1** | 291.1 | 0.941 |

Worked example, Ituri at +1: λ_A = 242 / [(1 − e^{0.105})/(−0.105)] = 242 / 1.05438 = **229.52**;
Δ = 8/7 = 1.142857 weeks; block = 229.52 × (e^{−0.105×1.142857} − 1)/(−0.105) = 229.52 × 1.07695 =
**247.2**. Then λ ← 229.52 × e^{−0.12} = 203.6 and r ← −0.105 × 0.90^{1.142857} = **−0.0931**, so
the +2 block is 203.6 × (e^{−0.0931} − 1)/(−0.0931) = 203.6 × 0.95488 = **194.4**.

The path declines **−8.7%, −8.1%, −6.6%, −5.9%** per week: a real but decelerating decline, ending
at roughly three-quarters of the anchor week.

**Median cumulative confirmed cases:** 8,067 → **8,479 → 8,819 → 9,135 → 9,432**.

### 5.4 Deaths

New deaths in a block are `κ · Δ · (0.65·c_block + 0.35·c_previous_block)` in weekly-equivalent
case rates. The lag weights are short because most fatal cases in this outbreak are ascertained at
or after death: **62.9% of the anchor week's confirmed deaths were community post-mortem swabs**.
The clinical anchors are median onset-to-death **8 days (IQR 7–11)** in laboratory-confirmed EVD
(Bah EI et al., *NEJM* 2014), against a mean serial interval of **15.3 ± 9.3 days** equal to the
mean generation time (WHO Ebola Response Team, *NEJM* 2014;371(16):1481–95,
`https://www.nejm.org/doi/full/10.1056/NEJMoa1411100`), with a BDBV incubation of **6–7 days**
(Hoenen T, *npj Viruses* 2026;4:28, `https://doi.org/10.1038/s44298-026-00204-6`).

**Why the lag matters here.** The raw anchor-week κ is 202/395 = **0.5114**, well above the 14-day
0.4913, 21-day 0.4962 and 28-day 0.4886 trailing values. That rise is exactly what a lag produces
when cases are falling: deaths in the anchor week partly reflect the larger preceding week. Applying
the lag removes it: the lagged case measure is 0.65 × 395 + 0.35 × 472 = **421.95**, and
202 / 421.95 = **0.4787** — back in line with the month-long trailing range. **No change in
clinical severity is assumed or implied.**

Provincial κ weights use the only in-repo relative figure: North Kivu's confirmed-case fatality
**62.2% on 13 September against a national 48.4%**, with Ituri 45.4–45.6% in the same series
(`context_summary.json`), ratio **1.367**. The level is pinned so the mixture reproduces the anchor
week exactly:

`261.6x + 125.2(1.367x) + 25.4(0.95x) + 6.45(1.07x) + 3.3(1.07x) = 467.3x = 202 → x = 0.4323`

giving κ_Ituri **0.432**, κ_NorthKivu **0.591**, κ_Haut-Uélé **0.411**, κ_Tshopo/other **0.463**,
and a mixture κ of **0.4787 = 202 / 421.95** exactly. Because North Kivu's case share moves only
30.6% → 32.3% across the horizon, the mixture κ barely drifts. **No clinical interpretation is
placed on the provincial ratio**: `context_summary.json` records WHO's own caution that the gap
"may reflect variations in health-care access, timeliness of case detection and care-seeking,
insecurity-related barriers … and differences in surveillance sensitivity and case ascertainment",
and `flexible_summary.json` entry 38 (medRxiv, `https://doi.org/10.64898/2026.07.28.26359162`)
finds health-zone fatality ratios in this outbreak "index surveillance heterogeneity, ascertainment
and administrative reporting rather than biological severity or care quality". It is used purely as
a relative ascertainment weight.

κ uncertainty: common national log-sd 0.075, component log-sd 0.11 / 0.15 / 0.28 / 0.35 / 0.35, a
per-block random walk of log-sd 0.042, and the realised mixture truncated to **[0.33, 0.68]**.

**Median new confirmed deaths:** **205 (8 days), 165, 153, 144**.
**Median cumulative confirmed deaths:** 3,901 → **4,106 → 4,275 → 4,433 → 4,579**.

Path-consistent implied cumulative CFR (percentiles taken within each simulated path, not across
band corners): **48.43% / 48.49% / 48.53% / 48.56%** at the median, against 48.36% at the anchor;
the 5th–95th range widens from 47.80–49.08% to 46.88–50.33%. The 95th percentile stays below the
**53.8%** recorded in the 2012 Isiro BDBV outbreak in DRC (Kratz T, Roddy P, Tshomba Oloma A, et al.,
*PLoS ONE* 2015;10(6):e0129333, `https://doi.org/10.1371/journal.pone.0129333`), and the 5th stays
above the **40%** of 2007 Uganda (MacNeil A, Farnon EC, Wamala JF, et al., *Emerg Infect Dis*
2010;16(12):1969–1972, `https://doi.org/10.3201/eid1612.100627`). Both sit inside the **32–55%**
confirmed-case range for the two previous BDBV outbreaks used by the 2026 operational-epidemiology
paper on this outbreak (Akem TE, Oben EC, *PLOS Global Public Health*, 27 August 2026,
`https://doi.org/10.1371/journal.pgph.0006680`).

### 5.5 Median re-centring (a methodological note, because it changes the numbers)

Block incidence `(e^{rΔ}−1)/r` is convex in r, and the **median of a sum of five independently
drawn right-skewed components exceeds the sum of their medians**. Left alone, the ensemble median
would sit above the deterministic central mixture by 1.9% at +1 and **16.5% at +4**, so the
published median would express the convexity of the parameterisation rather than the central
epidemiological judgement. The ensemble is therefore re-centred by one multiplicative factor per
block and per metric — cases **0.9810, 0.9468, 0.9050, 0.8584**; deaths **0.9751, 0.9486, 0.9109,
0.8658** — so the simulated median reproduces the deterministic mixture exactly. This is a
**location shift only**: relative band widths, the artefact skew and the implied κ on the median
path are unchanged, and the factors are printed by `..._model.py`.

---

## 6. Uncertainty: how wide, and why it grows

Observation noise is Poisson on each block count; quantiles are taken with
`numpy.percentile(..., method="nearest")` so every reported value is an order statistic of an
integer path, which is what makes the `+1` cumulative identity hold exactly.

**Realised 90% band as a multiple of the median (new counts), printed by the model:**

| horizon | cases 90% | cases 50% | deaths 90% | effective log-sd (cases) |
|---|---|---|---|---|
| +1 (8 d) | ×0.726 – ×1.437 | ×0.879 – ×1.146 | ×0.732 – ×1.449 | **0.208** |
| +2 | ×0.611 – ×1.678 | ×0.816 – ×1.229 | ×0.618 – ×1.691 | 0.307 |
| +3 | ×0.524 – ×1.929 | ×0.767 – ×1.311 | ×0.523 – ×1.948 | 0.396 |
| +4 | ×0.454 – ×2.216 | ×0.725 – ×1.388 | ×0.451 – ×2.236 | **0.482** |

**Calibration of the width.** The observed one-step sd of the log weekly ratio since 1 August is
**0.139** for cases and **0.178** for deaths (the 22 July lump is excluded and handled by A3). The
+1 effective log-sd of **0.208** is about 1.5× that, the excess being (i) the eight-fold spread
across trend estimators in §2, (ii) the 8-day rather than 7-day bridging block, and (iii) the
artefact tails. At +4 the width is driven by the persistent rate uncertainty compounding through
the damping: σ_R ≈ 0.124/week on the national rate (0.085 common ⊕ the case-share-weighted
component sds) times the damped sum 1.143 + 0.882 + 0.790 + 0.707 = 3.52 gives 0.435 of the 0.482
total, with block noise and the artefacts supplying the rest. Deaths are marginally wider than
cases at every horizon, matching their larger observed one-step sd.

The in-repo rolling-origin evaluation of real-time forecasts on this outbreak's own data
(`flexible_summary.json` entry 37, medRxiv, 30 July 2026) concludes that **"21 days, not 28, is the
longest routine operational horizon supportable"**. The +4 row is **29 days from the anchor**. That
is a direct warning about the +4 row and is one reason its 90% band spans 8,919–10,329 cumulative
cases.

**Dependence between horizons and between metrics.** Drawn **once per path and held**: each
component's growth rate (including the shared national shock), its damping φ, its anchor level, the
common and component κ factors, and the A4 catch-up indicator. Drawn **per block**: common and
component process noise, the A2 suppression event, the A3 lump, the κ random-walk step, and the
Poisson observation noise. A1 fires per block but shifts the Haut-Uélé level permanently. Realised
correlations of the log new counts in the ensemble:

| | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| **+1** | 1.00 | 0.57 | 0.59 | 0.60 |
| **+2** | 0.57 | 1.00 | 0.76 | 0.78 |
| **+3** | 0.59 | 0.76 | 1.00 | 0.84 |
| **+4** | 0.60 | 0.78 | 0.84 | 1.00 |

Log new cases against log new deaths in the same block: **0.70, 0.83, 0.89, 0.92** — deaths are
computed from the same path's case rates, which is what keeps the implied CFR in a narrow band on
every path. **Cumulative = anchor + cumsum(new) on every path**, so the cumulative quantiles are
order statistics of the path-wise sum and are *not* the running sums of the `new` quantiles; only at
+1, where the map is monotone, does cumulative = anchor + new hold quantile by quantile.

---

## 7. Scenario coverage audit

Undamped constant-rate scenarios run off the anchor week by `..._validate.py`; a calibration check,
not additional forecasts. Position inside the published **cumulative confirmed case** band:

| scenario | r/week | +1 | +2 | +3 | +4 |
|---|---|---|---|---|---|
| last-2-week mean ratio continues | −0.206 | 8,429 in50 | 8,684 in90 | 8,890 in90 | 9,059 in90 |
| last-3-week mean ratio | −0.118 | 8,465 in50 | 8,772 in50 | 9,044 in50 | 9,286 in50 |
| 4-block log-linear slope | −0.130 | 8,460 in50 | 8,759 in50 | 9,022 in50 | 9,253 in50 |
| last-4-week mean ratio | −0.072 | 8,485 in50 | 8,823 in50 | 9,138 in50 | 9,431 in50 |
| 5-block log-linear slope | −0.075 | 8,483 in50 | 8,820 in50 | 9,131 in50 | 9,421 in50 |
| WHO-style 21-day comparison | −0.026 | 8,506 in50 | 8,879 in50 | 9,243 in50 | 9,597 in50 |
| **plateau (the 8-week Aug–Sep regime)** | 0.000 | 8,518 **in50** | 8,913 **in50** | 9,308 **in50** | 9,703 **in50** |
| IHR case-based Rt 1.24 | +0.098 | 8,568 in90 | 9,056 in90 | 9,593 in90 | 10,186 in90 |
| IHR mortality-based Rt 1.55 | +0.199 | 8,626 in90 | 9,231 **>hi90** | 9,969 **>hi90** | 10,870 **>hi90** |

The scenario the band does **not** cover is the IHR Emergency Committee's mortality-based
Rt = 1.55 / doubling time 21 days (`flexible_summary.json` entry 150, meeting 18 August 2026,
report transmitted 28 August). That estimate was made during a growth phase, six weeks before the
anchor, and would require the weekly count to reach ~900 by 25 October — above the outbreak's
all-time weekly peak of 651. Against two consecutive declining weeks corroborated by falling
positivity on rising testing volume, that is deliberately placed outside the 90% band. The 95th
percentile of the +4 weekly count is **645**, i.e. a return to the all-time peak, which is the
resurgence this run does cover.

**Other external anchors.**

- `flexible_summary.json` entry 5 — Chamla, Belizaire, Co, Jinadu, Mamadu & Atagbaza (WHO),
  recalibrated stochastic SEIRD study, *Lancet Infect Dis*, 25 June 2026
  (`https://www.thelancet.com/journals/laninf/article/PIIS1473-3099(26)00320-8/fulltext`): central
  scenario **~8,210 cumulative confirmed cases by September 2026**. The reported series reached
  8,067 on 26 September and this run's median path crosses 8,210 around **29 September – 1 October**
  — within days of that scenario's month boundary. The same model's high branch (>66,000 by
  September if control fails) has never been live.
- `flexible_summary.json` entry 4 — US CDC, *MMWR*, 11 June 2026
  (`https://www.cdc.gov/mmwr/volumes/75/wr/mm7522e1.htm`): median R₀ **2.51 (IQI 2.27–2.82)**; under
  70% isolation, 94% of simulations produced fewer than 10,000 cases by 22 August. The median
  cumulative case path stays below 10,000 through 25 October (9,432); **P(cumulative confirmed
  cases > 10,000 by 25 October) = 12.4%** in this ensemble.
- `flexible_summary.json` entry 169 — Lupande Mwenebitu et al., Preprints.org, 18 August 2026
  (data to 14 July): six-month conditional projections of **2,624 / 3,942 / 10,839** cumulative
  confirmed cases. Only the third branch is still live; this run's +4 median of 9,432 is inside it.
- **epiforecasts.io live Bayesian nowcast/forecast of this outbreak**
  (`https://epiforecasts.io/BVDOutbreakSize/stable/`, report updated 21 September 2026, **data
  as of 16 September 2026**, fetched 2026-09-29): reports 7,475 confirmed cases and 3,605 confirmed
  deaths as of 16 September. The case figure matches the in-repo series exactly for 16 September;
  the death figure sits between the in-repo 3,577 (15 Sep) and 3,639 (17 Sep), the series having no
  16 September death value. The pages served do not publish headline point forecasts, and the report
  is ten days stale against this anchor, so it is used only as a consistency check on the level.

---

## 8. Qualitative evidence, and what it moved

**Pushing the median down / deepening the lower tail**

- Ituri's fall now passes the denominator test (§3) and the Chiu index falls faster than the count.
- Both death streams fell, including intra-CTE deaths (−13.8%), which do not depend on community
  swabbing.
- Care denominators fell: Ituri hospitalisations 439 → 385 of 1,015 beds; national isolation
  886 → 773; recoveries 1,902 → 2,070 with 32–37 discharges a day at the end of the week.
- Capacity keeps arriving: **49 treatment centres / 1,535 active beds at 59.1% national occupancy**
  and **26 active laboratories with >4,700 samples/day stated capacity** (WHO, 20 September); North
  Kivu's standards-compliant beds rose **228 → 308** with the Matanda CTE opening at Katwa and the
  Ugandan-provided ITAV facility at Butembo on 20–21 September, and to **354** by 24 September.
- Ituri's community engagement improved markedly on 26 September (293 of 320 feedback items resolved
  within 48 hours, 9,937 home visits reaching 35,228 people).
- Government approval of a revised **180-day, US$1.3 billion** multisectoral plan on 26 September
  (`other_findings_summary.json` 46).

**Pushing the median up / fattening the upper tail**

- **Contact follow-up is falling on a growing denominator**: **83.4% (23 Sep) → 79.2% → 77.8% →
  74.7% (26 Sep)**, with contacts under follow-up stuck at ~23,200–23,400 while the listed
  denominator grew 29,542 → **31,034**. Tshopo collapsed to **34.8%** on 24 September. This is a
  capacity ceiling, and unmonitored contacts are next month's cases.
- **North Kivu's community-alert notification is erratic and mostly far below expectation**: 17.6%,
  30.9%, 50.4%, 47.6%, 42.0%, 81.1%, **20.6%** of expected across 20–26 September.
- **The workforce is the binding constraint.** AP copy (ABC/NBC, 28 September) reports WHO saying
  the country "is running out of health workers", repeated strikes over delayed pay, and, citing
  Africa CDC, **50 health-worker deaths** since 15 May; a treatment centre needs ~300 staff to run
  (AP via Noovo Info, 23 September). The Beni responder strike began 21 September.
- **Acceptance incidents.** A fatal clash at a Beni burial on 24 September; a party official beaten
  to death in Butembo on 28 September hours after a radio broadcast urging Ebola awareness; a
  confirmed case recovered from Nyankunde "with the complicity of the nursing staff" on
  24 September; a validated suspect refusing transfer at Mabakese on 26 September.
- **Detection failures at the crossings**: 0 of 1 intercepted bodies swabbed on 23 September, 0 of 2
  in Ituri on 24 September, 0 of 1 on 26 September.
- **MSF's reading.** `effectiveness_summary.json` 71 and `other_findings_summary.json` 59
  (Actualité.cd / Congo Quotidien, 19–20 September): undetected transmission chains appear already
  established in the main hotspots, and judging the epidemic controlled because some treatment
  centres receive fewer patients would be a mistake.

**Neutral to the median, widening both tails**

- The characterisation dispute persists: WHO's "encouraging signs" (16 and 20 September) against
  MSF's "it would be a mistake" and the UN humanitarian coordinator calling the peak claim premature
  (`other_findings_summary.json` 59).
- Wire-service totals lag Congolese daily bulletins by up to two days and rival totals circulate for
  the same as-of date (`other_findings_summary.json` 47) — a reason to anchor only on the in-repo
  INSP-derived series, which this run does.

**Disagreements with the in-repo series, recorded not smoothed**

1. **MSF vs INSP on North Kivu.** MSF (Actualité.cd, 20 September) says North Kivu accounts for
   "close to half" of new confirmed cases with positivity risen sharply. In the INSP series the
   province is **30.6%** of the anchor week's 395 confirmed cases, with positivity **falling**
   12.15% → 9.81% on 12.6% more testing. The series is the reference; the disagreement is one reason
   North Kivu carries the model's widest rate sd.
2. **WHO's 21-day grid vs the weekly blocks.** ESR 19 (data as of 20 September) has North Kivu at
   **+72.7%** over 21 days while the province's last two weekly blocks are 133 and 121. The windows
   differ — WHO's includes the surge — and both are recorded.
3. **The auxiliary isolation column** for 23–25 September (§4) holds sample counts, not isolation
   counts. Flagged; the forecast metrics are unaffected.

**Intervention effects assessed for the window**

- **Pharmaceutical: none built in.** As of 20 September WHO reports **4,944 people vaccinated**
  across 12 health zones in 5 provinces, the bulk in Tshopo (4,953 by 26 September, then a hub-depot
  stock-out) and **outside the epicentre**. Ervebo reached the Ituri epicentre only on
  19–20 September: 30 people on 20 September, cumulative **96 of a 300 target by 23 September**,
  plus 135 on 24 September. **Frontline vaccination had still not started in North Kivu on
  26 September.** Of the 70,000 doses allocated on 17 August, 20,000 are for a Phase 3 trial, 2,000
  for the BRAVO observational study and 30,000 for frontline workers under research protocols; WHO's
  SAGE concluded on 19 August that the evidence is **insufficient to support programmatic use for
  BVD and that efficacy against BVD in humans remains unknown**. Nothing here can bend reported
  counts within four weeks, and nothing is modelled as doing so.
- **Non-pharmaceutical: already inside the observed decline, not added on top.** Treatment and
  laboratory capacity are expanding and safe-burial coverage ran 86.5% nationally in 14–20 September
  (WHO), while contact follow-up, community-alert notification and responder pay are deteriorating.
  The net of the two is what the last two weekly blocks already measure; the model therefore
  extrapolates the observed net rate with damping instead of adding a separate intervention effect.
  The deterioration side is what motivates artefact A2 and the wide upper tail.

**Mobility data** (`data/raw/bdbv2026_mobility_data`, described in
`data/processed/README_bdbv2026_mobility_data.md`) is structural only for this task: `manifest.json`
`checked_at` is still **2026-07-27T00:18:32Z**, unchanged for nine consecutive runs, with OSRM
matrices at period 2026-03, IOM DTM weekly matrices ending 2025-12-22 and Flowminder relocation
matrices 2026-03 → 2026-04. Nothing in it is current enough to move a four-week forecast of DRC
reported counts, and it enters nowhere in the model.

---

## 9. Results

`forecasts/numbers/2026-09-29_full.csv`. Median **[50% interval]** (90% interval). **+1 covers
8 days (27 Sep – 4 Oct); +2…+4 cover 7 days each.**

**New confirmed cases**

| horizon | median | 50% | 90% |
|---|---|---|---|
| +1 2026-10-04 (8 d) | **412** | 362–472 | 299–592 |
| +2 2026-10-11 | **332** | 271–408 | 203–557 |
| +3 2026-10-18 | **309** | 237–405 | 162–596 |
| +4 2026-10-25 | **291** | 211–404 | 132–645 |

**Cumulative confirmed cases**

| horizon | median | 50% | 90% |
|---|---|---|---|
| +1 | **8,479** | 8,429–8,539 | 8,366–8,659 |
| +2 | **8,819** | 8,714–8,943 | 8,591–9,162 |
| +3 | **9,135** | 8,966–9,340 | 8,771–9,716 |
| +4 | **9,432** | 9,189–9,736 | 8,919–10,329 |

**New confirmed deaths**

| horizon | median | 50% | 90% |
|---|---|---|---|
| +1 (8 d) | **205** | 180–234 | 150–297 |
| +2 | **165** | 135–202 | 102–279 |
| +3 | **153** | 117–201 | 80–298 |
| +4 | **144** | 104–200 | 65–322 |

**Cumulative confirmed deaths**

| horizon | median | 50% | 90% |
|---|---|---|---|
| +1 | **4,106** | 4,081–4,135 | 4,051–4,198 |
| +2 | **4,275** | 4,223–4,338 | 4,162–4,450 |
| +3 | **4,433** | 4,348–4,535 | 4,253–4,722 |
| +4 | **4,579** | 4,460–4,730 | 4,328–5,023 |

By 25 October the median path has the outbreak at **1.17× its anchor cumulative case count** and
**1.17× its anchor deaths**, with the weekly reported count down from 395 to **291**.

**Exceedance probabilities in the same ensemble** (printed by `..._model.py`):

| threshold | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| cumulative confirmed cases > 9,000 | 0.0% | 17.1% | 70.0% | 90.6% |
| cumulative confirmed cases > 9,500 | 0.0% | 0.2% | 13.1% | 43.4% |
| cumulative confirmed cases > 10,000 | 0.0% | 0.0% | 1.3% | **12.4%** |
| cumulative confirmed deaths > 4,500 | 0.0% | 2.1% | 32.3% | 66.5% |
| cumulative confirmed deaths > 5,000 | 0.0% | 0.0% | 0.3% | 5.7% |

P(the weekly reported count at +4 is back above the outbreak's all-time weekly peak of 651) =
**4.8%**; P(it has fallen below half the anchor week, under 198) = **21.0%**.

---

## 10. How the previous forecast scored, and what changed

The realised series now runs to **26 September**, one day past the previous run's +1 horizon of
27 September. Where a 27 September figure is needed it is stated as an estimate: the anchor week's
mean daily rate is 395/7 = 56.4 cases and 202/7 = 28.9 deaths, so
**27 September ≈ 8,067 + 56 = 8,123 cases and 3,901 + 29 = 3,930 deaths** (applying the prior run's
own Sunday multiplier of 0.886 instead gives 8,117 and 3,927 — the conclusion is the same).

| run | horizon | median [50%] (90%) | outturn | verdict |
|---|---|---|---|---|
| 2026-09-22 | +1, 27 Sep cases | 8,208 [8,137–8,292] (8,049–8,445) | ≈8,123 (est.) | **inside 90%, below lo50 — over-predicted 1.0%** |
| 2026-09-22 | +1, 27 Sep deaths | 3,955 [3,923–3,992] (3,887–4,067) | ≈3,930 (est.) | inside 50% — over-predicted 0.6% |
| 2026-09-15 | +2, 27 Sep cases | 8,548 [8,380–8,766] (8,172–9,141) | ≈8,123 (est.) | **below lo90 — over-predicted 5.2%** |
| 2026-09-15 | +2, 27 Sep deaths | 4,156 [4,068–4,273] (3,960–4,478) | ≈3,930 (est.) | **below lo90 — over-predicted 5.8%** |
| 2026-09-15 | +1, 20 Sep cases | 7,900 [7,816–7,994] (7,709–8,156) | 7,733 | below lo50, inside 90% — over 2.2% |
| 2026-09-08 | +1, 13 Sep cases | 7,239 [7,162–7,324] | 7,258 | inside 50% |
| 2026-09-08 | +2, 20 Sep cases | 7,813 [7,662–8,005] | 7,733 | inside 50% |
| 2026-09-01 | +3, 20 Sep cases | 7,471 [7,194–7,870] | 7,733 | inside 50% |

**The over-prediction has shrunk but not reversed.** The 15 September run missed *below* its own
90% band at +2 (−5.2% on cases, −5.8% on deaths), the 22 September run came in 1.0% and 0.6% high
at +1, and the runs before them were inside the 50% band. The common structural error in both
recent misses is the same: each assumed the reported count would hold up, and each following week it
fell. This run's central rate is the first in the series to be set materially negative.

**What changed from the 22 September run**

1. **The "Ituri is detection-limited" call is withdrawn.** Last run set Ituri at −0.030/week
   explicitly because its count was believed to be suppressed by a 38.8% sampling collapse, and
   carried a one-sided Ituri ascertainment-recovery process at P = 0.30. Testing recovered
   **+14.1%** and Ituri fell **another 18.8%** with positivity down **6.56 points**. The Ituri
   central rate moves **−0.030 → −0.105**, and the Ituri recovery artefact is removed.
2. **The detection-limited province is now Haut-Uélé**, and A1 is redirected there at the same
   P = 0.30. Its weight in the national total is 6%, so its effect on the median is small.
3. **The national central rate moves from effectively flat (the prior run's weekly-equivalent path
   469 → 464 → 459 → 455, about −1%/week) to −0.0855/week damped (360.7 → 331.4 → 309.4 → 291.1).**
   At the shared 4 October horizon the
   cumulative-case median moves **8,672 → 8,479** (−2.2%); at 11 October **9,131 → 8,819** (−3.4%);
   at 18 October **9,586 → 9,135** (−4.7%).
4. **North Kivu's central rate moves +0.020 → −0.070/week**, because the province has now recorded
   two consecutive falls with positivity down on more testing — but its rate sd stays the widest in
   the model, because WHO's 21-day grid still reports +72.7% and MSF reads the province the other
   way.
5. **Half-week calibration of the anchor level is introduced** (§5.1). This alone removes a
   systematic **+4.4%** over-statement that every previous run in this series carried, and is a
   direct response to the pattern of small over-predictions.
6. **Bands are narrowed — by about a third at +4 in log-sd terms (0.724 → 0.482) and barely at
   all at +1.** The +4 90% band on new cases goes from
   ×0.31–×3.30 to **×0.45–×2.22**; the +1 from ×0.70–×1.44 to ×0.73–×1.44. The justification is
   that the picture is more coherent than last week: last run's sd(log weekly ratio) had just jumped
   to 0.170 on a move whose cause was disputed, whereas this week the fall is corroborated in both
   major provinces by positivity, by both death streams and by the care denominators. The +1 log-sd
   of 0.208 is still 1.5× the observed one-step sd of 0.139.
7. **The death lag is used to explain the κ rise rather than treating it as a level change.** Raw
   anchor-week κ jumped 0.475 → 0.511; the lagged measure puts it at 0.4787, inside the month-long
   0.486–0.496 trailing range, so no severity change is assumed.
8. **Uganda is dropped** and the header widened to the full lo90…hi90 decile set, per the current
   task definition. Uganda enters this file nowhere.

---

## 11. Key assumptions, and where the data are too thin

- **The reported series is the target.** Nothing here is corrected for under-ascertainment, even
  though the IHR Emergency Committee's triangulation puts the true epidemic at 3–4× the surveillance
  figure and Africa CDC says "three times". Under-ascertainment enters only as artefact A4, i.e. as
  a risk that *reported* counts rise because detection improves.
- **The anchor week is a clean read.** This is the load-bearing judgement. It rests on the
  denominator test in §3. If the 26 September Mandima jump is the start of a new Ituri wave rather
  than daily noise, the median is too low; that path is inside the upper half of the band
  (hi50 at +4 is 404 cases a week, hi90 is 645).
- **Damping toward zero growth, not toward zero incidence.** The model has no saturation and no
  susceptible depletion. Over four weeks in a country where 63 of 167 health zones are affected and
  7.9% of health areas, depletion is not a live mechanism; the decline is a control effect, which is
  what a damped rate represents.
- **The provincial decomposition is a device for generating the shape of the predictive
  distribution, not a provincial forecast.** No provincial numbers are published.
- **Where the data are too thin for a defensible forecast.** (i) **Tshopo, Bas-Uélé and Sud
  Ubangi** are single-digit weekly series with intermittent reporting; their central rates are
  judgement (mean reversion) rather than estimates, and their sds dominate their contributions. They
  are 2.8% of the anchor week, so this does not materially affect the national rows. (ii)
  **Haut-Uélé's true level is unknown this week**: its denominator fell by more than a third and
  only three of its seven health zones report regularly. (iii) **There is no provincial split of
  confirmed deaths** in the anchor week's SitReps beyond the intra-CTE counts, so the provincial κ
  weights rest on a single 13 September national/provincial fatality comparison, used as a relative
  weight only. (iv) **The +4 row is 29 days from the anchor**, beyond the 21 days the in-repo
  rolling-origin evaluation says is supportable; its width reflects that, but width is not a
  substitute for information.
- **No mobility, climate or conflict variable enters the model.** The mobility mirror is two months
  stale (§8); the seasonal outlook (`flexible_summary.json` 130, 228: wetter-than-normal
  October–December in eastern DRC) and the ACLED conflict series (entry 122: reported conflict
  fatalities in Ituri and North Kivu lower in August 2026 than in August 2025) were read and judged
  too indirect to parameterise over four weeks.

---

## 12. Sources

**In-repo, and the source of every current-outbreak figure in this document**

- `data/processed/DRC_numerical_data_daily.csv` + `DRC_numerical_data_daily_metadata.json` — daily
  cumulative confirmed cases and deaths; GitHub mirror
  `https://raw.githubusercontent.com/INRB-UMIE/BDBV2026-Data/main/data/insp_sitrep/processed/`
  through 2026-09-21; INSP fallback for 2026-09-26,
  `https://insp.cd/sitrep-n135-mve-bdbv-26-09-2026/`.
- `data/spread-summaries/spread_summary.json` — INSP SitReps n°129–n°135 (reporting days
  20–26 September 2026), WHO external situation report 19 (data as of 20 September 2026), Africa CDC
  briefs; provincial daily case splits, death composition, affected health zones.
- `data/npi-summaries/npi_summary.json` — INSP daily laboratory denominators and positivity by
  province, 18–26 September 2026; points of entry; safe-burial and decontamination activity.
- `data/context-summaries/context_summary.json` — contact-follow-up series 22–26 September;
  provincial positivity narrative; safe-burial completion and swab failures; North Kivu provincial
  case fatality 62.2% against a national 48.4% on 13 September; laboratory network size.
- `data/pharma-summaries/pharma_summary.json` — Ituri and North Kivu bed, admission and
  hospitalisation series; Ervebo deployment, coverage and stock position; SAGE position.
- `data/web_research/{effectiveness,other_findings,acceptance,flexible}_summary.json` — entries
  cited inline by index in §7 and §8.
- `data/raw/bdbv2026_mobility_data/manifest.json` (`checked_at 2026-07-27T00:18:32Z`) and
  `data/processed/README_bdbv2026_mobility_data.md`.
- `reasoning/2026-09-22_numbers-forecast-full.md` and `forecasts/numbers/2026-09-22_full.csv` — the
  prior run, used for §10 and for the single Ituri 13 September laboratory denominator noted in §3.

**Method and parameter sources (no current-outbreak figure is taken from the web)**

- Chowell G, Tariq A, Hyman JM. *A novel sub-epidemic modeling framework for short-term forecasting
  epidemic waves.* BMC Medicine 2019;17:164. `https://doi.org/10.1186/s12916-019-1406-6`
- Roosa K, Tariq A, Yan P, Hyman JM, Chowell G. *Multi-model forecasts of the ongoing Ebola epidemic
  in the DRC, March–October 2019.* J R Soc Interface 2020;17(169):20200447.
  `https://doi.org/10.1098/rsif.2020.0447`
- Worden L, Wannier R, Hoff NA, et al. PLoS Negl Trop Dis 2019;13(8):e0007512 — Monte-Carlo
  percentile prediction intervals.
- Chowell G. *Fitting dynamic models to epidemic outbreaks with quantified uncertainty.* Infect Dis
  Model 2017;2(3):379–398 — ensemble parameter uncertainty.
- Chiu WA, Ndeffo-Mbah ML. PLoS Comput Biol 2021;17(9):e1009374.
  `https://doi.org/10.1371/journal.pcbi.1009374` — the √(positivity × case rate) ascertainment
  diagnostic used in §3.
- WHO Ebola Response Team. NEJM 2014;371(16):1481–95.
  `https://www.nejm.org/doi/full/10.1056/NEJMoa1411100` — mean serial interval 15.3 ± 9.3 days.
- Bah EI, et al. NEJM 2014 — median onset-to-death 8 days (IQR 7–11).
- Hoenen T. *Bundibugyo virus — perspectives for the current outbreak.* npj Viruses 2026;4:28.
  `https://doi.org/10.1038/s44298-026-00204-6`
- Kratz T, Roddy P, Tshomba Oloma A, et al. PLoS ONE 2015;10(6):e0129333.
  `https://doi.org/10.1371/journal.pone.0129333` — Isiro 2012 BDBV, CFR 53.8%.
- MacNeil A, Farnon EC, Wamala JF, et al. Emerg Infect Dis 2010;16(12):1969–1972.
  `https://doi.org/10.3201/eid1612.100627` — 2007 Uganda BDBV, 17/43 (40%).
- Akem TE, Oben EC. PLOS Global Public Health, 27 August 2026.
  `https://doi.org/10.1371/journal.pgph.0006680` — 32–55% confirmed-case CFR in previous BDBV
  outbreaks.
- US CDC. *Modeled Scenario Projections for the Ebola Disease Outbreak Caused by Bundibugyo Virus,
  2026.* MMWR, 11 June 2026. `https://www.cdc.gov/mmwr/volumes/75/wr/mm7522e1.htm`
- Chamla D, Belizaire MRD, Co M, Jinadu K, Mamadu I, Atagbaza A. Lancet Infect Dis, 25 June 2026.
  `https://www.thelancet.com/journals/laninf/article/PIIS1473-3099(26)00320-8/fulltext`

**Web consulted this run (forecast context only; retrieved 2026-09-29)**

- epiforecasts, *Estimating the current size of the 2026 DRC Bundibugyo virus outbreak*
  (`https://epiforecasts.io/BVDOutbreakSize/stable/` and `.../analysis.html`), live report updated
  21 September 2026, data as of 16 September 2026 — used in §7 as a level consistency check.
- Al Jazeera, "DR Congo's Ebola outbreak spreads to two new health zones, WHO says", 25 September
  2026 (`https://www.aljazeera.com/news/2026/9/25/dr-congos-ebola-outbreak-spreads-to-two-new-health-zones-who-says`)
  — public confirmation of the WHO ESR 19 21-day provincial percentages (Ituri ≈ −26%, Haut-Uélé
  ≈ −15%, North Kivu ≈ +73%) and of the two newly affected health zones (Bulu in Sud Ubangi, Dungu
  in Haut-Uélé), both of which are also in the in-repo summaries.

---

## 13. Self-check

Run by `..._model.py` (`self-check: PASS`) and independently by `..._validate.py`
(`VALIDATION PASS`), which re-derives the anchor, the horizons and the anchor-week blocks from
`data/processed/DRC_numerical_data_daily.csv` without importing the other scripts.

- **Header** matches
  `forecast_date,anchor_date,days_from_anchor,country,metric,type,horizon,horizon_date,lo90,lo80,lo70,lo60,lo50,lo40,lo30,lo20,lo10,median,hi10,hi20,hi30,hi40,hi50,hi60,hi70,hi80,hi90`
  exactly.
- **16 rows**, one per metric × type × horizon, `country = DRC` on every row, no duplicates.
- **Ordering** `lo90 ≤ lo80 ≤ … ≤ lo10 ≤ median ≤ hi10 ≤ … ≤ hi90` holds in all 16 rows; all values
  are non-negative integers.
- **`new` at +1 covers the 8-day bridging interval** 27 September – 4 October
  (`days_from_anchor = 8`); `new` at +2…+4 covers the 7 days ending each horizon date
  (`days_from_anchor = 15, 22, 29`).
- **Cumulative ≥ anchor** (8,067 cases, 3,901 deaths) and **non-decreasing across +1…+4 at every one
  of the 19 quantile levels**, by construction (cumulative is a path-wise running sum of
  non-negative increments and quantiles are order statistics).
- **`+1` cumulative = anchor + `+1` new at every one of the 19 quantile levels**, verified for both
  metrics.
- **Interval widths are non-decreasing with horizon**: cumulative-case 90% widths 293, 571, 945,
  1,410 and 50% widths 110, 229, 374, 547; cumulative-death 90% widths 147, 288, 469, 695 and 50%
  widths 54, 115, 187, 270.
- **Every CSV value is traceable**: the frame (`..._frame.json`) carries every input number with its
  in-repo derivation; the parameters and the deterministic central path are printed by
  `..._model.py` and stored in `..._sim.json`; the CSV is the set of marginal quantiles of that one
  ensemble.
- **Every current-outbreak figure traces to an in-repo file**; the only web inputs are the two
  entries listed at the end of §12, both cited with URL and retrieval date, and neither supplies a
  count used in the model.
