# Four-week-ahead numbers forecast — 2026 Bundibugyo virus disease outbreak (DR Congo, Uganda)

- **forecast_date:** 2026-08-04 (run context; Tuesday)
- **Output CSV:** `/home/user/Ebola-Forecast-Claude-all-data-Full/forecasts/numbers/2026-08-04_full.csv` (32 rows = 16 per country)
- **Model script:** `/home/user/Ebola-Forecast-Claude-all-data-Full/reasoning/2026-08-04_numbers-forecast-full_model.py` (seed 20260804, 200,000 draws)
- **Diagnostic fit script:** `/home/user/Ebola-Forecast-Claude-all-data-Full/reasoning/2026-08-04_numbers-forecast-full_fit.py`
- **Basis:** reported **laboratory-confirmed** cases and **confirmed deaths** (deaths among confirmed cases). Suspected/probable cases and suspected deaths are excluded throughout.
- **Prior:** `reasoning/2026-07-28_numbers-forecast-full.md` and `forecasts/all/numbers/2026-07-28_full.csv`. Used as a prior only; §9 records how it verified and why this run departs from it.

This forecast covers reported **counts** only. It is not a forecast of curve-shape change, of geographic spillover, or of under-ascertainment.

---

## 1. Countries in scope

| Country | Status at forecast_date | Included? | Basis (in-repo) |
|---|---|---|---|
| **DR Congo** | **Active.** Transmission in 51 of 140 health zones across five provinces (Ituri, North Kivu, Haut-Uélé, Tshopo, South Kivu); Lubero (North Kivu) became newly affected with a first confirmed case — a death — confirmed 2 Aug 2026. Last confirmed case 2026-08-02. | **Yes** | `data/spread-summaries/spread_summary.json`, DRC country record (`status: active`, `last_confirmed_case_date: 2026-08-02`) |
| **Uganda** | **Declared over.** The Ministry of Health declared the outbreak over on **28 July 2026**; no confirmed case since 21 Jun 2026 in the repo series (Africa CDC records "no new confirmed case since 22 June"); 0 active contacts, 821 of 831 listed contacts had completed 21-day follow-up. Africa CDC now carries Uganda's figures "only as historical cumulative totals". | **Yes, as a closed chain with a live re-importation hazard** | `data/spread-summaries/spread_summary.json` (Uganda record, Africa CDC briefs 74–76); `data/processed/uganda/numerical_data_uganda_numerical_values.csv`; `data/web_research/effectiveness_summary.json` ("containment of the Ugandan transmission chain", direction `working`) |

Uganda is retained because the launching brief asks for it and because a re-importation would appear in Uganda's *reported confirmed* series inside the horizon. Its medians are therefore 0 new cases and 0 new deaths at every horizon, with a non-zero upper bound (§7). Strictly on the "active/ongoing transmission" test Uganda would now drop out; that judgement is recorded rather than buried.

Excluded: any medevac-only records (France, Germany in earlier reporting) — recovered exported cases with no autochthonous transmission. South Kivu is inside the DRC national total but its own episode is closed (last confirmed case 29 May 2026; Miti-Murhesa at 52–53 days without a case).

---

## 2. Anchors

| Country | anchor_date | Cum. confirmed cases | Cum. confirmed deaths | Cum. CFR |
|---|---|---|---|---|
| **DRC** | **2026-08-02** (Sunday) | **3,802** | **1,707** | 44.9% |
| **Uganda** | **2026-07-28** | **20** | **2** | 10.0% |

**DRC provenance.** Last row of `data/processed/DRC_numerical_data_daily.csv`. `data/processed/DRC_numerical_data_daily_metadata.json` records the mirror of `INRB-UMIE/BDBV2026-Data` (`https://raw.githubusercontent.com/INRB-UMIE/BDBV2026-Data/main/data/insp_sitrep/processed/insp_sitrep__national_cumulative_confirmed_cases__daily.csv`, `…__national_cumulative_confirmed_deaths__daily.csv`, both `latest_date: 2026-08-01`, values 3,748 / 1,657) plus an INSP fallback for 2026-08-02 citing **INSP SitRep n°080** (`https://insp.cd/sitrep-n080-mve-b_02-08-2026/`, PDF `https://insp.cd/wp-content/uploads/2026/08/SitRep_MVE_RDC_N_080_02-08-2026.pdf`) with `national_cumulative_confirmed_cases: 3802`, `national_cumulative_confirmed_deaths: 1707`. INSP (the national public health institute) is the authoritative national source and is used in preference to aggregators.

**Source disagreement, reconciled.** `data/web_research/other_findings_summary.json` records that for the same day (30 July 2026) WHO-sourced outlets gave **3,605 / 1,587** while outlets citing Congolese government communiqués gave **3,442 / 1,521** (Al Jazeera, 30 July) and **3,532 / 1,55x** (31 July). The repo INSP series gives exactly **3,605 / 1,587** for 30 July, i.e. it reconciles with WHO on the matching date; the lower government-communiqué figures are discarded. Africa CDC's briefs 74–76 also match INSP day by day (73 new on 30 July, 69 on 31 July, 74 on 1 August). Anchor kept at INSP.

