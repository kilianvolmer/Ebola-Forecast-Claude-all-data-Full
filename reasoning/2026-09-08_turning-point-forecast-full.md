# Turning-point / regime-change forecast — 2026 Bundibugyo virus disease outbreak (DR Congo; cross-border Uganda)

**forecast_date:** 2026-09-08 (Tuesday, run context)
**Output CSV:** `/home/user/Ebola-Forecast-Claude-all-data-Full/forecasts/turning_points/2026-09-08_full.csv` (80 rows = 2 countries × 2 metrics × 5 events × 4 horizons)

**Scripts (this run):**
- `/home/user/Ebola-Forecast-Claude-all-data-Full/reasoning/2026-09-08_turning-point-forecast-full_analysis.py` — series load and validation, weekly incidence, matched blocks, day-of-week decomposition and adjustment, log-linear *r* with CIs, Wallinga–Lipsitch Rt, renewal-equation (Cori) Rt, single-break change-point scan, rolling-7 totals, provincial and laboratory decomposition, community-vs-treatment-centre death split, horizon construction
- `/home/user/Ebola-Forecast-Claude-all-data-Full/reasoning/2026-09-08_turning-point-forecast-full_sim.py` — Monte-Carlo regime classifier (400 k paths, 14 sensitivity scenarios), with the innovation variance **solved** so the simulated reported series reproduces this series' own weekly log-ratio spread
- `/home/user/Ebola-Forecast-Claude-all-data-Full/reasoning/2026-09-08_turning-point-forecast-full_write_csv.py` — CSV emitter with the coherence self-check built in (prints `SELF-CHECK: PASS`)
- `/home/user/Ebola-Forecast-Claude-all-data-Full/reasoning/2026-09-08_turning-point-forecast-full_frame.json`, `…_sim.json` — machine-readable frame and simulation output

This forecast estimates **P(the shape of the curve changes)** — a regime classification. It is **not** a forecast of case or death counts, of geographic spillover, or of under-ascertainment.

---

## 0. Headline change from the 2026-09-01 prior: the decline did not hold, and the epicentre is moving

Last week's read was "a genuine, artifact-resistant peak (week ending 16 August) followed by two complete weeks of decline totalling −19.4%, but a decline that is decelerating and whose last eight days are internally flat — an established step down, not yet an established decline process". The single named way for that read to be wrong was that the flat eight days would resolve upward rather than downward. **They resolved upward.**

> **Weekly confirmed cases (week ending Sunday):** 579 (9 Aug) → **640 (16 Aug, peak)** → 563 (23 Aug) → 516 (30 Aug) → **≈568 (6 Sep, nowcast, +10.1%)**
> **Weekly confirmed deaths:** 304 → **367 (16 Aug, peak)** → 302 → 270 → **≈258 (6 Sep, nowcast, −4.4%)**

The 6 September week is a **nowcast, not a reported week**: the anchor is Saturday 5 September, so six of its seven days are observed (504 cases, 225 deaths) and the seventh is imputed from this series' own day-of-week profile (§3.2). Every other figure above is a complete observed seven-day week.

Four consequences, and they again change the structure of the forecast.

1. **The two-week decline has stopped and partially reversed.** Rolling-7 confirmed cases bottomed at **487 on 28 August** and have risen every reading since to **563 on 5 September (+15.6 %)**. The matched Mon–Sat block is **504 against 457 (ratio 1.103)**; the adjacent 6-day blocks are **504 against 444 (1.135)**; the 7-day block is **563 against 527 (1.068)**. The renewal-equation Rt for cases has gone **0.89 (w/e 29 Aug) → 0.99 (w/e 5 Sep)**.
2. **It is not a testing artifact — the artifact test points the other way.** Across the two adjacent 6-day laboratory blocks (25–30 Aug vs 31 Aug–5 Sep), national new-sample **positives rose 14.1 % (439 → 501) on 1.9 % *fewer* samples (2,896 → 2,841)**, so positivity rose **15.16 % → 17.63 %**. Rising positivity on falling throughput cannot be manufactured by scaled-up case-finding.
3. **The rise is entirely North Kivu, and Ituri is now flat.** Matched Mon–Sat provincial confirmations: **Ituri 317 → 310 (0.978)**, **North Kivu 100 → 164 (1.640)**, Haut-Uélé 35 → 27 (0.771). North Kivu laboratory positivity **9.27 % → 18.12 %** on **16.9 % fewer samples**; Ituri's was flat at 17.79 % → 17.33 % on 6.1 % more. Ituri's share of the day's new cases fell **74.6 % (30 Aug) → 59.8 % (5 Sep)** while North Kivu's rose to **37.8 %**. Kayna became the 61st affected health zone on 4 September — a North Kivu zone that had previously reported no case.
4. **Cases and deaths have decoupled, and the same handover is visible one step behind in the death series.** Confirmed deaths fell 4.4 % on the nowcast week while cases rose 10.1 %. The split explains it: **intra-treatment-centre deaths fell 31.6 % (79 → 54)** while **community post-mortem-swab deaths rose 12.5 % (152 → 171)**; and by province, Ituri's swab-confirmed deceased fell from 18.4 to 14.5 per day (−21 %) while **North Kivu's rose from 9.4 to 13.7 per day (+45 %)**.

**Consequence for the classification, and it is structural.** Last week `continued_trend` meant "the shallow decline persists" and `plateau` was the leading alternative. This week the anchor case regime is **a high shelf, flat with an upward tilt** — so `continued_trend` means "the shelf holds, oscillating and directionless", `reacceleration` (which was 0.14–0.19 last week) becomes the leading alternative, `peak_decline` means the 16 August peak still consolidates into a sustained fall, and `plateau` shrinks to the genuine residual: a level shift onto a *new* shelf, or an excursion that reverts. Because the anchor is itself near-flat, `plateau` and `continued_trend` are close neighbours this week, and §3.7 sets out exactly how they are separated. Deaths keep a declining anchor and therefore a different band structure.

---

## 1. Sources

### 1.1 In-repo outbreak figures — every outbreak number below traces to one of these

| File | What is taken from it | Currency |
|---|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | DRC national cumulative confirmed cases, confirmed deaths, recoveries, suspected cases in isolation, daily. 107 rows, 2026-05-14 → **2026-09-05**. Anchor **6,604 / 3,175 / 1,548 / 851** | anchor 3 days before `forecast_date` |
| `data/processed/DRC_numerical_data_daily_metadata.json` | Provenance: mirror of `github.com/INRB-UMIE/BDBV2026-Data`, files `insp_sitrep__national_cumulative_{confirmed_cases,confirmed_deaths,recovered_cases}__daily.csv`, each with `latest_date` 2026-09-05 and `downloaded_this_run: true` (values 6604 / 3175 / 1548) | this run |
| `data/spread-summaries/spread_summary.json` | INSP situation reports **N°095–N°114**: the day's new confirmed cases by province and health zone, the day's community-swab vs intra-CTE death split, cumulative provincial totals and CFR, affected-health-zone counts, per-location `status` and `last_confirmed_case_date`; WHO weekly external situation report 15 (data as of 23 Aug) | newest report 2026-09-06 (data day 5 Sep) |
| `data/npi-summaries/npi_summary.json` | Daily laboratory samples received/analysed and positives, split living vs deceased, by province, 25 Aug – 5 Sep; WHO laboratory-network capacity | newest 2026-09-06 |
| `data/context-summaries/context_summary.json` | Contact-follow-up rates and denominators, alert volumes and verification, point-of-entry functionality and completeness, unallocated-death block, post-mortem-swab refusals, isolation refusals, traveller volumes, INSP key messages | newest data day 2026-09-05 |
| `data/pharma-summaries/pharma_summary.json` | Bed capacity and occupancy by province, treatment-centre saturation, Ervebo vaccination totals and stockouts, post-exposure prophylaxis | newest 2026-09-06 |
| `data/web_research/{effectiveness,acceptance,other_findings,flexible}_summary.json` | Media and literature corroboration (RFI, Actualité.cd, Radio Okapi, Congo Quotidien), the revised US$1.3 bn 180-day plan, external model comparisons | newest 2026-09-08 |
| `data/processed/uganda/numerical_data_uganda_{cases,numerical_values}.csv`, `…_metadata.json` | Uganda MoH dashboard: daily confirmed cases 2026-05-15 → 2026-07-28; snapshot indicators; `dashboard_as_of_date` 2026-07-28, `dashboard_updated_relative` **"Updated 42 days ago"** | stale by design — see §2 |
| `data/raw/bdbv2026_mobility_data/data/cross-border-movements/processed/cross_border__poe_passengers__static.csv` | DRC→Uganda point-of-entry passenger volumes by DRC health zone (7 zones), `retrieved_on: 2026-05-18`, source report 18 May 2026 | static May snapshot |
| `data/raw/bdbv2026_mobility_data/README_bdbv2026_mobility_data.md`, `manifest.json` | Dataset descriptions, coverage and caveats; manifest `checked_at` 2026-07-27 | unchanged this run |
| `reasoning/2026-09-01_turning-point-forecast-full.md` | The prior round, used as a prior and as the source of the pre-25-August laboratory and death-split blocks quoted for comparison — **not copied** | — |