**One-day discrepancy noted, not corrected.** SitRep n°080 narrates **58 new confirmed cases** for 2 August (Ituri 39, North Kivu 18, Haut-Uélé 1) while the cumulative advanced by only **54** (3,748 → 3,802), because North Kivu's retained provincial cumulative (414/285) diverges from a carry-forward (418/271) after reclassifications at Katwa (+6 cases, +14 deaths) and Butembo (−1 case, +2 deaths). The forecast target is the *reported cumulative*, so the reported 3,802 is used.

**Uganda provenance.** `data/processed/uganda/numerical_data_uganda_numerical_values.csv` row `2026-07-28`: `cumulative_confirmed_cases 20`, `cumulative_deaths 2`, `active_contacts_under_follow_up 0`, `contacts_completed_21_day_follow_up 821` of `contacts_listed_all_time 831`, `recoveries 18`, `imported_cases 15`, `local_cases 5`, `total_persons_tested 2482`, `travellers_screened 5465`. `numerical_data_uganda_metadata.json` gives `dashboard_as_of_date: 2026-07-28`. `numerical_data_uganda_cases.csv` shows the last new confirmed case on **2026-06-21** (19 → 20) and 0 every day through 2026-07-28. WHO's count of 21 cases / 3 deaths includes one **probable** case and death; because this forecast is on the confirmed basis, the anchor is 20 / 2.

---

## 3. Horizons

Week-endings for this outbreak are **Sundays**, verified two ways: WHO's weekly external situation reports carry "data as of" 5, 12, 19 and 26 July 2026, all Sundays 7 days apart; and INSP's own notification-week epidemic curve in the 2 August report spans "weeks 26 to 31", ISO week 31 ending Sunday 2 August 2026. The DRC anchor date is itself a Sunday, so `+0` = anchor and the DRC increments are clean 7-day blocks.

| horizon | horizon_date | weekday | days_from_anchor (DRC) | days_from_anchor (Uganda) |
|---|---|---|---|---|
| +1 | 2026-08-09 | Sunday | 7 | 12 |
| +2 | 2026-08-16 | Sunday | 14 | 19 |
| +3 | 2026-08-23 | Sunday | 21 | 26 |
| +4 | 2026-08-30 | Sunday | 28 | 33 |

The two anchors differ, so Uganda's first `new` block covers 12 days and blocks +2…+4 cover 7 days each. `cumulative = anchor + running sum of the weekly-new medians` holds exactly for both countries (checked in the script).

---

## 4. Reporting artefacts identified and how each is handled

1. **The 22 July 2026 provincial-database harmonisation (the big one).** `data/context-summaries/context_summary.json`: "A major data harmonisation on 22 July 2026 moved the national figures sharply: INSP integrated the harmonised provincial databases of Ituri and North Kivu, raising cumulative confirmed cases from 2 536 to 2 905 and confirmed deaths from 1 033 to 1 269 in a single day, and footnotes explicitly that the large increases observed in the cumulative counts result mainly from the integration of the harmonised provincial databases and do not reflect only the notifications of the last 24 hours." `data/spread-summaries/spread_summary.json` gives the 24-hour notifications for that day: **97 new cases and 62 deaths**.
   → **Lump = 369 − 97 = 272 cases and 236 − 62 = 174 deaths** (death share 0.64). The trend fit substitutes 97/62 for that day. The anchor keeps the full reported 3,802/1,707 because the forecast target is the reported series. This is the single most important adjustment in this run: without it the week to 26 July looks like 839 new cases instead of 567 and the whole curve looks like it is still accelerating.
2. **Continuing retrospective harmonisation, one-sided upward.** 27 July: a North Kivu harmonisation of deaths by health zone "added 11 deaths". 2 August: North Kivu's cumulative death count "advanced by 23 units although only 14 confirmed deaths were recorded in the 24 hours … the remaining nine being earlier deaths attached retrospectively", plus Katwa +6 cases/+14 deaths, Butembo −1 case/+2 deaths, and Haut-Uélé's cumulative deaths raised 30 → 34. Tshopo's fifth affected zone (Wanie-Rukula, case confirmed 29 July) sat outside the cumulative totals "pending harmonisation" for four reporting days before being integrated. Seventeen Ituri confirmed cases were unallocated to a health zone for weeks, and WHO retrospectively reallocated 77 previously unallocated cases and 10 deaths in an earlier period. INSP repeats in every report that "the fluctuations of an epidemic curve showing sustained transmission over weeks 26 to 31 must be interpreted with caution because of notification delays and the progressive consolidation of the data".
   → Modelled as a recurring **stochastic lump**: P = 0.22 per week, size lognormal (median 120 cases, log-sd 0.95 ⇒ 5–95% ≈ 25–570), death share U(0.45, 0.75); plus a death-only harmonisation with P = 0.15, lognormal median 10. This is a strictly one-sided upward push on the reported series and is a large part of the upper tail. Independent corroboration: `data/web_research/other_findings_summary.json` records Africa CDC (via Al Jazeera, 30 July) attributing a ~50% week-on-week jump in the death toll to "a backlog of cases and deaths that had not yet been confirmed or recorded".
3. **Missing reporting days.** No sitrep in the mirror for 2026-06-12, 06-26, 06-28, 07-16, **07-28 and 07-29** (INSP n°075/n°076). Multi-day gaps are spread evenly across the days they cover in the daily fit; Sunday cumulatives that fall in a gap (28 June) are linearly interpolated. The 28–30 July gap carried +245 cases and +100 deaths, of which 30 July alone was 73 new cases per Africa CDC brief 74, leaving 172 cases over 28–29 July.
4. **Laboratory throughput is now a binding constraint, and positivity is rising as sample volume falls.** Ituri: 290 samples documented with 67 positives (23.1%) on 1 August → **210 samples with 53 positives (25.2%)** on 2 August. North Kivu: 153 samples received (22 positive, 14.4%) → 132 samples (18 positive, 13.6%). Haut-Uélé received and analysed only 4 samples on 2 August and has **1 of 13** planned laboratories operational; Tshopo reported no specimen at all. Proximity laboratories at Rwampara, Fataki, Bambu-mine, Boga and Mambasa remain an unresolved ranked challenge with the stated impact of "long confirmation delays and undetected transmission".
   → Falling test volume with steady-to-rising positivity means part of the recent fall in confirmed counts is **reduced ascertainment, not reduced transmission**. This is why the central path is a shallow plateau-with-tilt rather than the sharp decline the last 7–10 days of data would imply on their own, and why the upper tail stays wide (suppressed confirmations resurface later as notifications or as harmonisation lumps).
5. **Right-truncation and active reporting suppression: the responder-pay dispute.** `data/web_research/effectiveness_summary.json` and `other_findings_summary.json`: Actualité.cd (29 July) reports bonus disbursement beginning; Journal de Kinshasa (3 August) reports the daily risk premium **halved from US$25 to US$12** at the Elikya, Rwampara and Lita sites; Radio Okapi and Journal de Kinshasa (both 3 August) report police dispersing protesting response workers at Mongbwalu general referral hospital with tear gas and warning shots over **three months of unpaid salaries**; AP (via ABC News, 3 August) reports many health workers leaving their posts over non-payment. Earlier strikes at the Elikya treatment centre (25 July) had already paralysed part of patient care. NBC News (3 August) and the World Socialist Web Site (3 August) report US aid cuts degrading supplies and laboratory capacity.
   → Modelled as a **suppression** event: P = 0.25 per week, multiplier U(0.50, 0.85) on that week's notifications, with 50% of the suppressed count recovered in the following week. This deepens the lower tail without moving the median much.
6. **Day-of-week effects are weak.** Over the last 35 days the notified-case multipliers are Mon 0.97, Tue 1.04, Wed 1.00, Thu 0.95, Fri 0.98, Sat 1.14, Sun 0.93. Sunday is only ~7% below average, so the low value on the anchor day (54 new cases, 2 August, a Sunday) is **not** mainly a weekend artefact — it is a genuine level signal, though a single-day one.

---

## 5. DRC — the growth read, with arithmetic

### 5.1 Sunday week-ending series, reported and backlog-adjusted

From `reasoning/2026-08-04_numbers-forecast-full_fit.py` (28 June interpolated):

| Week ending | Cum. cases | Cum. deaths | Reported new cases | Reported new deaths | **Organic** new cases | **Organic** new deaths | Organic ratio, cases | Organic ratio, deaths | Deaths/cases | Cum. CFR |
|---|---|---|---|---|---|---|---|---|---|---|
| 2026-06-21 | 1,048 | 267 | 240 | 75 | 240 | 75 | 0.93 | 0.82 | 0.31 | 25.5% |
| 2026-06-28\* | 1,304 | 380 | 256 | 112 | 256 | 112 | 1.06 | 1.50 | 0.44 | 29.1% |
| 2026-07-05 | 1,624 | 521 | 320 | 142 | 320 | 142 | 1.25 | 1.26 | 0.44 | 32.1% |
| 2026-07-12 | 1,963 | 719 | 339 | 198 | 339 | 198 | 1.06 | 1.40 | 0.58 | 36.6% |
| 2026-07-19 | 2,423 | 967 | 460 | 248 | 460 | 248 | 1.36 | 1.25 | 0.54 | 39.9% |
| 2026-07-26 | 3,262 | 1,437 | **839** | **470** | **567** | **296** | 1.23 | 1.19 | 0.52 | 44.1% |
| **2026-08-02 (anchor)** | **3,802** | **1,707** | **540** | **270** | **540** | **270** | **0.95** | **0.91** | 0.50 | **44.9%** |

\*interpolated (1,274 on 27 Jun, 1,333 on 29 Jun → 1,303.5; deaths 360 / 399 → 379.5).

**Read.** After the 22 July lump is removed, the organic weekly series is 320 → 339 → 460 → 567 → 540 for cases and 142 → 198 → 248 → 296 → 270 for deaths. The July acceleration (ratios up to 1.36) **stopped** in the week ending 2 August: cases 0.95, deaths 0.91. Both metrics turned in the same week, which is a more coherent signal than either alone.

### 5.2 Daily notified series, last 14 days (backlog removed, gaps spread)

50 (20 Jul), 63, **97**, 68, 102, 125, 62 | 98 (27 Jul), 81.7, 81.7, 81.7, 69, 74, **54** (2 Aug).

7-day rolling total peaked at **632 (≈90/day) in the window centred on 27 July** and had fallen to **540 (77/day)** by the anchor; the last four days average 67.5/day (≈472/week). This is a rolling-mean peak followed by a decline — but it is one week old and inside the observed noise (see §5.4).