**Corroboration and precedence.** Where INSP and Africa CDC report the same reporting day they agree on every provincial figure used here (e.g. Africa CDC executive brief No.105 for 31 August; the 2–4 September laboratory tallies). WHO's weekly external situation report 15 is the more authoritative source for 21-day comparisons and is used as such; it is **not** mixed with the daily series — the weekly aggregation here is built only from INSP daily data. Telegram-relayed media items (RFI, aggregator channels) are used only as directional corroboration, never as a figure.

### 1.2 Series validation

- **Monotonicity.** No decrease in cumulative confirmed cases or deaths anywhere in the 107-row series.
- **Gaps.** Six single- or double-day gaps, all before 30 July (14→17 May, 11→13 Jun, 25→27 Jun, 27→29 Jun, 15→17 Jul, 27→30 Jul). Linear interpolation is applied for weekly aggregation only; **every day from 30 July to 5 September is present**, so the anchor month needs no repair.
- **Independent reconstruction of the anchor week.** Summing the INSP per-province new confirmations recorded in `spread_summary.json` for each of the 13 days 24 August – 5 September reproduces the CSV's daily increments **exactly, on every day** (script check `provincial-vs-CSV daily mismatches: none`). Summing the per-province laboratory positives in `npi_summary.json` for 31 August – 5 September gives 310 + 164 + 27 + 2 + 0 = **503** against the CSV's 504 — a one-case difference attributable to the Tshopo confirmation of 1 September being reported in the health-zone table rather than the laboratory table.
- **Right-truncation.** None in the observed days: INSP sitrep N°114 for the reporting day of 5 September was published on 6 September, two days before `forecast_date`. The **only** truncation is that the running week is 6/7 days long, which is handled explicitly by the day-of-week nowcast in §3.2 and never treated as a reported week.
- **Known contamination.** The rolling-7 maxima of 906 cases (28 Jul) and 488 deaths (27 Jul) are artefacts of the +369-case harmonisation dump of 22 July (`other_findings_summary[11]`). All peak-to-now comparisons below therefore use the **post-dump** maxima: rolling-7 cases **656 on 17 August**, rolling-7 deaths **367 on 16 August**.

### 1.3 Methods taken from the web (how to forecast — **no** current-outbreak figures taken from the web)

| Method / parameter | Value used | Source |
|---|---|---|
| EVD generation / serial interval, gamma | mean **15.3 d**, sd **9.3 d** | WHO Ebola Response Team, *NEJM* 2014;371:1481-95 — https://www.nejm.org/doi/full/10.1056/NEJMoa1411100 (searched and confirmed this run: "estimated mean (±SD) serial interval was 15.3±9.3 days, the same as the estimated mean generation time") |
| *r* → R conversion for a gamma GI, shape *a*, rate *b*: R = (1 + r/b)^a | sensitivity also run at GI 14/9 and 12/5.2 | Wallinga & Lipsitch, *Proc R Soc B* 2007;274:599-604 |
| Instantaneous (renewal-equation) Rt on sliding 7-day windows | τ = 7 d, gamma SI as above | Cori, Ferguson, Fraser & Cauchemez, *Am J Epidemiol* 2013;178:1505-12 — https://academic.oup.com/aje/article/178/9/1505/89262 |
| Change-point analysis to locate a regime break in a surveillance series | single-break piecewise log-linear fit, min segment 7 d, F(2, n−4) | Texier et al., *BMC Med Inform Decis Mak* 2016;16:38 — https://bmcmedinformdecismak.biomedcentral.com/articles/10.1186/s12911-016-0271-x |
| Multi-phase / "oscillating" behaviour of EVD epidemics in conflict settings — the reason the drift is a mixture and the reason a two-week decline is not yet a decline *phase* | 2018–20 DRC epidemic ran an incline phase, then two oscillating phases, then decline | Roosa et al., *J R Soc Interface* 2020;17:20200447 — https://royalsocietypublishing.org/rsif/article/17/169/20200447 |

**External model comparisons** (from `data/web_research/flexible_summary.json`, i.e. in-repo, with their own URLs):
- US CDC MMWR branching-process model, 11 June 2026: median **R0 = 2.51 (IQI 2.27–2.82)** — https://www.cdc.gov/mmwr/volumes/75/wr/mm7522e1.htm
- INRB BEAST coalescent phylodynamics on 139 genomes (2 May – 23 Jun): doubling time **11.7 d (95 % HPD 6.8–17.5)**, with possible deceleration by early June — https://virological.org/t/…/1045
- WHO stochastic SEIRD, *Lancet Infect Dis* 25 June 2026: 12-week cross-border importation probability **Uganda 94.2 %**, central scenario ~8,210 cases by September — https://doi.org/10.1016/S1473-3099(26)00320-8. Used in §4.2 as an **upper anchor** on Uganda's re-introduction hazard, and explicitly rejected as a working value: 0.942 over 12 weeks implies 0.211/week, under which 11 consecutive case-free weeks would have probability 0.789¹¹ = 0.077.
- Rolling-origin forecast-evaluation preprint, 30 July 2026: **21 days, not 28, is the longest routine operational horizon** supportable by this series' mature history — https://doi.org/10.64898/2026.07.28.26359159. This is why the +4 probabilities below are the widest and least confident.

---

## 2. Countries included / excluded

| Country | In-repo status | Decision |
|---|---|---|
| **DR Congo** | `spread_summary.json`: country-level **`active`**, last confirmed case **2026-09-05**; **61 of 151 health zones (40.4 %)** and 246 of 3,104 health areas across six provinces (Ituri 28/36, North Kivu **16/34**, Haut-Uélé 6/13, Tshopo 7/23, South Kivu 1/34, Bas-Uélé 3/11). One newly affected zone in the anchor week: **Kayna (North Kivu), 4 September** | **Included** |
| **Uganda** | `spread_summary.json`: country-level **`ended`**, last confirmed case **2026-06-21**; MoH declared the outbreak over 2026-07-28; WHO declared it over in the last week of August (ECDC CDTR wk 35 dates it 25 Aug; Euronews/AFP 27 Aug; Al Jazeera 26 and 28 Aug — `other_findings_summary[10]` logs the discrepancy as unresolved). The 42-day verification window closed without a missed chain | **Included, with an explicit caveat.** On a strict "not formally closed" reading Uganda would be **excluded** — it is closed by both the national MoH and WHO. It is retained because (i) the task names cross-border Uganda and six prior rounds carry it, preserving continuity of the scored series; (ii) the salient regime question — post-declaration **re-introduction** — is live, and WHO's second IHR Emergency Committee report ranks Uganda its **highest** re-introduction risk. Its probabilities are re-introduction probabilities, not epidemic-curve probabilities |
| **France** | `spread_summary.json`: **`ended`**, first/last case 2026-06-24 — single imported ALIMA physician, recovered and discharged, no secondary transmission | **Excluded** — single imported, recovered case, no transmission chain. Noted per the definition |
| **Germany** | `spread_summary.json`: `active` but with **no** first or last case date — a single humanitarian worker medically evacuated to the Frankfurt high-level isolation unit | **Excluded** — single evacuated case, no local chain. Noted per the definition |
| South Sudan, CAR, Rep. Congo, Kenya, Burundi, Rwanda, Angola, Tanzania, Ethiopia, Zambia | Priority preparedness countries; no confirmed cases | **Excluded** — at risk, not affected |

*(South Kivu is a DRC province, `status: ended`, last confirmed case 2026-05-29 — it is not a separate country row and does not affect the country list.)*

---

## 3. DR Congo — dynamics read

### 3.1 Frame and anchor

- `forecast_date` = **2026-09-08** (Tuesday).
- Horizons = the next four weekly reporting week-endings on/after `forecast_date`. **The reporting week ends Sunday**, verified against the newest reports: WHO's weekly external situation report 15 carries "data as of **23 August 2026**" (a Sunday) and frames its comparisons as the 21-day periods **13 July – 2 August** and **3 – 23 August** (both ending Sunday).

| horizon | horizon_date | weekday | DRC `days_from_anchor` (anchor 2026-09-05) | Uganda `days_from_anchor` (anchor 2026-07-28) |
|---|---|---|---|---|
| +1 | 2026-09-13 | Sunday | 8 | 47 |
| +2 | 2026-09-20 | Sunday | 15 | 54 |
| +3 | 2026-09-27 | Sunday | 22 | 61 |
| +4 | 2026-10-04 | Sunday | 29 | 68 |

Each horizon is a **point-in-time snapshot** — the regime at `horizon_date` versus the anchor trajectory, not a cumulative "emerged by +k". Probabilities are therefore **not** forced monotone in *k*.