### 5.3 Count-weighted log-linear fits of the daily notified rate

| Window to anchor | cases: r/week | weekly × | fitted level (cases/week) | deaths: r/week | weekly × | fitted level (deaths/week) |
|---|---|---|---|---|---|---|
| 7 d | −0.514 | 0.60 | 430 | +0.030 | 1.03 | 278 |
| 10 d | −0.431 | 0.65 | 439 | −0.100 | 0.91 | 266 |
| **14 d** | **−0.063** | **0.94** | **538** | **−0.065** | **0.94** | **273** |
| 21 d | +0.091 | 1.10 | 610 | +0.045 | 1.05 | 295 |
| 28 d | +0.137 | 1.15 | 635 | +0.069 | 1.07 | 299 |

The windows disagree sharply and the disagreement is the honest content of the data: the 28-day window still says +15%/week, the 14-day window says flat, the 7–10-day windows say a steep fall. The 7-day fit is dominated by a single peak day (98 on 27 July) and the anchor-day trough (54), and −51%/week is not a credible sustained rate for a 51-health-zone outbreak with the contact-tracing coverage described in §6. The 14-day window (flat, level 538/week) is the most defensible single read; the 21/28-day windows straddle the harmonisation-affected period.

### 5.4 Process noise

Week-on-week **organic** case ratios over the last eight weeks: 1.127, 0.930, 1.065, 1.254, 1.058, 1.357, 1.233, 0.952 → sd of log ratios **0.134**. Death ratios: 1.717, 0.824, 1.500, 1.258, 1.399, 1.253, 1.194, 0.912 → sd 0.245 (inflated by the early exponential phase; 0.20 used). Against sd 0.134, the latest ratio of 0.952 is only **0.4 sd below flat** — it is fully consistent with a plateau and does *not* on its own establish a turn.

### 5.5 Central projection

Damped log-linear (branching-process-style) weekly growth of the organic notification rate: λ_{w+1} = λ_w·e^{r_w}, r_{w+1} = φ·r_w — the growth rate decays geometrically toward zero, so a plateau stays a plateau and neither a decline nor a rebound is extrapolated indefinitely. Parameters (all with the fit output above as the justification):

- **λ₀ = 505 organic cases/week** at the anchor, lognormal log-sd 0.14. This sits between the 10-day level (439) and the 14-day level (538), i.e. it accepts part but not all of the very recent fall; the 21/28-day levels (610/635) sit inside the upper part of the distribution.
- **r₁ = −0.045/week** (×0.956), Normal sd 0.16, truncated [−0.50, +0.32]. Centre = a shallow downward tilt. The band covers the 14-day fit (−0.063), the 21-day fit (+0.091), the 28-day fit (+0.137, ~1.1 sd) and a decisive turn.
- **φ = 0.90/week**, Normal sd 0.16, truncated [0.50, 1.10] — a decline or a rebound persists for a few weeks rather than being damped away immediately, and φ > 1 (accelerating) is admitted in the tail.
- Process noise log-sd **0.134** per week (§5.4), plus the lump and suppression processes of §4.
- **No turning point is imposed.** The median path is a shallow plateau (weekly-new cases 472 → 471 → 459 → 446, i.e. −5.5% in total over four weeks), which is what one week of 0.95 plus a flat 14-day fit plus a falling-ascertainment caveat jointly support. Anything steeper would be reading a single week as a trend.

**Median reported weekly-new cases:** 472, 471, 459, 446. **Median reported cumulative cases:** 4,274 → 4,745 → 5,204 → **5,650** (1.49× the anchor by 30 August).

### 5.6 Deaths and the CFR

Deaths lag cases (median onset-to-death ~8 days, IQR 7–11, in laboratory-confirmed EVD; WHO gives ~10 days on average), so new deaths in week *w* are modelled as κ·(0.60·cases_w + 0.40·cases_{w−1}) plus the death share of any lump.

Marginal (organic) deaths per notified case, from the fit script:

| Trailing window | 14 d | 21 d | 28 d | 35 d | lagged (deaths last 14 d ÷ cases prior 14 d) |
|---|---|---|---|---|---|
| κ | 0.511 | 0.519 | 0.531 | 0.518 | 0.708 |

The lagged figure is inflated because cases were growing over that period; in a plateau the contemporaneous and lagged ratios converge, so the contemporaneous estimate is the right one. **κ ~ lognormal(median 0.50, log-sd 0.10), truncated [0.34, 0.72]** — the median sits at the low end of the measured 0.511–0.531 range because κ is fitted on a death series that already carries small routine retrospective attachments, which the lump process adds separately.

**Why κ ≈ 0.50 is so far above the historical BDBV case-fatality proportion, and why the band is asymmetric.** Historical Bundibugyo confirmed-case CFR is roughly 22–50% depending on denominator (2007 Uganda: 17 deaths among 43 acute-specimen-confirmed cases = **40%**; 2012 Isiro DRC: 36 confirmed / 21 probable / 5 suspect cases and 34 deaths overall, **22.2%** among all confirmed cases and **50.0%** among the 18 confirmed patients treated in the ETC). The current 44.9% sits at the top of that range because a large share of DRC cases are ascertained **only at death**: on 2 August **123 of 275 validated suspected cases (44.7%)** were community deaths, up sharply from ~30–34% through July; Al Jazeera (30 July) reports **63% of confirmed deaths over the preceding two weeks occurred outside treatment centres**; North Kivu's provincial CFR is **68.8%**, the highest in the country, including 209 community deaths. The lower truncation (0.34) represents convergence toward historical BDBV CFR if living-case detection improves; the upper (0.72) represents further deterioration.

**Median reported weekly-new deaths:** 258, 241, 238, 232. **Median reported cumulative deaths:** 1,965 → 2,206 → 2,444 → **2,676**.

**Implied CFR, path-consistent** (joint percentiles over simulated paths, not corner ratios):

| horizon | 5% | 25% | 50% | 75% | 95% |
|---|---|---|---|---|---|
| +1 | 43.9% | 45.2% | 46.1% | 47.1% | 48.7% |
| +2 | 43.7% | 45.5% | 46.7% | 48.0% | 50.1% |
| +3 | 43.7% | 45.8% | 47.2% | 48.7% | 51.2% |
| +4 | 43.8% | 46.1% | 47.7% | 49.3% | 52.1% |

The cumulative CFR rises from 44.9% to a median 47.7% over four weeks, extending the observed 39.9% → 44.1% → 44.9% path with a decelerating slope, and the whole 90% band (43.7–52.1%) stays inside a data-supported range. Median marginal deaths per case across the four blocks is 0.51–0.55, matching the fitted 0.511–0.531.

---

## 6. What moved the trend and the interval width (qualitative evidence)

**Pushing the reported curve down (and widening the lower tail):**
- Laboratory throughput falling with rising positivity (§4.4) — a hard ceiling on confirmations.
- Responder strikes, three months of unpaid salaries, the risk premium halved from US$25 to US$12, police dispersing protesters at Mongbwalu on 3 August, health workers leaving posts (§4.5).
- Ituri's alert volume fell to 531 on 2 August and INSP explicitly notes that "the recovery of the investigation rate rests on a reduced alert volume". Haut-Uélé presented no alert-management slide for two days; Tshopo transmitted no deck at all for 2 August, so the national alert total covered only **three of five** provinces.
- US aid reductions degrading supplies and laboratory capacity (NBC News, WSWS, both 3 August).

**Pushing it up (and widening the upper tail):**
- Retrospective harmonisation is recurrent and strictly one-sided upward (§4.2), and there is a very large reservoir to draw on: `data/web_research/other_findings_summary.json` records WHO estimating the true scale at **2–4× official figures** (STAT/AP, 22 July) and the WHO Director-General warning actual cases "could be more than double" government figures (Al Jazeera, 25 July).
- Control fundamentals are still failing. National contact follow-up was **79.2% (14,466 of 18,276)** on 2 August, below the 95% threshold and *down* 0.9 points; Kambala, Logo and Damas had **no contact listed at all** despite cumulative cases; North Kivu had 152 contacts lost to follow-up and 915 never seen. Against the expected denominator the coverage is far worse: Africa CDC's Director-General is reported as saying that of ~97,000 contacts that should have been traced only ~10,000 were identified and 8,500 actively followed, with **>70% of new cases and 60% of new deaths arising in communities** (Xinhua, 22 July), and AP reported ~80% of new cases coming from unknown transmission chains.
- Geographic extension has not stopped: **Lubero (North Kivu) newly affected 2 August**, raising affected health zones from 50 to 51 of 140. North Kivu is the fastest-growing province (366 → 378 → 400 → 414 cases over 30 July–2 August) at 68.8% CFR with bed occupancy at **131.9%** of 141 beds — "the most acute point of tension of the national system" — and only 2 of 11 CTEs and none of 36 transit centres built to standard.
- Falling community acceptance: a fresh resistance cluster in Butembo (31 July, a burial team forced to open a coffin, bodies handled on video) and Beni (1 August, residents opposing transfer of a suspected patient); safe-burial refusals persisting in Nia-Nia, Mandima, Bunia and Nyankunde; an attack on burial teams at the Muchanga bridge paralysing activities at Nyankunde; 76 security incidents against responders with ≥45 injured since 15 May (UN OCHA, 8 July).
- Capacity expansion could *raise* reported counts by improving detection: the country's largest ETC (100 beds) was due to be inaugurated in the week of 3 August, a transit centre opened at the Kigonze displacement site, the Isiro CTE started service on 2 August, and six RadiOne machines arrived for Haut-Uélé.

**No pharmaceutical turning point is available inside the horizon.** There is no licensed vaccine for Bundibugyo virus. `data/pharma-summaries/pharma_summary.json` records only research-scale activity: the WHO-sponsored PARTNERS trial (MBP134, remdesivir) launched 2 July and the ALIMA EBO-PEP trial (obeldesivir) launched 13–14 July, with a **cumulative 22 participants** followed up as of 1 August; the Oxford ChAdOx1-BDBV Phase I trial began in 50 healthy adults in the UK in July. None of this can bend a national curve within four weeks, so no treatment- or vaccine-driven decline is built into the central path.