| Country | anchor_date | Cumulative confirmed cases | Cumulative confirmed deaths | Source |
|---|---|---|---|---|
| **DRC** | **2026-09-05** | **6,604** | **3,175** | INSP situation report **N°114** for the reporting day of 5 September 2026 (published 6 Sep), recorded in `spread_summary.json` and mirrored in the processed CSV. CFR **48.1 %**; recoveries 1,548; 82 new confirmed cases (Ituri 49, North Kivu 31, Haut-Uélé 2) and 41 confirmed deaths of the day (32 community post-mortem swab, 9 intra-CTE); no newly affected health zone |
| **Uganda** | **2026-07-28** | **20** | **2** | Uganda MoH dashboard snapshot (`numerical_data_uganda_*.csv`, `dashboard_as_of_date` 2026-07-28, `"Updated 42 days ago"` — scraped this run, unchanged for six weeks) |

The DRC anchor is 3 days stale relative to `forecast_date`, so `days_from_anchor` at +1 is 8 rather than 5.

### 3.2 Weekly incidence (week ending Sunday) and the running-week nowcast

**Confirmed cases**

| week ending | cases | WoW | days |
|---|---|---|---|
| 2026-08-02 | 540 | — | 7 |
| 2026-08-09 | 579 | 1.072 | 7 |
| **2026-08-16** | **640** | **1.105** | 7 |
| 2026-08-23 | 563 | 0.880 | 7 |
| 2026-08-30 | 516 | 0.917 | 7 |
| **2026-09-06 (nowcast)** | **≈568** | **≈1.101** | **6 observed + 1 imputed** |

**Confirmed deaths**

| week ending | deaths | WoW | days |
|---|---|---|---|
| 2026-08-02 | 270 | — | 7 |
| 2026-08-09 | 304 | 1.126 | 7 |
| **2026-08-16** | **367** | **1.207** | 7 |
| 2026-08-23 | 302 | 0.823 | 7 |
| 2026-08-30 | 270 | 0.894 | 7 |
| **2026-09-06 (nowcast)** | **≈258** | **≈0.956** | **6 observed + 1 imputed** |

**How the nowcast is built.** Day-of-week factors estimated over the 56 days to the anchor (normalised to mean 1): cases Mon 0.865, Tue 0.968, **Wed 1.390**, Thu 0.905, Fri 1.045, Sat 1.043, **Sun 0.784**; deaths Mon 0.977, Tue 0.972, **Wed 1.459**, Thu 0.795, Fri 0.919, Sat 0.982, Sun 0.897. The observed Mon–Sat share of a week is therefore 6.216/7 for cases and 6.104/7 for deaths, so 504 × 7/6.216 = **567.6** and 225 × 7/6.104 = **258.0**. The naive 7/6 scale-up would give 588 and 262; the day-of-week correction is used because Sunday is this series' lowest reporting day.

Observed daily confirmations 31 Aug – 5 Sep: **86, 64, 92, 94, 86, 82** (sum 504). Deaths: **57, 32, 33, 23, 39, 41** (sum 225).

**Matched comparisons that avoid the imputation altogether:**

| comparison | cases | deaths |
|---|---|---|
| Mon–Sat 31 Aug–5 Sep vs Mon–Sat 24–29 Aug | 504 vs 457 → **1.103** | 225 vs 231 → **0.974** |
| adjacent 6-day blocks (31 Aug–5 Sep vs 25–30 Aug) | 504 vs 444 → **1.135** | 225 vs 235 → **0.957** |
| 7-day blocks ending 5 Sep vs 29 Aug | 563 vs 527 → **1.068** | 264 vs 269 → **0.981** |
| 14-day blocks | 1,090 vs 1,220 → **0.893** | 533 vs 682 → **0.782** |
| 21-day blocks | 1,659 vs 1,745 → **0.951** | 850 vs 920 → **0.924** |

Every case comparison at 6–7 days is **above 1**; every one at 14–21 days is **below 1**. That is the whole story of this anchor: a two-week decline with a one-week rebound on top of it.

**Rolling 7-day totals** (cases/deaths), 22 Aug → 5 Sep: 569/317, 563/302, 551/295, 505/268, 504/270, **488/267**, **487/256 (28 Aug, the trough)**, 527/269, 516/270, 530/292, 537/295, 548/286, 573/271, 577/272, 563/264. Cases are **−14.2 %** from the post-dump maximum (656 on 17 Aug) but **+15.6 %** off the 28 August trough; deaths are **−28.1 %** from theirs (367 on 16 Aug) and only **+3.1 %** off their own trough (256 on 28 Aug).

### 3.3 Growth rate, doubling/halving time, Rt

Log-linear regression of log(daily incidence) on time, day-of-week-adjusted series, all windows ending at the anchor (2026-09-05):

| metric | window | *r*/day | 95 % CI | Td / Th | Rt (15.3/9.3) | Rt (14/9) | Rt (12/5.2) |
|---|---|---|---|---|---|---|---|
| cases | 10 d | +0.0025 | −0.0327 … +0.0378 | 272 d doubling | 1.04 [0.58, 1.69] | 1.04 | 1.03 |
| cases | **14 d** | **+0.0088** | −0.0148 … +0.0324 | 78.5 d doubling | **1.14 [0.79, 1.58]** | 1.13 | 1.11 |
| cases | 21 d | −0.0031 | −0.0180 … +0.0118 | 225 d halving | 0.95 [0.75, 1.19] | 0.96 | 0.96 |
| cases | **28 d** | **−0.0075** | −0.0174 … +0.0023 | 92.2 d halving | **0.89 [0.76, 1.04]** | 0.90 | 0.91 |
| cases | 35 d | −0.0023 | −0.0094 … +0.0048 | 300 d halving | 0.97 | 0.97 | 0.97 |
| cases | 42 d | −0.0009 | −0.0063 … +0.0045 | flat | 0.99 | 0.99 | 0.99 |
| deaths | 14 d | −0.0028 | −0.0378 … +0.0322 | 251 d halving | 0.96 [0.52, 1.57] | 0.96 | 0.97 |
| deaths | 21 d | −0.0140 | −0.0328 … +0.0049 | 49.6 d halving | 0.80 [0.57, 1.08] | 0.82 | 0.84 |
| deaths | **28 d** | **−0.0161** | **−0.0278 … −0.0045** | 42.9 d halving | **0.77 [0.63, 0.93]** | 0.79 | 0.82 |
| deaths | **35 d** | **−0.0090** | **−0.0176 … −0.0004** | 77.1 d halving | **0.87 [0.75, 0.99]** | 0.88 | 0.90 |
| deaths | 42 d | −0.0019 | −0.0087 … +0.0050 | 374 d halving | 0.97 | 0.97 | 0.98 |

**The sign flip against last week is the point.** Last week the 21-day case *r* was −0.0144/day with a CI excluding zero; this week it is **−0.0031/day with a CI straddling zero**, and the 14-day rate has turned **positive (+0.0088/day, Rt 1.14)**. For deaths the picture is the opposite and unchanged: the 28-day and 35-day CIs still **exclude zero on the downside**.

**Renewal-equation Rt** (Cori 2013, 7-day windows, day-of-week-adjusted, gamma GI 15.3/9.3):

| window ending | Rt cases | Rt deaths |
|---|---|---|
| 2026-08-01 | 1.11 | 0.96 |
| 2026-08-08 | 0.97 | 1.05 |
| 2026-08-15 | 1.13 | 1.20 |
| 2026-08-22 | 0.97 | 1.01 |
| 2026-08-29 | **0.89** | **0.84** |
| **2026-09-05** | **0.99** | **0.87** |

**Reading.** The case Rt fell below 1 for two weeks and has come **back to 1.00**; the death Rt is still **0.87** and has not. Block-based Rt tells the same story with more resolution: cases 7-day **1.15**, 14-day 0.88, 21-day 0.96; deaths 7-day 0.96, 14-day **0.75**, 21-day 0.94.

**Trajectory of the Rt proxy across seven rounds:** ~1.5–2.1 (2026-07-28) → 1.07–1.38 (08-04) → 1.05–1.27 (08-11) → 1.21–1.50 (08-18) → 1.06–1.07 (08-25) → 0.79–0.88 (09-01) → **0.95–1.14 on 14–21 d, 0.99 on the renewal estimator (09-08)**.

### 3.4 Change-point scan (Texier et al. 2016)

Single-break piecewise log-linear fit of log(daily incidence) on the day-of-week-adjusted series, minimum segment 7 days, all windows ending 2026-09-05:

| metric | window | single *r* | best break | *r* before | *r* after | F(2, n−4) |
|---|---|---|---|---|---|---|
| cases | 21 d | −0.0031 | **2026-08-27** | −0.0456 | **+0.0025** | 3.21 |
| cases | 28 d | −0.0075 | 2026-08-19 | +0.0087 | **+0.0102** | 3.19 |
| cases | 35 d | −0.0023 | 2026-08-19 | +0.0189 | **+0.0102** | 4.36 |
| cases | 42 d | −0.0009 | 2026-08-19 | +0.0108 | **+0.0102** | 3.63 |
| cases | 49 d | −0.0033 | 2026-07-26 | +0.0611 | −0.0009 | 1.56 |
| deaths | 21 d | −0.0140 | 2026-08-27 | −0.0541 | −0.0381 | 2.39 |
| deaths | 28 d | −0.0161 | 2026-08-27 | −0.0317 | −0.0381 | 1.89 |
| deaths | 35 d | −0.0090 | 2026-08-09 | −0.0470 | −0.0161 | 1.94 |
| deaths | 42 d | −0.0019 | 2026-08-19 | +0.0188 | −0.0046 | 4.69 |

**What this says, precisely.** On the 28-, 35- and 42-day case windows the best break sits at **19 August** and **both segments have positive slopes** while the single-line fit is negative — the arithmetic signature of a **level step down** around 19–22 August inside an otherwise **rising** series, not of a downward trend. On the 21-day window the break moves to **27 August**, with the segment before it falling steeply (−0.0456/day) and the segment after it flat-to-rising (+0.0025/day): the decline is now firmly dated to the fortnight 17–27 August and is over. Last week's scan put the break at 21–22 August with a positive post-break slope and the reasoning called it "an established step, not an established decline process". Nine more days of data have confirmed exactly that. **F is 3.2–4.4 against ≈3.2–3.5 for p ≈ 0.05 — marginal, so the break is suggestive, not established.**

The death scan differs and matters: on 21 and 28 days the post-break slope is **−0.0381/day**, i.e. the death series is still falling after its break.

### 3.5 Confounder / reporting-artifact assessment

**The single most important artifact question this week: is the case rebound real, or is it the unwind of last week's provincial under-reporting?** Last week's reasoning explicitly predicted such an unwind ("the strike-shut Haut-Uélé points of control and the non-reporting provinces will most likely unwind, mechanically lifting a future week"). Four tests, and three of them say the rebound is real.

| test | result | verdict |
|---|---|---|
| **Laboratory yield** (adjacent 6-day blocks 25–30 Aug vs 31 Aug–5 Sep) | national positives **439 → 501 (+14.1 %)** on samples **2,896 → 2,841 (−1.9 %)**; positivity **15.16 % → 17.63 %** | **Real.** More positives on fewer tests cannot be produced by scaling up case-finding |
| **North Kivu specifically** | positives **101 → 164 (+62.4 %)** on samples **1,089 → 905 (−16.9 %)**; positivity **9.27 % → 18.12 %** | **Real, and the province is under-testing relative to its transmission** |
| **Ituri specifically** | positives **300 → 310 (+3.3 %)** on samples **1,686 → 1,789 (+6.1 %)**; positivity **17.79 % → 17.33 %** | **Ituri is genuinely flat**, on slightly more testing |
| **Surveillance effort** | national alerts recorded 1,628–2,610/day (prev. week 1,539–2,445); contacts to follow 20,711–25,500 (prev. 21,959–28,372); contact follow-up 85.7–88.5 % (prev. ~84 %); suspected cases in isolation 738–869 (prev. 619–896); 100 % of validated suspected cases investigated on every day | **Flat to slightly weaker denominators.** If anything the rise is understated |

**But last week's North Kivu block was anomalously low, and part of the jump is that unwinding.** North Kivu positivity ran 7.0 % (27 Aug), 6.5 % (28 Aug) and **4.0 % (30 Aug)** — implausible against a province simultaneously reporting 128 % bed occupancy. Africa CDC had already logged "a backlog of unanalysed samples at the North Kivu laboratory and delayed diagnosis" as a standing challenge. So the honest statement is: **North Kivu's true weekly growth is not the +64 % of the matched block; the artifact-resistant estimate is nearer +10 to +25 %/week**, which is what WHO's independent 21-day comparison (Nord-Kivu confirmed cases **+32.5 %** between 13 Jul–2 Aug and 3–23 Aug, ≈ +10 %/week) and the three-block sequence 121 (17–23 Aug) → 108 (24–30 Aug) → ≈190 (nowcast week) support. The provincial arithmetic then gives a national weekly ratio of roughly 0.61 × 1.00 (Ituri) + 0.33 × 1.10–1.20 (North Kivu) + 0.05 × 0.85 (Haut-Uélé) ≈ **1.01–1.04**, against the 1.10 nowcast — i.e. **the nowcast week is probably 5–8 % hot, and the underlying trajectory is flat-to-slightly-rising rather than rising at 10 %/week.** That judgement is what keeps `reacceleration` at +1 below the raw simulation output in §3.8.

**Artifact risks still live, and their direction.**

- **Upward (the rise is overstated).** The North Kivu laboratory unwind above. Harmonisation dumps are a demonstrated hazard (+369 on 22 July). Point-of-entry reporting is erratic: only **31.8 % of strategic points of entry and control were functional nationally on 5 September (9.1 % in Ituri, 55.0 % in Haut-Uélé)**, five Haut-Uélé crossings transmitted nothing for want of connectivity, Bas-Uélé published no completeness indicator and only 18 of Tshopo's 30 planned control points were activated; South Kivu transmitted no alert data at all on 1, 3 and 5 September. Daily alert volume swung **2,445 → 1,705 → 2,610 → 1,792 → 2,144 → 1,628** (−30 %, +53 %, −31 %, +20 %, −24 %), and INSP itself called for "a verification of the completeness and of the temporal scope of the reporting".
- **Downward (the rise is understated).** North Kivu's CFR is **65.9 %**, by far the highest of the affected provinces, and **50 % of its confirmations in the anchor week were made on deceased people** — the province is finding half its cases only at death, so its reported curve is a floor. Ituri's living share rose from 65.4 % to 71.9 %, so the epicentre is detecting earlier, but the periphery is not. Community resistance blocked ring-opening around Tshopo's 20th, 21st and 22nd confirmed cases (resistance in one, no usable address in two). Ituri recorded **2,581 refusals of screening and 2,998 refusals of handwashing at its crossings on 5 September**, explicitly attributed by INSP to rumours that the water is poisoned and the thermal scanners harmful.

**The death series carries its own, larger caution.** Confirmed deaths are supply-limited by post-mortem swab access, which swung violently within the anchor week: bodies left unswabbed in Ituri for community resistance ran **42 (1 Sep) → 11 → 9 → 7 (4 Sep) → 30 (5 Sep)**; on 5 September the safe-burial pillar recorded 104 death alerts, performed 71 safe and dignified burials and swabbed only 56 bodies. A further **366 confirmed deaths in Ituri remain "to be allocated" by health zone** as of 5 September (354 on 3 Sep, 361 on 4 Sep) — a growing block that a future harmonisation could redistribute. WHO's own caution on the 23 August data applies verbatim to this week in mirror image: where fatal infections are more consistently ascertained than non-fatal ones, a change in reported cases without a corresponding change in deaths "may reflect differences in case ascertainment, reporting delays or the lag between case detection and death rather than a true" change in transmission.

**Composition shift, and why it does not explain away the divergence.** Cases up 10 % with deaths down 4 % is partly a detection-composition effect: Ituri's living share of confirmations rose **65.4 % (174 of 266, 26–30 Aug — the 5 days in that block for which INSP published the living/deceased split) → 71.9 % (223 of 310, 31 Aug – 5 Sep)**, so more infections are being caught alive rather than only at post-mortem swab, which mechanically lifts cases and depresses confirmed deaths. But composition alone cannot raise *total* laboratory positives by 14 % on 2 % fewer samples. Both things are true: detection improved **and** transmission rose.

### 3.6 Balance of forces

**Upward (toward `reacceleration`, and toward `plateau` at a higher level)**