**Mobility data (`data/raw/bdbv2026_mobility_data`)** is used for structure only, not temporal signal: the OSRM travel-time/road-distance matrices are a static March 2026 snapshot, the IOM DTM displacement matrices end 2025-12-22, the Flowminder relocation matrices cover 2026-03 → 2026-04, and the short-trip annexes are April–May snapshots (`README_bdbv2026_mobility_data.md`; manifest `checked_at` 2026-07-27). Its one direct quantitative use here is the Uganda re-importation hazard (§7).

---

## 7. Uganda

The chain is closed and the surveillance tail is clean: last confirmed case 2026-06-21, 0 active contacts, 821 of 831 contacts through 21-day follow-up, outbreak declared over 28 July 2026. The **median is therefore 0 new confirmed cases and 0 new confirmed deaths at every horizon**, and cumulative medians stay at 20 / 2.

The upside is a fresh importation from an active DRC epidemic across a highly permeable border. Quantified from the repo: `data/raw/bdbv2026_mobility_data/data/cross-border-movements/processed/cross_border__poe_passengers__static.csv` gives seven Uganda–DRC points of entry carrying **30,500 passenger-crossings into Uganda per week** (Kamango/Busunga 9,158; Mutwanga/Mpondwe 7,326; Mahagi/Goli 4,150; Aru/Vurra 3,964; Ariwara/Odramacaku 3,137; Boga/Ntoroko 1,846; Binza/Busanza 919; static means, source report 18 May 2026, `retrieved_on 2026-05-18`). Africa CDC's briefs 74–76 assess that the DRC health zones along or near the Ugandan border — **Mahagi, Aru and Ariwara** — "require sustained cross-border readiness even though Uganda's outbreak has been declared over"; Aru recorded a confirmed case on 22 July. On the DRC side, alert yield at the border remains minimal (four alerts nationally on 2 August, all in Ituri; **neither of the two validated live alerts was referred** to a treatment or transit centre), and Uganda's own screening totalled 5,465 travellers against those crossing volumes.

Model: P(≥1 newly confirmed case in Uganda) = **0.06 per week**; conditional cluster size geometric (continuation 0.55, mean 2.2); deaths per confirmed case 0.35 in a fresh cluster. Uganda's realized confirmed CFR was 2/20 = 10% under full institutional quarantine, which is why 0.35 is used as a pessimistic-but-plausible fresh-cluster value rather than the historical BDBV 22–50%. Cumulative P(any case) = 6%, 12%, 17%, 22% across the four horizons; cumulative P(any death) = 3%, 6%, 9%, 12%.

**Upper bounds.** For weekly-new cases the per-week hazard (6%) exceeds 5%, so the simulated 95th percentile is genuinely 1. For weekly-new deaths the per-week hazard is 3.3% and the raw 95th percentile is 0; a documented floor of median + 1 is applied so that a small-but-real hazard is not displayed as zero upside (`floor_upside()` in the model script). Cumulative case upper bounds are hazard-derived and widen (21, 22, 23, 23); cumulative death upper bounds stay at 3 across all four horizons because P(≥2 additional deaths in four weeks) ≈ 2.4% — below the 5% threshold. Uganda's intervals are therefore non-decreasing rather than strictly widening, which is the correct answer for a discrete near-zero process and is recorded here rather than manufactured.

**Where the data are too thin for a defensible forecast.** Uganda's `numerical_data_uganda_numerical_values.csv` has only two rows (2026-07-21 and 2026-07-28) and they are byte-identical apart from the date; the dashboard was "Updated 7 days ago" at capture. There is no post-declaration Ugandan surveillance series in the repo (no ongoing testing volumes, no border-screening time series), so the re-importation hazard is a judgement anchored on crossing volumes and on the single observed importation in ~11 weeks of a then-smaller DRC epidemic — not an estimate from Ugandan data. Treat the Uganda upper bounds as order-of-magnitude.

---

## 8. Results

`forecasts/numbers/2026-08-04_full.csv` — 32 rows, 16 per country.

**DRC (anchor 2026-08-02: 3,802 cases / 1,707 deaths)**

| metric | type | +1 (08-09) | +2 (08-16) | +3 (08-23) | +4 (08-30) |
|---|---|---|---|---|---|
| cases | new | **472** [377–582] (259–804) | **471** [355–620] (230–908) | **459** [325–638] (193–1,008) | **446** [298–657] (161–1,122) |
| cases | cumulative | **4,274** [4,179–4,384] (4,061–4,607) | **4,745** [4,563–4,967] (4,362–5,382) | **5,204** [4,912–5,566] (4,597–6,238) | **5,650** [5,232–6,184] (4,790–7,214) |
| deaths | new | **258** [211–319] (159–453) | **241** [184–317] (125–477) | **238** [172–329] (108–526) | **232** [159–339] (90–576) |
| deaths | cumulative | **1,965** [1,918–2,026] (1,866–2,160) | **2,206** [2,114–2,323] (2,012–2,552) | **2,444** [2,298–2,628] (2,141–2,978) | **2,676** [2,475–2,940] (2,249–3,453) |

**Uganda (anchor 2026-07-28: 20 cases / 2 deaths)**