- **North Kivu is accelerating on every independent measure**: matched-block confirmations +64 % (artifact-corrected +10–25 %/week), positivity 9.27 % → 18.12 % on 17 % fewer samples, WHO's 21-day comparison +32.5 % with deaths +15.1 %, Katwa 115 → 162 cases and Beni 34 → 53 between WHO's two 21-day windows, and the province's share of daily national confirmations at **37.8 %** on 5 September against 12.9 % in mid-July. It crossed **1,000 cumulative confirmed cases** on 5 September.
- **The geography is the 2018–20 epidemic's worst geography.** Confirmations in the anchor week were spread across Butembo, Beni, Katwa, Kyondo, Masereka, Biena, Manguredjipa, Mabalako, Lubero, Musienene, Vuhovi, Oicha, Kalunguta and the newly affected **Kayna** — the Beni–Butembo–Katwa corridor. `effectiveness_summary[47]` records an aggregator channel (6 Sep) reporting Kayna as "an area previously considered cleared" and US CDC assessments placing containment below the response's targets; RFI's channel (4 Sep) put North Kivu at ≈+16 % between 30 August and 4 September and (8 Sep) described a **shift in the epidemic's centre of gravity away from Ituri**. Independent corroboration of the in-repo arithmetic.
- **North Kivu's control system is failing at the margin.** CTE/CT occupancy **107.7 % (4 Sep) and 115.0 % (5 Sep)** on 220 beds with 253 patients and **51.7 % of them cared for in non-standardised facilities**; the population threatened to burn the treatment centre under construction at **Katwa** (4 Sep) and the **Ndindi morgue at Beni** after a confirmed body was removed (5 Sep); the population came into contact with a confirmed body at the **Rwahwa cemetery, Katwa** (5 Sep) with security alerted late — a classic amplification route; a confirmed patient absconded at Katwa and a confirmed case of Lubero refused the transit centre (4 Sep); a health team was assaulted at Kalunguta (3 Sep). Contact follow-up 83.5 %, below the 85 % threshold.
- **Contact identification, not follow-up, remains the binding gap.** Africa CDC repeats on the 31 August data that contact listing and the contacts-per-case ratio "remain lower than expected even though the published follow-up rate improved to 88.0 %"; its earlier arithmetic put true contact-tracing coverage at 12–27 % of the expected level against ~8 contacts listed per case versus a target of 40–60.
- **The 1 September school reopening is now inside the window.** Schools reopened in the affected provinces; school-based interventions began in North Kivu's hotspot zones on 3 September; teachers at Mambasa were demanding suspension by 7 September. With an ~8.5-day incubation plus a detection lag, any mixing effect lands at **+2 to +4**.
- **Movement is undiminished**: 252,527–267,016 travellers recorded daily at points of entry and control across the affected provinces, ~90,000/day of them in North Kivu.
- **Peripheral ignition continues.** Four newly affected health zones in a fortnight (Ganga 24 Aug, Biena and Manguredjipa 26 Aug, Kayna 4 Sep), all in provinces with the weakest control indicators (Bas-Uélé contact follow-up 70.4 %, no standards-compliant CTE and no ambulance; Haut-Uélé 70.1 %, 10 of 24 health areas mapped as resistance zones).

**Downward (toward `continued_trend` and `peak_decline`)**

- **Ituri — 80.6 % of cumulative cases and still ~60 % of new ones — is flat and its biggest engines are decaying.** WHO's 21-day comparison has Ituri **−13.4 %** with Mongbwalu 223 → 50, Nizi 292 → 210, Lita 96 → 56, Bunia 411 → 384 and Rwampara 271 → 258; Radio Okapi (5 Sep) reports **Rwampara — one of the earliest epicentres — recording no new cases in the preceding weeks**, attributed locally to community mobilisation. Ituri's positivity is flat at 17.3 % on rising throughput and its living share of confirmations is up. Four Ituri zones reported no confirmed case during 3–23 August.
- **The death series has not turned.** 28-day *r* −0.0161/day with a CI excluding zero, renewal Rt 0.87, intra-CTE deaths −31.6 %, deaths −28.1 % from the 16 August peak. Falling treatment-centre deaths on flat Ituri bed occupancy (50.6 % of 978 beds) is what a receding, better-managed epidemic looks like.
- **Response capacity is at its outbreak maximum and still growing**: ~1,376 installed beds across five provinces (Ituri 978, North Kivu 220, Haut-Uélé 128, Tshopo 25, South Kivu 25), 22 active laboratories with 42 point-of-care PCR and nine RT-PCR platforms and capacity above 3,036 samples/day against ~470 used; Matanda (Butembo) CTE and Musienene CT under construction, Nizi/Bambu/Lita extensions under way, a high-capacity CTE and three isolation sites under construction in Kisangani.
- **A revised, costed national plan landed inside the anchor week**: a **180-day, US$1.3 bn multisectoral response plan** launched in Kinshasa on 4 September with WHO, Africa CDC and the UN system, explicitly justified by the fact that most deaths occur in communities among people never identified as contacts. Heavily discounted here — it is a plan and an appeal, with no disbursement reported, and any operational effect lands at +4 at the earliest.
- **Ervebo vaccination is real but irrelevant to this curve for now**: 1,834 people vaccinated cumulatively by 3 September (1,375 Tshopo, 459 Bas-Uélé), 500 at Buta by 5 September — and then a **stockout at Buta that temporarily suspended vaccination**, with no mobility for advanced-strategy teams and no micro-plans in Bas-Uélé's six priority zones. The campaign is confined to **Tshopo and Bas-Uélé**, i.e. the low-incidence periphery, **not Ituri or North Kivu**, and Ervebo's protection against *Bundibugyo* virus is unestablished. No effect on the national curve within four weeks.
- **Sixteen weeks elapsed.** Four months of sustained transmission in Bunia, Rwampara, Mongbwalu and Nizi implies some local depletion and behaviour change, which is what the Ituri zone-level declines look like.
- **Roosa et al. (2020)**: once the 2018–20 DRC epidemic entered a genuine decline phase it ran roughly nine weeks. If Ituri is in one, it has further to run.

### 3.7 Operational definition of the four regimes at this anchor

The anchor regime for **cases** is **g₀ = 0.99/week (ln = −0.010; *r* ≈ −0.0014/day; Rt ≈ 0.98): a high shelf, essentially flat, with the mid-August decline spent and a one-week upward tilt on top.** g₀ is taken as a log-linear fit to the last three weekly points (563, 516, 568 → 1.005/week) and the last four (640, 563, 516, 568 → 0.957/week), split; it deliberately does **not** extrapolate the +10 % nowcast week, for the artifact reason in §3.5.

The anchor regime for **deaths** is **g₀ = 0.93/week (ln = −0.073; *r* ≈ −0.0104/day; Rt ≈ 0.86): a decline that is clearly decelerating** — the three observed weekly ratios are 0.823, 0.894, 0.956.

Classification is on the **two-week centred weekly growth at the horizon endpoint**, ĝ_k = exp(½(ln I_{k+1} − ln I_{k−1})), together with the level departure from the counterfactual continuation of g₀, Δ_k = ln I_k − ln I_0 − k·ln g₀. A substantial change must **persist into the following week** (the simulation runs to +6 so the +4 classification can test +5 and +6) or must already have moved the level far off the counterfactual — which is exactly what makes paths that rise then fall back, or fall then recover, net to `plateau`, as the task requires.

| regime (cases) | operational threshold | implied *r*, Rt (GI 15.3/9.3) | meaning at this anchor |
|---|---|---|---|
| `continued_trend` | 0.92 ≤ ĝ ≤ 1.06 **and** \|Δ\| ≤ 0.22 | *r* ∈ −0.012 … +0.008/d; Rt ≈ 0.84–1.13 | the high shelf holds — oscillating, directionless, ~520–600 confirmed cases/week |
| `reacceleration` | ĝ > 1.08 with growth persisting into the next week, **or** Δ > +0.30 with ĝ ≥ 1.00 | *r* ≥ +0.011/d; Rt ≥ ~1.19 | growth resumes markedly — the North Kivu branch takes the national curve up |
| `peak_decline` | ĝ < 0.91 with the decline persisting, **or** Δ < −0.30 with ĝ ≤ 0.98 | *r* ≤ −0.013/d; Rt ≤ ~0.82 | the 16 August peak consolidates into a clear, sustained fall |
| `plateau` | everything else | — | the curve levels off at a level **materially different from** the continued-trend counterfactual — a step onto a new (usually higher) shelf, or an excursion that reverts |

Death bands are widened to that series' own volatility (weekly log-ratio sd 0.160 against 0.109 for cases, a ratio of 1.47): `reacceleration` ĝ > 1.11 or Δ > +0.40; `peak_decline` ĝ < 0.88 sustained or Δ < −0.40; `continued_trend` 0.89 ≤ ĝ ≤ 1.08 and \|Δ\| ≤ 0.28; `plateau` otherwise.

**A note on `plateau` this week, stated plainly.** Because the case anchor is *already* near-flat, "incidence has levelled off relative to now" is close to the status quo, so `plateau` and `continued_trend` are neighbours and `plateau` is necessarily a narrower bucket than it was last week (when the anchor was a decline and "the decline stalls" was a large, distinct event). What survives in `plateau` is the genuine and quite likely mechanism: **North Kivu adds 50–80 confirmed cases a week, the national curve steps up onto a new shelf around 600–650, and then goes flat** — a real change in the curve's shape that is neither continuation nor sustained growth. Readers who prefer a single "the curve is not going to keep doing what it is doing now" number should read `any_substantial_change`, which is invariant to where exactly the plateau/continued boundary is drawn (the two band-width sensitivities in §3.8 move `plateau` by ±0.15 while moving nothing else).

### 3.8 Quantitative anchoring (simulation) and the judgement adjustments applied

`2026-09-08_turning-point-forecast-full_sim.py`, 400,000 paths.

**Drift.** Weekly log-growth of the underlying transmission path is AR(1) (φ = 0.35) around a drift δ drawn from a **three-state mixture** encoding the branches actually in play:

| state | p | δ (per week) | epidemiology |
|---|---|---|---|
| Ituri-led control reasserts, North Kivu contained | 0.22 | N(−0.090, 0.050) | the Ituri zone-level declines continue and the response absorbs North Kivu |
| handover shelf | 0.45 | N(+0.005, 0.050) | Ituri flat, North Kivu grows, the two roughly offset |
| North Kivu becomes a second epicentre | 0.33 | N(+0.095, 0.050) | the Beni–Butembo–Katwa corridor runs as it did in 2018–19 |

Unconditional mean δ = **+0.0138/week**, consistent with the artifact-corrected provincial arithmetic in §3.5 (national ratio ≈ 1.01–1.04) and deliberately below the +10 % nowcast week.

**Artifact hazards**, sized from documented events in this series but damped to the last six weeks' behaviour (next-day publication, no dump): harmonisation/backfill 7 %/week at +0.10 log; provincial suppression 10 %/week at −0.07 log with 65 % unwinding the next week — the mechanism that generates excursion-and-return `plateau` paths; new-focus ignition 10 %/week at +0.07 log persistent (four such events in a fortnight). Death-specific: retrospective attachment 9 % at +0.07 (the 366 unallocated deaths); swab-access suppression 14 % at −0.08 with 60 % unwind (42 → 7 → 30 unswabbed bodies within the anchor week).

**Variance budget — solved, not assumed.** The innovation sd is calibrated by fixed-point iteration so the simulated *reported* series reproduces this series' weekly log-ratio spread. Targets: **0.130 for cases, 0.175 for deaths** — a little above the six clean weeks w/e 2 Aug – 6 Sep, whose five weekly log-ratios have sd **0.109 for cases and 0.160 for deaths** (the sixth week is the nowcast) — to leave room for artifact weeks that have not occurred lately, and far below the spread over the nine weeks that include the 22 July harmonisation dump (0.288). Solution: σ = 0.0834, σ_d = 0.0964, giving realised sd **0.131 / 0.173**. (The first, uncalibrated run of this model produced 0.163 for cases — 50 % too noisy — and inflated `reacceleration` at +1 from 0.34 to 0.40; the calibration matters.)

**Deaths** are a lagged convolution of the artifact-free transmission path (weights **0.55/0.30/0.15** at 1/2/3-week lags — a *compressed* lag, because ~75 % of confirmed deaths are community post-mortem swabs, i.e. the death *is* the detection event) plus a term carrying the current deaths-fall-faster-than-cases gap (−0.062/week) decaying with a 3-week half-life. This enforces the case-to-death lag structurally, which is why the simulated death change probabilities come out below the case ones at every horizon with no hand correction.

**Base run:**

| | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| cases: continued / plateau / peak / reacc | 0.457 / 0.119 / 0.080 / 0.344 | 0.388 / 0.139 / 0.127 / 0.345 | 0.304 / 0.157 / 0.159 / 0.380 | 0.244 / 0.168 / 0.179 / 0.410 |
| cases: any_substantial_change | **0.543** | **0.612** | **0.696** | **0.756** |
| deaths: continued / plateau / peak / reacc | 0.735 / 0.108 / 0.110 / 0.047 | 0.538 / 0.180 / 0.148 / 0.134 | 0.415 / 0.217 / 0.164 / 0.204 | 0.323 / 0.235 / 0.169 / 0.273 |
| deaths: any_substantial_change | **0.265** | **0.462** | **0.585** | **0.677** |

**Sensitivity envelope (`any_substantial_change`, +1..+4):**

| scenario | cases | deaths |
|---|---|---|
| **base** | **0.54 0.61 0.70 0.76** | **0.27 0.46 0.58 0.68** |
| no reacceleration state (mass to shelf) | 0.46 0.53 0.62 0.69 | 0.26 0.42 0.52 0.60 |
| reacceleration state likely (p = 0.50) | 0.59 0.65 0.73 0.79 | 0.26 0.47 0.61 0.71 |
| control state likely (p = 0.40) | 0.50 0.58 0.67 0.74 | 0.29 0.46 0.57 0.65 |
| single drift 0.00 / +0.03 / −0.03 | 0.50 0.57 0.66 0.72 / 0.56 0.62 0.70 0.75 / 0.46 0.55 0.64 0.71 | 0.26 0.44 0.55 0.64 / … / 0.29 0.44 0.54 0.62 |
| artifacts off | 0.51 0.57 0.66 0.73 | 0.25 0.44 0.57 0.66 |
| quieter / noisier weeks (σ ×0.7 / ×1.35) | 0.50 0.55 0.63 0.70 / 0.59 0.68 0.76 0.81 | 0.16 0.35 0.49 0.61 / 0.40 0.58 0.68 0.75 |
| stronger / weaker persistence (φ 0.55 / 0.15) | 0.57 0.63 0.72 0.78 / 0.54 0.60 0.68 0.74 | 0.25 0.47 0.60 0.70 / 0.29 0.46 0.57 0.66 |
| tighter / looser continued band | 0.67 0.74 0.81 0.85 / 0.45 0.50 0.59 0.66 | ≈ unchanged (0.27 0.46 0.59 0.68) |
| death gap closes fast (halved) | ≈ unchanged | 0.28 0.50 0.64 0.73 |

Composition envelope for cases: `reacceleration` spans 0.21–0.50 across scenarios, `peak_decline` 0.04–0.29, `plateau` 0.02–0.36 (the last driven almost entirely by where the continued/plateau boundary is set, as noted in §3.7).

**Judgement adjustments applied on top of the simulation:**

- **`reacceleration` trimmed for cases at the short horizons (0.34/0.35/0.38/0.41 → 0.28/0.31/0.34/0.36).** Four reasons. (i) The nowcast week is probably 5–8 % hot: North Kivu's late-August laboratory block was anomalously low (positivity 4.0 % on 30 Aug against a province at 128 % occupancy) and part of the jump is that unwinding (§3.5). (ii) The case rests on **one** week of national data plus a provincial signal that must still overcome Ituri, which is ~60 % of the curve and flat-to-falling. (iii) At +1 there is barely time for a genuine regime change to establish *and* persist into +2, which the classifier requires. (iv) The AR(1) with a positive mean drift mechanically over-produces sustained growth once a path starts above trend, and the initial condition here is the +9.6 % log-ratio of the nowcast week. Not trimmed further, because the artifact-resistant North Kivu signal, WHO's independent +32.5 %, the Kayna re-seeding and 115 % bed occupancy are all real and mostly not representable inside an AR(1).
- **`plateau` raised for cases at every horizon (0.12/0.14/0.16/0.17 → 0.16/0.18/0.19/0.20).** The single most concrete forward scenario — North Kivu adds 50–80 cases/week, the national curve steps onto a ~600–650 shelf and then flattens — is a level shift that the simulation partly absorbs into `continued_trend` because the ±0.22 log band is generous relative to a 4-week drift. Raised toward, but not to, the tighter-band sensitivity (0.24–0.27).
- **`peak_decline` trimmed slightly for cases (0.08/0.13/0.16/0.18 → 0.08/0.12/0.15/0.17).** A *national* sustained steepening decline now requires Ituri to resume falling **and** North Kivu to be brought under control simultaneously, within four weeks, with 115 % bed occupancy and arson threats in the accelerating province. Not trimmed more, because the Ituri engine really is decaying (Mongbwalu 223 → 50, Rwampara reportedly at zero) and the "control state likely" and "single drift −0.03" scenarios put 0.12–0.13 at +1 and 0.26–0.29 at +4.
- **`continued_trend` held close to the simulation** (0.457/0.388/0.304/0.244 → 0.48/0.39/0.32/0.27) and remains the **modal single regime at +1 and +2**.
- **Deaths raised at every horizon (0.27/0.46/0.58/0.68 → 0.32/0.50/0.60/0.70).** The simulation treats deaths as a smooth lagged convolution and so misses two live, series-specific mechanisms: the **same Ituri→North Kivu handover is already visible in the death series** (North Kivu's swab-confirmed deceased +45 %, Ituri's −21 %), and **post-mortem swab access is a violent lever** (42 → 7 → 30 unswabbed bodies inside one week; 366 unallocated Ituri deaths awaiting redistribution). Composition: `reacceleration` raised (0.05/0.13/0.20/0.27 → 0.07/0.16/0.22/0.28) for the North Kivu death signal and the swab-unwind hazard; `plateau` raised (0.11/0.18/0.22/0.24 → 0.14/0.19/0.22/0.25); `peak_decline` held at 0.11/0.15/0.16/0.17.
- **Deaths held below cases at every horizon** (0.32 < 0.52, 0.50 < 0.61, 0.60 < 0.68, 0.70 < 0.73). The simulation already satisfies this and the final numbers keep the margin. Note that `peak_decline` for deaths is *above* that for cases at +1 (0.11 vs 0.08) and this is deliberate and correct: deaths are still in a decline regime with a 28-day *r* whose CI excludes zero, so a continuing-and-steepening death fall is a nearer neighbour for deaths than for cases. The constraint applies to the aggregate, which holds.
- **No probability is 0.00 or 1.00 anywhere in the CSV.**

### 3.9 DRC — cases (final)

Anchor: **6,604 cumulative confirmed cases, 2026-09-05**; weekly incidence 579 → **640 (peak, w/e 16 Aug)** → 563 → 516 → **≈568 (w/e 6 Sep, nowcast, +10.1 %)**; *r* = **−0.0031/d over 21 days (CI −0.0180 … +0.0118)**, **+0.0088/d over 14 days**, −0.0075/d over 28 days; Rt proxy **0.95 [0.75, 1.19]** on 21 days and **1.14** on 14 days, renewal Rt **0.99** for the anchor week (1.13 → 0.97 → 0.89 → 0.99 across four weeks); best change-point **27 August on 21 days with a flat-to-positive post-break slope**, and **19 August with a positive post-break slope (+0.0102/d) on every longer window**, F 3.2–4.4. Rolling-7 cases bottomed at **487 on 28 August** and are **+15.6 %** since, though still **−14.2 %** below the 17 August maximum. Ituri positivity flat at 17.79 % → 17.33 %; **North Kivu 9.27 % → 18.12 % on 16.9 % fewer samples**; national positives **+14.1 % on 1.9 % fewer samples**. Matched provincial blocks: Ituri 0.978, North Kivu 1.640, Haut-Uélé 0.771. **State: the mid-August peak did not consolidate. The curve is a high shelf, flat with an upward tilt, and the epicentre is transferring from a decaying Ituri to an accelerating North Kivu.**

| horizon | continued_trend | plateau | peak_decline | reacceleration | any_substantial_change |
|---|---|---|---|---|---|
| +1 (2026-09-13) | **0.48** | 0.16 | 0.08 | 0.28 | **0.52** |
| +2 (2026-09-20) | **0.39** | 0.18 | 0.12 | 0.31 | **0.61** |
| +3 (2026-09-27) | 0.32 | 0.19 | 0.15 | **0.34** | **0.68** |
| +4 (2026-10-04) | 0.27 | 0.20 | 0.17 | **0.36** | **0.73** |

`continued_trend` — the high shelf simply holds — is the modal single regime at +1 and +2. From +3 onward `reacceleration` narrowly leads. Against the 2026-09-01 prior (0.55 / 0.62 / 0.69 / 0.75) the **total** is almost unchanged for the fourth week running, but the **composition has inverted**: `reacceleration` goes from 0.14/0.18/0.19/0.19 to **0.28/0.31/0.34/0.36**, `plateau` from 0.31/0.31/0.33/0.36 to 0.16/0.18/0.19/0.20 (partly a genuine shift, partly the definitional consequence of a near-flat anchor — §3.7), and `peak_decline` is broadly held.

### 3.10 DRC — deaths (final)

Anchor: **3,175 cumulative confirmed deaths, 2026-09-05** (CFR **48.1 %**); weekly 304 → **367 (peak, w/e 16 Aug)** → 302 → 270 → **≈258 (w/e 6 Sep, nowcast, −4.4 %)**, with ratios **0.823 → 0.894 → 0.956** — a decline that is unmistakably decelerating; *r* = **−0.0161/d over 28 days (CI −0.0278 … −0.0045)** and −0.0090/d over 35 days (CI excludes zero), −0.0140/d over 21 days, −0.0028/d over 14 days; Rt proxy **0.77 [0.63, 0.93]** on 28 days, renewal Rt **0.87** for the anchor week. Change-point 27 August with a **negative** post-break slope (−0.0381/d) — the death series, unlike the case series, is still falling after its break. **The entire national fall is Ituri and the treatment centres**: intra-CTE deaths **79 → 54 (−31.6 %)** while community post-mortem-swab deaths **rose 152 → 171 (+12.5 %)**; Ituri's swab-confirmed deceased fell 18.4 → 14.5/day while **North Kivu's rose 9.4 → 13.7/day (+45 %)**, and North Kivu's CFR stands at **65.9 %** with **half its anchor-week confirmations made on deceased people**. Ascertainment is a violent lever: bodies unswabbed in Ituri for community resistance ran 42 → 11 → 9 → 7 → **30** within the week, and 366 Ituri deaths remain unallocated by health zone. **State: still a genuine decline, decelerating fast, driven entirely by Ituri and by better in-centre survival, with the North Kivu handover already visible underneath it and ascertainment capable of moving the series either way.**

| horizon | continued_trend | plateau | peak_decline | reacceleration | any_substantial_change |
|---|---|---|---|---|---|
| +1 (2026-09-13) | **0.68** | 0.14 | 0.11 | 0.07 | **0.32** |
| +2 (2026-09-20) | **0.50** | 0.19 | 0.15 | 0.16 | **0.50** |
| +3 (2026-09-27) | **0.40** | 0.22 | 0.16 | 0.22 | **0.60** |
| +4 (2026-10-04) | 0.30 | 0.25 | 0.17 | 0.28 | **0.70** |

Held below cases at every horizon (0.32 < 0.52, 0.50 < 0.61, 0.60 < 0.68, 0.70 < 0.73), and by the widest margin at +1: the death week ending 13 September is largely determined by case weeks already observed, and those were flat-to-falling. `reacceleration` for deaths climbs steeply from +2 because that is when the case rise of 31 August – 5 September, if real, arrives in the death series; and because North Kivu's death curve is already rising.

---

## 4. Uganda — dynamics read

### 4.1 State

- Cumulative confirmed cases **20**; confirmed deaths **2** (CFR 10.0 %); 18 recoveries; **0** current admissions; **0** contacts under active follow-up, all 831 contacts listed having completed 21-day follow-up (821 recorded as completed). 594 alerts verified, 3,525 persons tested, 5,465 travellers screened. Dashboard as-of **2026-07-28**, **"Updated 42 days ago"** — scraped this run, unchanged for six weeks.
- **New confirmed cases 0 on every reported day from 2026-06-22 to 2026-07-28 — 37 consecutive reported zero-incidence days.** Last confirmed case **2026-06-21**; **79 days** to `forecast_date`, more than nine BDBV incubation periods.
- **Closed at both levels.** Uganda's MoH declared the outbreak over on 2026-07-28; WHO declared it over in the last week of August (25–27 Aug depending on source; `other_findings_summary[10]` logs the discrepancy). `spread_summary.json` carries Uganda country-level `status: ended`.
- No growth rate, doubling time or Rt is estimable from 37 zero days. **State: quiescent, formally closed, verification window expired.** The only salient regime change is `reacceleration` — renewed sustained reported transmission after a re-introduction.

### 4.2 Re-introduction hazard

**Base rate.** Zero detected cases in 11.3 weeks. A Jeffreys posterior mean for a Poisson weekly rate with 0 events in T weeks is 0.5/T = **0.044/week**; the rule-of-three 95 % upper bound is 0.27/week. Both over-state the current configuration — the chain was fully reconstructed and every contact cleared 21-day follow-up.

**Pressure that keeps it off the floor — and it went up this week.**