| metric | type | +1 | +2 | +3 | +4 |
|---|---|---|---|---|---|
| cases | new | 0 [0–0] (0–1) | 0 [0–0] (0–1) | 0 [0–0] (0–1) | 0 [0–0] (0–1) |
| cases | cumulative | 20 [20–20] (20–21) | 20 [20–20] (20–22) | 20 [20–20] (20–23) | 20 [20–20] (20–23) |
| deaths | new | 0 [0–0] (0–1) | 0 [0–0] (0–1) | 0 [0–0] (0–1) | 0 [0–0] (0–1) |
| deaths | cumulative | 2 [2–2] (2–3) | 2 [2–2] (2–3) | 2 [2–2] (2–3) | 2 [2–2] (2–3) |

Median **[50% interval]** (90% interval).

**Scenario coverage of the DRC cumulative-case band** (a calibration audit, not additional forecasts):

| Scenario | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| Flat at the last observed 540/week | 4,342 in 50% | 4,882 in 50% | 5,422 in 50% | 5,962 in 50% |
| 14-day fit (flat, 538/week) | 4,340 in 50% | 4,878 in 50% | 5,416 in 50% | 5,954 in 50% |
| 21-day fit (+9.6%/week from 610) | 4,471 in 90% | 5,203 in 90% | 6,006 in 90% | 6,887 in 90% |
| 28-day fit (+14.7%/week from 635) | 4,530 in 90% | 5,366 in 90% | 6,324 **outside** | 7,423 **outside** |
| 10-day fit (−35%/week from 439) | 4,087 in 90% | 4,273 **outside** | 4,393 **outside** | 4,595 **outside** |

Deliberate: the two flat scenarios sit inside the 50% band, the 21-day growth fit sits inside the 90% band throughout, and only the two most extreme short-window extrapolations — neither of which is credible as a *sustained* four-week path — fall outside at longer horizons.

---

## 9. How the prior verified, and what changed

The 2026-07-28 run (anchor 2026-07-25, 3,200 / 1,405) forecast **898** new cases for the week to 2026-08-02 and cumulative **4,098** [3,996–4,220] (3,874–4,486). The outcome was **540** new and **3,802** cumulative — **below the prior's lo90 of 3,874** for cases (deaths: forecast 1,883, lo90 1,739; outcome 1,707, also below lo90). The prior extrapolated a weekly growth ratio of 1.246 from 21/28-day fits that were inflated by the 22 July harmonisation window and by a genuine mid-July acceleration that then stopped.

Three changes follow, and they are the substance of this run:
1. **Central growth reset from +25%/week to −4.5%/week** (damped), grounded in the organic weekly ratio of 0.95, the flat 14-day fit and the rolling-mean peak around 27 July.
2. **Lower tail widened materially.** The prior's 90% band on the cumulative increment at +1 was 674–1,286 new cases; this run's is 259–804. Being wrong on the downside once is a strong argument for not repeating a narrow, growth-centred band.
3. **Ascertainment direction reversed.** The prior treated diagnostic scale-up as pushing reported counts *up* (Ituri positivity 51.3% on 25 July, new laboratories opening) and deliberately did not discount growth for it. Sample volumes are now *falling* in both major provinces while positivity edges up, and the responder-pay dispute has escalated — so ascertainment is now a downward pressure on reported counts, with the suppressed signal expected to resurface as later notifications or harmonisation lumps rather than to disappear.

Unchanged from the prior: the confirmed-only basis, Sunday week-endings, the treatment of the 22 July lump (272 cases / 174 deaths), and the Uganda medians of zero. Uganda's status changed from "contained but not closed" to "declared over (28 July)", which lowered its per-week re-importation hazard only slightly (the DRC border zones remain affected) but removes any residual within-Uganda chain.

---

## 10. Sources

**In-repo (all outbreak figures trace here):**
- `data/processed/DRC_numerical_data_daily.csv` — DRC daily cumulative confirmed cases/deaths, 2026-05-14 → 2026-08-02 (73 sitrep days).
- `data/processed/DRC_numerical_data_daily_metadata.json` — provenance: `INRB-UMIE/BDBV2026-Data` raw CSVs (latest 2026-08-01: 3,748 / 1,657) and INSP SitRep n°080 fallback for 2026-08-02 (3,802 / 1,707), `https://insp.cd/sitrep-n080-mve-b_02-08-2026/`, PDF `https://insp.cd/wp-content/uploads/2026/08/SitRep_MVE_RDC_N_080_02-08-2026.pdf`.
- `data/processed/uganda/numerical_data_uganda_numerical_values.csv`, `numerical_data_uganda_cases.csv`, `numerical_data_uganda_metadata.json` — Uganda anchor 2026-07-28 (20 / 2), last new case 2026-06-21.
- `data/spread-summaries/spread_summary.json` — status and per-province/health-zone figures, report history to INSP data day 2026-08-02 (published 2026-08-03); Uganda declared over 28 July 2026; Lubero newly affected; the 20–25 July daily notification sequence including 97 new cases / 62 deaths on 22 July.
- `data/context-summaries/context_summary.json` — the 22 July harmonisation footnote; the 2 August retrospective reclassifications (Katwa, Butembo, Haut-Uélé); laboratory sample volumes and positivity; contact follow-up 79.2%; community-death share 44.7%; INSP's standing caution on notification delays and progressive consolidation.
- `data/npi-summaries/npi_summary.json` — alert management (1,265 alerts, 92.0% investigated, 275 validated), bed capacity and occupancy, safe-and-dignified-burial refusals and attacks, point-of-entry screening (253,043 travellers, 72.7% of points activated), decontamination.
- `data/pharma-summaries/pharma_summary.json` — no licensed BDBV vaccine; PARTNERS and EBO-PEP trials with 22 participants cumulative; CTE saturation (Nizi 278%, North Kivu 131.9%); Isiro CTE service start.
- `data/web_research/effectiveness_summary.json`, `other_findings_summary.json`, `acceptance_summary.json` — contact-tracing coverage against the expected denominator; deaths outside treatment centres (63%); WHO true-burden multiplier 2–4×; Africa CDC's backlog explanation for the death-toll jump; responder-pay dispute and premium halving; aid-cut effects; Butembo/Beni resistance cluster; Uganda's end-of-outbreak declaration and the dispute over its 42-day basis.
- `data/raw/bdbv2026_mobility_data/README_bdbv2026_mobility_data.md` and `data/cross-border-movements/processed/cross_border__poe_passengers__static.csv` — 7 Uganda–DRC PoEs, 4,357 mean daily / 30,500 mean weekly passengers; snapshot dates confirming the mobility layers carry no current temporal signal.
- `reasoning/2026-07-28_numbers-forecast-full.md`, `forecasts/all/numbers/2026-07-28_full.csv` — prior.

**Web (methods and epidemiological parameters only; no current-outbreak figures taken from the web). All accessed 2026-08-04.**
- WHO Ebola Response Team, *Ebola Virus Disease in West Africa — The First 9 Months of the Epidemic and Forward Projections*, NEJM 2014 — mean serial interval = mean generation time **15.3 ± 9.3 days** (gamma, mean 15, CV 0.66); mean incubation 11.4 days. Used to justify a **weekly** projection step (sub-generation-time) and a lagged death mapping rather than a same-week one. <https://www.nejm.org/doi/full/10.1056/NEJMoa1411100>
- Bah et al., *Clinical Presentation of Patients with Ebola Virus Disease in Conakry, Guinea*, NEJM 2014 — median time from symptom onset to death **8 days (IQR 7–11)** in laboratory-confirmed cases; WHO's fact sheet gives ~10 days on average. Used to set the death lag weights (0.60 current week / 0.40 previous week). <https://www.nejm.org/doi/full/10.1056/NEJMoa1411249>, <https://www.who.int/news-room/fact-sheets/detail/ebola-disease>
- MacNeil et al., *Proportion of Deaths and Clinical Features in Bundibugyo Ebola Virus Infection, Uganda*, Emerg Infect Dis 16(12), 2010 — **17 deaths among 43 acute-specimen-confirmed cases = 40%**, against 50–90% for earlier EHF outbreaks. Lower bound of the κ band. <https://wwwnc.cdc.gov/eid/article/16/12/10-0627_article>
- Kratz et al., *Ebola Virus Disease Outbreak in Isiro, Democratic Republic of the Congo, 2012*, PLOS One 2015 — 36 confirmed / 21 probable / 5 suspect cases, 34 deaths overall; **22.2%** CFR among all confirmed cases and **50.0%** among the 18 confirmed patients treated in the ETC. Historical BDBV range for the κ band. <https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0129333>
- Kelly et al., *Projections of epidemic transmission and estimation of vaccination impact during an ongoing Ebola virus disease outbreak in Northeastern Democratic Republic of Congo, as of Feb. 25, 2019*, PLOS Negl Trop Dis 2019 — real-time ensemble of a stochastic branching simulation (dispersion k = 0.3/0.5/0.7), a negative-binomial autoregression on new cases in the previous two and four weeks and their ratio, Theil-Sen regression and Gott's rule; **percentile prediction intervals** (2.5th/97.5th of simulated size) at 1/2/4/8-week horizons; "models consistently scored higher on shorter-term forecasts". This is the design template for the Monte-Carlo growth-plus-noise structure and the percentile-based intervals used here, and the basis for widening the bands with the horizon. <https://journals.plos.org/plosntds/article?id=10.1371/journal.pntd.0007512>

---

## 11. Self-check

Run by `2026-08-04_numbers-forecast-full_model.py` (prints `self-check: PASS`) and re-verified independently below:

- `lo90 ≤ lo50 ≤ median ≤ hi50 ≤ hi90` on all 32 rows; all values ≥ 0 and integer.
- 90% interval width non-decreasing with the horizon on every country × metric × type series (DRC cases new: 545 → 678 → 815 → 961; DRC cases cumulative: 546 → 1,020 → 1,641 → 2,424; DRC deaths new: 294 → 352 → 418 → 486; DRC deaths cumulative: 294 → 540 → 837 → 1,204). Uganda widths are constant at 1 for deaths and 1 → 2 → 3 → 3 for cumulative cases, for the reason given in §7.
- Cumulative ≥ anchor at every quantile shown, and `cumulative median = anchor + running sum of the weekly-new medians` exactly, for both countries and both metrics.
- Implied path-consistent cumulative CFR 43.7–52.1% (90%), median 46.1 → 47.7%, against an anchor of 44.9% and a fitted marginal ratio of 0.511–0.531.
- 16 rows per country; header exactly `forecast_date,anchor_date,days_from_anchor,country,metric,type,horizon,horizon_date,median,lo50,hi50,lo90,hi90`.
- Every outbreak figure traces to an in-repo file (§10); every imported method or parameter carries a URL.