- **The accelerating DRC province is the Uganda-facing one.** North Kivu's confirmations rose on every artifact-resistant measure (§3.5) and its affected zones now number 16 of 34, including **Mutwanga** (last confirmed 31 Aug), which `cross_border__poe_passengers__static.csv` maps to the **Mpondwe** crossing at **1,047 passengers/day (7,326/week)** — the second-busiest of the seven monitored DRC–Uganda crossings and the main Beni–Kasese corridor. Beni, Butembo, Katwa, Kyondo, Masereka, Biena, Lubero and Mabalako all recorded confirmations on 5 September. This is a genuine week-on-week **increase** in exportation pressure, and it reverses the one downward argument available last week (falling DRC incidence).
- Other monitored crossings, DRC side: Kamango/Busunga 1,308/day, Mahagi/Goli 593, Aru/Vurra 566, Ariwara/Odramacaku 448, **Boga/Ntoroko 264** (Boga last confirmed 24 Aug), Binza/Busanza 131. Ituri's Uganda-facing zones are quieter than North Kivu's: Aru 28 Aug, Ariwara 17 Aug, Mahagi 27 Jul, Tchomia 3 Sep. *(Static May 2026 snapshot of formal flow; informal crossings are WHO's stated residual pathway.)*
- WHO's second IHR Emergency Committee report ranks Uganda its **top** re-introduction risk and notes that four of the 15 health zones at highest risk of further expansion border Uganda, South Sudan or Rwanda.
- Quiescence is not extinction: the 2021 Butsili cluster was genomically linked to the 2018–20 North Kivu/Ituri outbreak — a flare-up from persistence in a survivor. Uganda has 18 survivors.
- Uganda is exporting response capacity into the hot zone (support to Aru and Kasenyi in DRC), which puts Ugandan personnel in Ituri.

**Offsetting downward pressure.** Seventy-nine case-free days; a fully cleared contact base; **both** the national and the WHO 42-day verification windows completed without a missed chain; mobile laboratories at Bwera and Arua with <24 h sample transport; task forces in all high-risk districts. Because this is a forecast of *reported* cases, strong detection raises both the probability that a true importation appears in the reported curve **and** the probability that it is contained fast.

**Upper anchor, and why it is rejected.** The WHO stochastic SEIRD study (*Lancet Infect Dis*, 25 Jun 2026) put the 12-week Uganda importation probability at **94.2 %**, i.e. 0.211/week. Under that hazard, the observed 11 consecutive case-free weeks would have probability 0.789¹¹ = **0.077**. The model also projected ~8,210 DRC cases by September against 6,604 observed, so it runs hot. It is retained as an upper bound, not as a working value.

**Assembled hazard.** Weekly probability of ≥1 newly reported confirmed case in Uganda ≈ **0.055**, up from 0.045 last week: seven more case-free days pull down; the North Kivu acceleration on the Mpondwe/Kasindi corridor, the Kayna re-seeding and WHO's ranking push up, and this week the upward argument is the stronger. Conditional split of such an event: ~40 % establishes renewed sustained transmission in force at the horizon (`reacceleration`), ~48 % is an isolated case contained on detection so incidence nets back to flat (`plateau`), ~12 % a small cluster that visibly peaks and is extinguished inside the window (`peak_decline`). Because a chain seeded early persists, the **snapshot** probability of `reacceleration` accumulates across horizons — 1 − exp(−0.022 t) for t = 0.71, 1.71, 2.71, 3.71 weeks gives 0.016 / 0.037 / 0.058 / 0.078 — while the transient-blip probabilities stay roughly per-week.

### 4.3 Uganda — cases (final)

Anchor: **20 cumulative confirmed cases, 2026-07-28**; 0 new cases on 37 consecutive reported days; **79 days** since the last confirmed case; formally closed by the MoH (28 July) and by WHO (25–27 August). **State: quiescent.**

| horizon | continued_trend | plateau | peak_decline | reacceleration | any_substantial_change |
|---|---|---|---|---|---|
| +1 (2026-09-13) | 0.95 | 0.02 | 0.01 | 0.02 | **0.05** |
| +2 (2026-09-20) | 0.93 | 0.02 | 0.01 | 0.04 | **0.07** |
| +3 (2026-09-27) | 0.90 | 0.03 | 0.01 | 0.06 | **0.10** |
| +4 (2026-10-04) | 0.88 | 0.03 | 0.01 | 0.08 | **0.12** |

One point higher than last week at +2, +3 and +4 and unchanged at +1. The extra week of quiescence argues for a cut; the reversal of DRC's national trend, the North Kivu acceleration concentrated on the Beni–Butembo–Mutwanga corridor that feeds Mpondwe, and a re-seeded Kayna argue for a rise. This week the rise wins narrowly.

### 4.4 Uganda — deaths (final)

Anchor: **2 cumulative confirmed deaths, 2026-07-28**; static since early June. WHO additionally carries 1 probable death (3 total on 21 total cases); the confirmed series is used, consistent with the DRC arm. **State: quiescent.**

| horizon | continued_trend | plateau | peak_decline | reacceleration | any_substantial_change |
|---|---|---|---|---|---|
| +1 (2026-09-13) | 0.97 | 0.01 | 0.01 | 0.01 | **0.03** |
| +2 (2026-09-20) | 0.96 | 0.01 | 0.01 | 0.02 | **0.04** |
| +3 (2026-09-27) | 0.94 | 0.02 | 0.01 | 0.03 | **0.06** |
| +4 (2026-10-04) | 0.93 | 0.02 | 0.01 | 0.04 | **0.07** |

Below cases at every horizon, and by roughly the CFR-times-lag factor: a death regime change requires a case first, then survival of the ~9.3-day onset-to-death delay, on Uganda's observed 10 % confirmed CFR.

---

## 5. Leading indicators to watch before the next round

**The one number that decides this forecast: the week ending 13 September.** If it lands above ~600 confirmed cases, `reacceleration` becomes the modal regime and this week's trim of it was wrong. If it lands at 520–580, the shelf holds. If it lands below ~500, the 6 September nowcast was the North Kivu laboratory unwind and `peak_decline` comes back into play.

1. **North Kivu laboratory positivity.** The single most artifact-resistant series available. It ran 9.27 % → 18.12 % on falling throughput. If it stays above ~15 % on ≥150 samples/day, the province's acceleration is confirmed; if it drops back below ~10 % on the same throughput, the late-August block was the anomaly and this week's was the unwind.
2. **North Kivu bed occupancy and the share of patients in non-standardised facilities** (107.7 % / 115.0 %, 51.7 % non-standardised). Matanda CTE and Musienene CT coming on line would relieve it; occupancy staying above 100 % while Matanda opens would mean demand is outrunning capacity.
3. **Ituri's daily confirmations and its living share** (310/6 d, living share 71.9 %). Ituri is ~60 % of the curve; nothing national can decline while Ituri is flat, and nothing national can accelerate far if Ituri keeps falling.
4. **Newly affected health zones** (61/151, four in the last fortnight, all in weak-control provinces). More than one per week sustains the `reacceleration` branch.
5. **Post-mortem swab refusals in Ituri and the unallocated-death block** (42 → 7 → 30 in one week; 366 unallocated). Both can move the death series without any change in transmission — the most likely source of a spurious death "turn" in either direction.
6. **The community-vs-intra-CTE death split** (171 / 54). Community deaths are the leading edge in this outbreak; intra-CTE deaths are the case-management signal. Their divergence is the cleanest available separation of transmission from care.
7. **WHO weekly external situation report 16** (sitrep 15, data as of 23 August, is the newest in repo). Its 21-day comparison for the period ending 13 September will be the first authoritative independent read on whether the Ituri→North Kivu handover has taken the national curve up.
8. **Uganda:** any confirmed case at all, and specifically any alert at Mpondwe/Bwera or Ntoroko; and whether the MoH dashboard is refreshed at all (unchanged for six weeks).
9. **Schools.** Effects of the 1 September reopening land at +2 to +4; watch paediatric and school-age confirmations in Bunia, Nizi, Katwa and Butembo.

## 6. Key uncertainties

- **The anchor week is a 6/7-day nowcast.** The +10.1 % headline depends on a day-of-week imputation for Sunday 6 September. Every conclusion above is checked against imputation-free matched blocks (which give +10.3 % Mon–Sat and +6.8 % on 7-day blocks), so the *direction* is robust; the *magnitude* is not.
- **The North Kivu unwind cannot be cleanly separated from genuine growth.** The province's late-August laboratory block was implausibly low and its early-September block implausibly high relative to a smooth path. The artifact-corrected estimate (+10 to +25 %/week) is a judgement, corroborated by WHO's independent 21-day +32.5 % but not measured directly.
- **`plateau` versus `continued_trend` is definition-sensitive this week** because the case anchor is near-flat. The band-width sensitivities move `plateau` between 0.02 and 0.36 while leaving `reacceleration` and `peak_decline` untouched. `any_substantial_change` is the robust quantity.
- **The death series is ascertainment-limited in both directions.** A swab-access recovery would lift confirmed deaths mechanically; another refusal episode like 5 September would suppress them. The 366 unallocated Ituri deaths are a redistribution waiting to happen.
- **North Kivu's 65.9 % CFR means its reported curve is a floor.** Half its confirmations are made on deceased people. If ascertainment there improves, reported cases will rise for reasons that are good news, and this forecast will score that as `reacceleration`.
- **Four weeks is beyond the evaluated operational horizon.** The in-repo rolling-origin evaluation concludes 21 days is the longest routinely supportable horizon for this series; +4 (29 days from the anchor) is therefore the least reliable column.
- **Uganda's anchor is 42 days stale.** The dashboard has not moved since 28 July. A re-introduction would most likely surface first in WHO or Africa CDC reporting, not in this file.
- **Regime, not level.** These are probabilities that the *shape* of the curve changes. They say nothing about how many cases or deaths there will be, about geographic spillover, or about under-ascertainment.

## 7. Self-check (run by `…_write_csv.py`; output `SELF-CHECK: PASS`)

- `continued_trend + any_substantial_change = 1` at all 16 (country, metric, horizon) cells — checked to ±0.01.
- `any_substantial_change = plateau + peak_decline + reacceleration` at all 16 cells — checked to ±0.01.
- All 80 probabilities in [0, 1]; none equal to 0.00 or 1.00.
- 40 rows per country (2 metrics × 5 events × 4 horizons); 80 rows total; header exact.
- `days_from_anchor` recomputed from `horizon_date − anchor_date` for every row; every `horizon_date` is a Sunday on or after `forecast_date`.
- Death `any_substantial_change` ≤ case `any_substantial_change` at every horizon for both countries.
- No monotonicity imposed across horizons; each cell is an endpoint comparison against the anchor trajectory defined in §3.7.
