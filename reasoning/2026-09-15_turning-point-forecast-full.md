# Turning-point / regime-change forecast — 2026 Bundibugyo virus disease outbreak (DR Congo; cross-border Uganda)

**forecast_date:** 2026-09-15 (Tuesday, run context)
**Output CSV:** `/home/user/Ebola-Forecast-Claude-all-data-Full/forecasts/turning_points/2026-09-15_full.csv` (80 rows = 2 countries × 2 metrics × 5 events × 4 horizons)

**Scripts (this run):**
- `/home/user/Ebola-Forecast-Claude-all-data-Full/reasoning/2026-09-15_turning-point-forecast-full_analysis.py` — series load and validation, weekly incidence, day-of-week decomposition and nowcast, matched-weekday block ratios, log-linear *r* with CIs, Wallinga–Lipsitch *r*→R, Cori renewal-equation Rt, single-break change-point scan, rolling-7 totals, provincial and laboratory decomposition, community-vs-treatment-centre death split, horizon construction
- `/home/user/Ebola-Forecast-Claude-all-data-Full/reasoning/2026-09-15_turning-point-forecast-full_sim.py` — **three-compartment** Monte-Carlo regime classifier (400 k paths, 18 sensitivity scenarios), innovation variance **solved** so the simulated reported series reproduces this series' own weekly log-ratio spread
- `/home/user/Ebola-Forecast-Claude-all-data-Full/reasoning/2026-09-15_turning-point-forecast-full_write_csv.py` — CSV emitter with the coherence self-check built in (prints `SELF-CHECK: PASS`)
- `/home/user/Ebola-Forecast-Claude-all-data-Full/reasoning/2026-09-15_turning-point-forecast-full_frame.json`, `…_sim.json` — machine-readable frame and simulation output

This forecast estimates **P(the shape of the curve changes)** — a regime classification. It is **not** a forecast of case or death counts, of geographic spillover, or of under-ascertainment.

---

## 0. Headline change from the 2026-09-08 prior: the handover completed, and the death decline ended

Last week's read was "the mid-August peak did not consolidate; the curve is a high shelf, flat with an upward tilt, and the epicentre is transferring from a decaying Ituri to an accelerating North Kivu", with the single decisive test named as the week ending 13 September: *"above ~600 → `reacceleration` becomes modal; 520–580 → the shelf holds; below ~500 → the September rise was the North Kivu laboratory unwind."*

> **Weekly confirmed cases (week ending Sunday):** 579 (9 Aug) → **640 (16 Aug, peak)** → 563 (23 Aug) → 516 (30 Aug) → **586 (6 Sep)** → **≈582 (13 Sep, nowcast, ×0.994)**
> **Weekly confirmed deaths:** 304 → **367 (16 Aug, peak)** → 302 → 270 → **276 (6 Sep)** → **≈289 (13 Sep, nowcast, ×1.047)**

**The shelf held, exactly in the middle of the named band.** Two further things changed, and both matter more than the national total.

1. **The Ituri→North Kivu handover is now essentially complete, and it is artifact-resistant in both directions.** On matched Mon–Sat blocks (7–12 Sep vs 31 Aug–5 Sep) **Ituri fell 310 → 250 (×0.806)** while **North Kivu rose 164 → 230 (×1.402)**. Laboratory confirmation on the four matched laboratory days: **Ituri positivity 18.0 % → 14.1 % on 5.8 % *more* samples**, **North Kivu positivity 16.5 % → 24.4 % on 5.5 % *fewer* samples**. Neither movement can be manufactured by changing testing effort — a fall in positives on more tests is a real fall, and a rise in positives on fewer tests is a real rise. North Kivu is now **44.7 %** of the national week against Ituri's 48.6 %, and it **exceeded Ituri** on three of the anchor week's six days (46.5 % on 9 Sep, 53.8 % on 10 Sep, 54.9 % on 11 Sep).
2. **The death series has stopped declining and turned up.** Rolling-7 confirmed deaths bottomed at **264 on 5 September** and reached **300 on 12 September (+13.6 %)**; the matched 7-day block ratio is **1.136**; *r* over 10, 14 and 21 days is now **positive** (+0.0173, +0.0113, +0.0076/day) where a week ago the 28- and 35-day CIs excluded zero on the downside; renewal Rt for deaths is **1.05** against 0.87 at the last anchor. **This is the single biggest change in the forecast**, and §3.5 argues a large part of it is an intra-treatment-centre reclassification rather than a transmission change.
3. **Geographic expansion accelerated at the margin**: a **seventh province, Sud-Ubangi** (Bulu health zone), entered on 10 September through a single imported case whose itinerary ran South Kivu → Rwanda → **Uganda** → Ituri → Kisangani → Lisala → Sud-Ubangi. The denominator of health zones jumped from 151 to 167 with the province's addition; 62 are affected.

**Consequence for the classification.** The case anchor is **a settled high shelf with a mild upward tilt** — rolling-7 cases have printed 571, 593, 600, 586, 591, 596 over the last six days, a range of ±2.5 %. So `continued_trend` means "the shelf holds", `reacceleration` is the compositional branch in which North Kivu's growth outruns Ituri's decline, `peak_decline` requires North Kivu to be broken *and* Ituri to keep falling, and `plateau` is the residual level-shift/excursion bucket. Deaths, for the first time in four rounds, have **the same** flat-to-rising anchor as cases rather than a declining one — which is why the death probabilities rise sharply against last week.

---

## 1. Sources

### 1.1 In-repo outbreak figures — every outbreak number below traces to one of these

| File | What is taken from it | Currency |
|---|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | DRC national cumulative confirmed cases, confirmed deaths, recoveries, suspected cases in isolation, daily. **113 rows, 2026-05-14 → 2026-09-12.** Anchor **7,200 / 3,475** | anchor 3 days before `forecast_date` |
| `data/processed/DRC_numerical_data_daily_metadata.json` | Provenance: mirror of `github.com/INRB-UMIE/BDBV2026-Data`, files `insp_sitrep__national_cumulative_{confirmed_cases,confirmed_deaths,recovered_cases}__daily.csv`, `latest_date` **2026-09-10** (7,022 / 3,398 / 1,671). The **11 and 12 September rows are an INSP fallback** parsed directly from sitrep **N°121** (`https://insp.cd/sitrep-n121-mvebdb-12-09-2026/`, PDF `SitRep_MVEBDB_121_12_09_2026.pdf`), values 7,200 / 3,475 | this run |
| `data/spread-summaries/spread_summary.json` | INSP situation reports **N°109–N°121**: the day's new confirmed cases by province and health zone, the day's community-swab vs intra-CTE death split, cumulative provincial totals and CFR, affected-health-zone counts, per-location `status` and `last_confirmed_case_date`; **WHO weekly external situation report 17 (data as of 6 September)** | newest report 2026-09-13 (data day 12 Sep) |
| `data/npi-summaries/npi_summary.json` | Daily laboratory samples received/analysed and positives by province, 31 Aug – 10 Sep; point-of-entry traveller volumes, alert counts and reporting completeness to 12 Sep; WHO laboratory-network capacity (25 active laboratories, >3,180 samples/day) | newest 2026-09-13 |
| `data/context-summaries/context_summary.json` | Contact-follow-up rates and denominators, alert volumes and verification, point-of-entry functionality and completeness, the **unallocated-death block**, post-mortem-swab and burial coverage, INSP key messages, **WHO's 6 September situation interpretation** | newest data day 2026-09-12 |
| `data/pharma-summaries/pharma_summary.json` | Bed capacity and occupancy by province (**North Kivu 139.0 % on 11 Sep, 150.0 % on 12 Sep**), Ervebo totals and stockouts, INRB prophylactic/specific treatment, experimental treatment in Tshopo | newest 2026-09-13 |
| `data/web_research/{effectiveness,acceptance,other_findings,flexible}_summary.json` | Media and literature corroboration (Radio Okapi, Congo Quotidien, Actualité.cd, Radio Moto Butembo, Al Jazeera, AFP, RFI, Telegram aggregators), the Damas pay stoppage, the Savo displacement-site cases, Uganda's pupil-quarantine directive, external model comparisons | newest 2026-09-14 |
| `data/processed/uganda/numerical_data_uganda_{cases,numerical_values}.csv`, `…_metadata.json` | Uganda MoH dashboard: daily confirmed cases 2026-05-15 → 2026-07-28; snapshot indicators; `dashboard_as_of_date` **2026-07-28**, `dashboard_updated_relative` **"Updated 49 days ago"** | stale by design — see §2 |
| `data/raw/bdbv2026_mobility_data/data/cross-border-movements/processed/cross_border__poe_passengers__static.csv` | DRC→Uganda point-of-entry passenger volumes by DRC health zone (7 zones), `retrieved_on: 2026-05-18` | static May snapshot |
| `data/raw/bdbv2026_mobility_data/README_bdbv2026_mobility_data.md`, `manifest.json`, `data/IDP/processed/*` | Dataset descriptions, coverage and caveats; IOM DTM Ituri displacement matrices; manifest `checked_at` 2026-07-27 | unchanged this run |
| `reasoning/2026-09-08_turning-point-forecast-full.md` | The prior round — used as a prior and as the source of the pre-7-September laboratory and death-split blocks quoted for comparison. **Not copied**; its composition is materially revised below | — |

**Corroboration and precedence.** Where INSP and Africa CDC report the same reporting day they agree on every provincial and laboratory figure used here (e.g. Africa CDC's 2–4 September laboratory tallies reproduce INSP's exactly). WHO's weekly external situation report **17** (data as of 6 September, a Sunday) is the more authoritative source for 21-day comparisons and is used as such; it is **not** mixed with the daily series — every weekly aggregate here is built only from the INSP daily series. Media items (Radio Okapi, Congo Quotidien, Radio Moto, Al Jazeera, AFP) and Telegram relays are used only as directional corroboration and for operational events (pay stoppages, displacement-site cases), never as a case figure. `other_findings_summary[47]` explicitly documents that wire copy runs 2–3 days behind the Congolese bulletins and that a three-way spread of 250–400 cases existed in mid-September purely from divergent as-of dates — a reason to take figures only from the in-repo daily series.

### 1.2 Series validation

- **Monotonicity.** No decrease in cumulative confirmed cases or deaths anywhere in the 113-row series.
- **Gaps.** Seven single- or double-day gaps, all on or before 6 August (14→17 May, 11→13 Jun, 25→27 Jun, 27→29 Jun, 15→17 Jul, 27→30 Jul, 4→6 Aug). Linear interpolation is used for weekly aggregation only; **every day from 6 August to 12 September is present**, so the anchor month needs no repair.
- **Independent reconstruction of the anchor week.** Summing the INSP per-province new confirmations recorded in `spread_summary.json` for the six days 7–12 September gives **250 + 230 + 26 + 6 + 1 + 1 = 514**, reproducing the CSV's Mon–Sat increment (7,200 − 6,686) **exactly**; the comparison block 31 Aug – 5 Sep likewise reproduces **504** exactly. Summing the per-province laboratory positives in `npi_summary.json` for 7, 8, 9 and 10 September gives **71, 86, 99, 80** — identical to the CSV's daily increments on those four days.
- **Right-truncation.** None in the observed days: INSP sitrep N°121 for the reporting day of 12 September was published on 13 September, two days before `forecast_date`. The **only** truncation is that the running week is 6/7 days long, handled explicitly by the day-of-week nowcast in §3.2 and never treated as a reported week.
- **Known contamination.** The rolling-7 maxima of 906 cases (28 Jul) and 488 deaths (27 Jul) are artefacts of the +369-case harmonisation dump of 22 July. All peak-to-now comparisons use the **post-dump** maxima: rolling-7 cases **656 on 17 August**, rolling-7 deaths **367 on 16 August**.
- **One parser oddity, not used.** The N°121 fallback record carries `national_cumulative_recovered_cases: "7"`, an obvious mis-parse; the field is **blank** in the processed CSV and no recovery figure for 11–12 September is used anywhere below.
- **Prior-round nowcast error, measured.** Last round's day-of-week nowcast for the week ending 6 September was 568 cases / 258 deaths; the realised week was **586 / 276** — the Sunday imputation under-predicted by **3.1 %** and **7.0 %** because Sunday 6 September ran hot (82 cases, 51 deaths). The re-estimated Sunday factor this round is **0.820 for cases and 0.965 for deaths** (against 0.784 / 0.897 last round); the residual risk is that this week's nowcast is again 3–7 % low, which would put the case week at ~600 and the death week at ~300. This is carried explicitly into §3.8.

### 1.3 Methods taken from the web (how to forecast — **no** current-outbreak figures taken from the web)

| Method / parameter | Value used | Source |
|---|---|---|
| EVD generation / serial interval, gamma | mean **15.3 d**, sd **9.3 d** | WHO Ebola Response Team, *NEJM* 2014;371:1481-95 — https://www.nejm.org/doi/full/10.1056/NEJMoa1411100 |
| *r* → R conversion for a gamma GI, shape *a*, rate *b*: R = (1 + r/b)^a | sensitivity also run at GI 14/9 and 12/5.2 | Wallinga & Lipsitch, *Proc R Soc B* 2007;274:599-604 |
| Instantaneous (renewal-equation) Rt on sliding 7-day windows | τ = 7 d, gamma SI as above | Cori, Ferguson, Fraser & Cauchemez, *Am J Epidemiol* 2013;178:1505-12 — https://academic.oup.com/aje/article/178/9/1505/89262 |
| Change-point analysis to locate a regime break in a surveillance series | single-break piecewise log-linear fit, min segment 7 d, F(2, n−4) | Texier et al., *BMC Med Inform Decis Mak* 2016;16:38 — https://bmcmedinformdecismak.biomedcentral.com/articles/10.1186/s12911-016-0271-x |
| Multi-phase / "oscillating" behaviour of EVD epidemics in conflict settings — why a four-week decline is not yet a decline *phase*, and why a shelf can resolve either way | 2018–20 DRC epidemic ran an incline phase, then two oscillating phases, then a decline phase of roughly nine weeks | Roosa et al., *J R Soc Interface* 2020;17:20200447 — https://royalsocietypublishing.org/rsif/article/17/169/20200447 |

**External model comparisons** (from `data/web_research/flexible_summary.json`, i.e. in-repo, with their own URLs):
- US CDC MMWR branching-process model, 11 June 2026: median **R0 = 2.51 (IQI 2.27–2.82)** — https://www.cdc.gov/mmwr/volumes/75/wr/mm7522e1.htm
- INRB BEAST coalescent phylodynamics on 139 genomes (2 May – 23 Jun): doubling time **11.7 d (95 % HPD 6.8–17.5)** — https://virological.org/t/…/1045
- WHO stochastic SEIRD, *Lancet Infect Dis* 25 June 2026: 12-week cross-border importation probability **Uganda 94.2 %**, central scenario ~8,210 DRC cases by September — https://doi.org/10.1016/S1473-3099(26)00320-8. Used in §4.2 as an **upper anchor** on Uganda's re-introduction hazard and explicitly rejected as a working value (0.942/12 wk = 0.211/wk, under which 12 consecutive case-free weeks would have probability 0.789¹² = 0.061). Its 8,210-case September central scenario also runs hot against 7,200 observed.
- Rolling-origin forecast-evaluation preprint, 30 July 2026: **21 days, not 28, is the longest routine operational horizon** supportable by this series' mature history — https://doi.org/10.64898/2026.07.28.26359159. This is why the +4 probabilities are the widest and least confident.

---

## 2. Countries included / excluded

| Country | In-repo status | Decision |
|---|---|---|
| **DR Congo** | `spread_summary.json`: country-level **`active`**, last confirmed case **2026-09-12**; **62 of 167 health zones (37.1 %)** and 246 of 3,104 health areas across **seven** provinces (Ituri 28/36, North Kivu 16/34, Haut-Uélé 6/13, Tshopo 7/23, South Kivu 1/34, Bas-Uélé 3/11, **Sud-Ubangi 1**, newly affected 10 September through Bulu health zone) | **Included** |
| **Uganda** | `spread_summary.json`: country-level **`ended`**, last confirmed case **2026-06-21**; MoH declared the outbreak over 2026-07-28; **WHO external situation report 17 (data as of 6 September) lists Uganda's status as `ended`** with cumulative totals unchanged at 20 confirmed cases / 2 confirmed deaths (+1 probable case, +1 probable death) | **Included, with an explicit caveat.** On a strict "not formally closed" reading Uganda would be **excluded** — it is closed by both the national MoH and WHO. It is retained because (i) the task names cross-border Uganda and seven prior rounds carry it, preserving continuity of the scored series; (ii) the salient regime question — post-declaration **re-introduction** — is live and WHO still assesses spread risk to land-bordering countries as **high**. Its probabilities are re-introduction probabilities, not epidemic-curve probabilities |
| **France** | `spread_summary.json`: **`ended`**, first/last case 2026-06-24 — single imported ALIMA physician, recovered and discharged, no secondary transmission | **Excluded** — single imported, recovered case, no transmission chain. Noted per the definition |
| **Germany** | `spread_summary.json`: `active` but with **no** first or last case date — a single humanitarian worker medically evacuated to the Frankfurt high-level isolation unit | **Excluded** — single evacuated case, no local chain. Noted per the definition |
| South Sudan, CAR, Rep. Congo, Kenya, Burundi, Rwanda, Angola, Tanzania, Ethiopia, Zambia | Priority preparedness countries; no confirmed cases | **Excluded** — at risk, not affected |

*(South Kivu and Sud-Ubangi are DRC provinces, not separate country rows. Sud-Ubangi's single 10 September case is an importation with no confirmed local transmission as of the anchor — it changes the DRC's geography, not the country list. Rwanda appears only in the Sud-Ubangi index case's transit itinerary and has reported no case.)*

---

## 3. DR Congo — dynamics read

### 3.1 Frame and anchor

- `forecast_date` = **2026-09-15** (Tuesday).
- Horizons = the next four weekly reporting week-endings on/after `forecast_date`. **The reporting week ends Sunday**, verified against the newest situation reports in `data/context-summaries` / `data/spread-summaries`: WHO's weekly external situation report **17** carries "data as of **6 September 2026**" (a Sunday) and frames its comparisons as the 21-day periods **17 August – 6 September** and the preceding 21 days (both ending Sunday); report 15 used "data as of 23 August", also a Sunday.

| horizon | horizon_date | weekday | DRC `days_from_anchor` (anchor 2026-09-12) | Uganda `days_from_anchor` (anchor 2026-07-28) |
|---|---|---|---|---|
| +1 | 2026-09-20 | Sunday | 8 | 54 |
| +2 | 2026-09-27 | Sunday | 15 | 61 |
| +3 | 2026-10-04 | Sunday | 22 | 68 |
| +4 | 2026-10-11 | Sunday | 29 | 75 |

Each horizon is a **point-in-time snapshot** — the regime at `horizon_date` versus the anchor trajectory, not a cumulative "emerged by +k". Probabilities are therefore **not** forced monotone in *k*.

| Country | anchor_date | Cumulative confirmed cases | Cumulative confirmed deaths | Source |
|---|---|---|---|---|
| **DRC** | **2026-09-12** | **7,200** | **3,475** | INSP situation report **N°121** for the reporting day of 12 September 2026 (published 13 Sep), recorded in `spread_summary.json` and in the processed CSV via the metadata's `insp_fallback`. CFR **48.3 %**; 87 new confirmed cases (Ituri 44, North Kivu 37, Haut-Uélé 3, Tshopo 3) and 38 confirmed deaths of the day (28 community post-mortem swab, 10 intra-CTE); no newly affected health zone |
| **Uganda** | **2026-07-28** | **20** | **2** | Uganda MoH dashboard snapshot (`numerical_data_uganda_*.csv`, `dashboard_as_of_date` 2026-07-28, `"Updated 49 days ago"` — scraped this run, unchanged for seven weeks) |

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
| 2026-09-06 | 586 | **1.136** | 7 |
| **2026-09-13 (nowcast)** | **≈582** | **≈0.994** | **6 observed + 1 imputed** |

**Confirmed deaths**

| week ending | deaths | WoW | days |
|---|---|---|---|
| 2026-08-02 | 270 | — | 7 |
| 2026-08-09 | 304 | 1.126 | 7 |
| **2026-08-16** | **367** | **1.207** | 7 |
| 2026-08-23 | 302 | 0.823 | 7 |
| 2026-08-30 | 270 | 0.894 | 7 |
| 2026-09-06 | 276 | 1.022 | 7 |
| **2026-09-13 (nowcast)** | **≈289** | **≈1.047** | **6 observed + 1 imputed** |

**How the nowcast is built.** Day-of-week factors estimated over the 56 days to the anchor (normalised to mean 1): cases Mon 0.866, Tue 0.967, **Wed 1.409**, Thu 0.884, Fri 1.035, Sat 1.019, Sun 0.820; deaths Mon 0.965, Tue 0.947, **Wed 1.437**, Thu 0.818, Fri 0.910, Sat 0.957, Sun 0.965. The observed Mon–Sat share of a week is therefore 6.180/7 for cases and 6.035/7 for deaths, so 514 × 7/6.180 = **582.2** and 249 × 7/6.035 = **288.8**. The naive 7/6 scale-up would give 599.7 and 290.5.

Observed daily confirmations 7–12 Sep: **71, 86, 99, 80, 91, 87** (sum 514). Deaths: **41, 43, 39, 49, 39, 38** (sum 249).

**Matched comparisons that avoid the imputation altogether** (comparison blocks offset by whole weeks, so weekdays match exactly):

| comparison | cases | deaths |
|---|---|---|
| Mon–Sat 7–12 Sep vs Mon–Sat 31 Aug–5 Sep | 514 vs 504 → **1.020** | 249 vs 225 → **1.107** |
| 7-day blocks ending 12 Sep vs 5 Sep | 596 vs 563 → **1.059** | 300 vs 264 → **1.136** |
| 14-day blocks | 1,159 vs 1,096 → **1.057** | 564 vs 586 → **0.962** |
| 21-day blocks | 1,686 vs 1,766 → **0.955** | 833 vs 985 → **0.846** |
| 28-day blocks | 2,255 vs 2,601 → **0.867** | 1,150 vs 1,395 → **0.824** |

The case story is a **shelf**: every horizon from 6 to 14 days is 1.02–1.06, and the 21–28-day ratios are below 1 only because the mid-August peak sits inside the comparison window. The death story is the **opposite of last round**: the 7-day ratio is 1.136 and the 14-day 0.962, while 21- and 28-day remain 0.85/0.82 — a decline that ended and reversed inside the last fortnight.

**Rolling 7-day totals** (cases/deaths), 20 Aug → 12 Sep: 648/343, 615/334, 569/317, 563/302, 551/295, 505/268, 504/270, **488/267**, **487/256 (28 Aug, the case trough)**, 527/269, 516/270, 530/292, 537/295, 548/286, 573/271, 577/272, 563/**264 (5 Sep, the death trough)**, 586/276, 571/260, 593/271, 600/277, 586/303, 591/303, **596/300**. Cases are **−9.1 %** from the post-dump maximum (656 on 17 Aug) and **+22.4 %** off the 28 August trough; deaths are **−18.3 %** from theirs (367 on 16 Aug) and **+13.6 %** off the 5 September trough. The last six readings for cases (571, 593, 600, 586, 591, 596) span **±2.5 %** — a genuinely settled shelf.

### 3.3 Growth rate, doubling/halving time, Rt

Log-linear regression of log(daily incidence) on time, day-of-week-adjusted series, all windows ending at the anchor (2026-09-12):

| metric | window | *r*/day | 95 % CI | Td / Th | Rt (15.3/9.3) | Rt (14/9) | Rt (12/5.2) |
|---|---|---|---|---|---|---|---|
| cases | 10 d | −0.0119 | −0.0370 … +0.0131 | 58.1 d halving | 0.83 | 0.84 | 0.86 |
| cases | 14 d | +0.0077 | −0.0125 … +0.0279 | 90.1 d doubling | 1.12 | 1.11 | 1.10 |
| cases | **21 d** | **+0.0091** | −0.0023 … +0.0205 | 76.4 d doubling | **1.15** | 1.13 | 1.11 |
| cases | 28 d | +0.0023 | −0.0065 … +0.0111 | 300 d doubling | 1.04 | 1.03 | 1.03 |
| cases | 35 d | −0.0024 | −0.0091 … +0.0043 | 290 d halving | 0.96 | 0.97 | 0.97 |
| cases | 42 d | −0.0001 | −0.0052 … +0.0051 | flat | 1.00 | 1.00 | 1.00 |
| deaths | 10 d | **+0.0173** | −0.0374 … +0.0719 | 40.1 d doubling | **1.29** | 1.26 | 1.23 |
| deaths | 14 d | +0.0113 | −0.0263 … +0.0490 | 61.3 d doubling | 1.18 | 1.17 | 1.14 |
| deaths | 21 d | +0.0076 | −0.0105 … +0.0258 | 91.0 d doubling | 1.12 | 1.11 | 1.09 |
| deaths | 28 d | −0.0029 | −0.0150 … +0.0092 | 242 d halving | 0.96 | 0.96 | 0.97 |
| deaths | 35 d | −0.0079 | −0.0164 … +0.0007 | 88.0 d halving | 0.88 | 0.89 | 0.91 |
| deaths | 42 d | −0.0049 | −0.0114 … +0.0015 | 140 d halving | 0.93 | 0.93 | 0.94 |

**Not one CI excludes zero anywhere in this table.** That is itself the finding: nine days ago the death 28- and 35-day CIs excluded zero on the downside, and today the whole estimate set is statistically indistinguishable from flat. The case 21-day rate is now **+0.0091/day (Rt 1.15)** — the strongest positive reading since early August — but its CI runs from −0.0023 to +0.0205, so it will not carry a `reacceleration` call on its own.

**Renewal-equation Rt** (Cori 2013, 7-day windows, day-of-week-adjusted, gamma GI 15.3/9.3):

| window ending | Rt cases | Rt deaths |
|---|---|---|
| 2026-08-02 | 1.07 | 1.01 |
| 2026-08-09 | 1.03 | 1.03 |
| 2026-08-16 | 1.10 | 1.20 |
| 2026-08-23 | 0.95 | 0.95 |
| 2026-08-30 | 0.86 | 0.84 |
| 2026-09-06 | 1.04 | 0.91 |
| **2026-09-12 (anchor)** | **1.06** | **1.05** |

**Reading.** The case Rt has been at or just above 1 for three consecutive windows (1.04, 1.06). The death Rt has crossed 1 for the first time since 16 August. Both series now sit on the same side of the threshold, and only just.

**Trajectory of the Rt proxy across eight rounds:** ~1.5–2.1 (2026-07-28) → 1.07–1.38 (08-04) → 1.05–1.27 (08-11) → 1.21–1.50 (08-18) → 1.06–1.07 (08-25) → 0.79–0.88 (09-01) → 0.95–1.14 (09-08) → **1.04–1.15 on 14–21 d, 1.06 on the renewal estimator (09-15)**. Four rounds of oscillation inside a 0.8–1.2 band with no escape in either direction — which is exactly the multi-phase, oscillating behaviour Roosa et al. (2020) document for the 2018–20 DRC epidemic, and the reason `continued_trend` retains substantial weight.

### 3.4 Change-point scan (Texier et al. 2016)

Single-break piecewise log-linear fit on the day-of-week-adjusted series, minimum segment 7 days, all windows ending 2026-09-12:

| metric | window | single *r* | best break | *r* before | *r* after | F(2, n−4) |
|---|---|---|---|---|---|---|
| cases | 21 d | +0.0091 | 2026-09-03 | −0.0004 | −0.0119 | 1.17 |
| cases | **28 d** | +0.0023 | **2026-08-27** | **−0.0447** | **+0.0046** | **4.40** |
| cases | 35 d | −0.0024 | 2026-08-19 | +0.0104 | +0.0096 | 4.87 |
| cases | 42 d | −0.0001 | 2026-08-19 | +0.0195 | +0.0096 | 5.34 |
| cases | 49 d | +0.0005 | 2026-08-19 | +0.0111 | +0.0096 | 4.26 |
| deaths | 21 d | +0.0076 | 2026-09-01 | +0.0555 | +0.0362 | 3.16 |
| deaths | **28 d** | −0.0029 | **2026-08-27** | **−0.0511** | **−0.0010** | 2.13 |
| deaths | 35 d | −0.0079 | 2026-09-04 | −0.0196 | −0.0083 | 2.79 |
| deaths | 42 d | −0.0019 | 2026-08-19 | +0.0127 | +0.0037 | 2.42 |
| deaths | 49 d | −0.0005 | 2026-08-19 | +0.0192 | +0.0037 | 4.73 |

**What this says, precisely.** On the 28-day case window the best break is **27 August**, with a steeply negative segment before (−0.0447/day) and a flat-to-positive segment after (+0.0046/day), F = 4.40 against ≈3.2–3.5 for p ≈ 0.05 — the decline of 17–27 August is **over and dated**, and nothing has replaced it. On the 35-, 42- and 49-day windows the break sits at **19 August** and **both segments are positive** while the single-line fit is flat or negative: the arithmetic signature of a **level step down** around 19–27 August inside an otherwise gently rising series. Last round's scan said exactly this and put the post-break slope at +0.0102/day; nine more days have confirmed it at +0.0096/day, unchanged. The 21-day case window now finds only a weak break (F = 1.17) with both segments near zero — i.e. **the last three weeks contain no detectable change point at all**, which is the formal statement of "a settled shelf".

For deaths, the 28-day break at 27 August separates a steep fall (−0.0511/day) from a **flat** segment (−0.0010/day) — the death decline stopped at the end of August. The 21-day death window finds a break at 1 September with **both segments strongly positive** (+0.0555 then +0.0362/day), F = 3.16: a rising death series over the last three weeks. This is the single largest change from the prior round, where the death post-break slope was −0.0381/day.

### 3.5 Confounder / reporting-artifact assessment

**Question 1: is the North Kivu acceleration real?** Four tests, and all four say yes.

| test | result | verdict |
|---|---|---|
| **Laboratory yield, North Kivu** (matched laboratory days 7–10 Sep vs 31 Aug–3 Sep) | positives **102 → 143 (+40.2 %)** on samples **620 → 586 (−5.5 %)**; positivity **16.5 % → 24.4 %** | **Real.** More positives on fewer tests cannot be produced by scaling up case-finding |
| **Confirmations** | matched Mon–Sat block **164 → 230 (×1.402)**; province share 32.5 % → 44.7 %; exceeded Ituri on 9, 10 and 11 Sep | **Real** |
| **WHO's independent 21-day comparison** (report 17, data as of 6 Sep) | North Kivu **293 → 432 confirmed cases (+47.4 %)** and **224 → 253 confirmed deaths (+12.9 %)** between the two 21-day periods; provincial share of new cases 16.7 % → 25.9 %; "North Kivu is experiencing a marked and sustained increase, **reaching its highest incidence since the start of the outbreak**" | **Real, and independently sourced** |
| **Bed demand** (`pharma_summary.json`) | CTE/CT occupancy **139.0 % (11 Sep) → 150.0 % (12 Sep)**, 342 patients, **49 % cared for outside CTE**, **no bed available at Butembo or Katwa** | **Real, and the province is under-resourced relative to its transmission** |

Last round's caution — that North Kivu's late-August laboratory block was anomalously low (positivity 4.0 % on 30 Aug) and part of the early-September jump was that unwinding — has now been overtaken: the province has run four further weeks of rising positivity on flat-to-falling throughput, and WHO's independent 21-day arithmetic agrees within a few points. The unwind explanation is retired.

**Question 2: is the Ituri decline real?** Yes, and on the mirror-image test.

| test | result |
|---|---|
| Laboratory yield, Ituri (matched days) | positives **208 → 173 (−16.8 %)** on samples **1,156 → 1,223 (+5.8 %)**; positivity **18.0 % → 14.1 %** |
| Confirmations | matched Mon–Sat block **310 → 250 (×0.806)**; share 61.5 % → 48.6 % |
| WHO 21-day (report 17) | Ituri **1,356 → 1,108 cases (−18.3 %)**; share of new cases 77.1 % → 66.5 % |
| Bed demand | 476 patients for 1,015 beds — **46.9 % occupancy**, falling |

A fall in positives on *more* tests is a real fall. Ituri is genuinely receding.

**Question 3 — and this is the one that matters most this week: is the death rise real?** **Probably only half of it.** The decomposition is decisive:

| matched Mon–Sat block | 31 Aug – 5 Sep | 7–12 Sep | ratio |
|---|---|---|---|
| community post-mortem-swab confirmed deaths | 171 | 170 | **0.994** |
| intra-treatment-centre confirmed deaths | 54 | 79 | **1.463** |
| total | 225 | 249 | 1.107 |

**The entire increase is intra-CTE; the community channel did not move at all.** Community post-mortem swabs are the *leading edge* of this outbreak — roughly two-thirds of confirmed deaths — and the channel least sensitive to case-management throughput. Two mechanisms compete for the intra-CTE jump:

- **Reclassification / backfill (artifact).** The block of Ituri treatment-centre deaths carried as "**to be allocated**" by health zone has grown steadily: 280 (24 Aug) → 314 (29 Aug) → 329 (30 Aug) → 339 (31 Aug) → 345 (1 Sep) → 354 (3 Sep) → 361 (4 Sep) → 366 (5 Sep) → **387 (7 Sep) → 408 (8 Sep)**. On **8 September** INSP recorded **24 intra-CTE deaths, 21 of them in Ituri explicitly "pending allocation by health zone"** — a one-day cluster four times the recent Ituri daily average. Intra-CTE deaths also ran 79 in the block 24–29 August, 54 in 31 Aug–5 Sep and 79 again in 7–12 Sep: an oscillation, not a trend.
- **Genuine lagged mortality (signal).** North Kivu's own confirmed deaths rose 224 → 253 (+12.9 %) across WHO's two 21-day windows, its CFR stands at **61.9 %** (from 65.4 % on 7 Sep — falling because more living cases are finally being found), and 342 patients are held at 150 % occupancy with half of them outside a standards-compliant CTE. The case rise of the first week of September is due in the death series at exactly this point.

**Both are operating.** The honest statement is that the death week ending 13 September is **probably 4–8 % hot**, and the artifact-resistant death signal is "flat, with a real but smaller upward tilt inherited from the North Kivu case rise". That judgement is what keeps `reacceleration` for deaths at +1 below the raw simulation output in §3.8.

**Artifact risks still live, and their direction.**

- **Downward (the rise is understated) — dominant this week.**
  - **A whole Ituri health zone stopped reporting inside the +1 window.** Radio Okapi and Congo Quotidien (both 14 Sep) report that doctors, nurses, hygienists and community health workers in **Damas health zone (Djugu, Ituri) suspended all Ebola response activities from Monday 13 September** over three months of unpaid risk bonuses and PPE supply — *patient care, treatment-site upkeep, contact tracing, safe and dignified burials and prevention awareness*, with resumption made conditional. Ambulance and vehicle drivers in the same area had already stopped for four days the previous week. This mechanically suppresses both Ituri cases and Ituri community deaths in the week ending 20 September and then unwinds.
  - **Post-mortem swab coverage is falling in Ituri.** Death alerts vs burials vs swabs: 92/79/67 (7 Sep), 75/62/51 (8 Sep), 96/77/65 (9 Sep), **95/71/54 (10 Sep, 74.7 % burial coverage)** — INSP attributes 14 unswabbed bodies at **Fataki and Mandima** to "absence of teams and lack of inputs". On 12 September only **two of five bodies intercepted at Ituri points of control (40 %)** were swabbed.
  - **North Kivu is under-testing its own transmission**: ~140 samples/day for a province with 16 affected health zones, 150 % bed occupancy and 24.4 % positivity. Community alert notification ran **210/450 expected (46.6 %) on 9 Sep, 394/450 (87.5 %) on 10 Sep, 241/450 (53.5 %) on 11 Sep and 174/450 (38.6 %) on 12 Sep**; its community-engagement (CREC) actors have been **unpaid for more than three months** and INSP lists their demotivation as a persistent challenge.
  - **Whole provinces are not reporting.** Sud-Ubangi transmitted **no** alert data on 11 or 12 September and appears in none of the point-of-entry, IPC, case-management, risk-communication or logistics sections; Bas-Uélé transmitted no logistics data on either day and its case-management completeness was **38 % (5/13)** on 12 September; South Kivu's point-of-entry completeness has been stuck at 55.5 % for a fortnight.
  - Alert **verification** collapsed to **64.9 % on 8 September** (1,389 of 2,140) before recovering to 85.8 %, 81.9 %, 86.2 % and 91.1 %.
- **Upward (the rise is overstated).**
  - The intra-CTE / unallocated-death mechanism above.
  - Harmonisation dumps are a demonstrated hazard (+369 cases on 22 July).
  - One clear laboratory anomaly: **Haut-Uélé analysed 236 samples on 10 September** for 6 positives (2.5 %) against 3–37 samples on every other day — a batch or backlog. Excluding it, the national matched laboratory block is **1,879 samples / 329 positives (17.5 %) against 1,884 / 335 (17.8 %)** — i.e. **nationally flat**, which is the cleanest single statement of the anchor regime.
  - Daily alert volume continues to swing (1,508 → 2,140 → 1,941 → 2,254 → 1,923 → 1,978), and point-of-entry completeness swung 71.1 % → 84.6 % → 88.0 % → 86.3 % → 88.9 % → 90.6 %.

### 3.6 Balance of forces

**Upward (toward `reacceleration`, and toward `plateau` at a higher level)**

- **The compositional arithmetic is now the dominant mechanism, and it is mechanical.** With Ituri at 48.6 % and falling ~10 %/week and North Kivu at 44.7 % and rising ~15 %/week, the national weekly ratio goes **1.018 → 1.033 → 1.047 → 1.060** across the four horizons *with both provincial rates held constant* — the national curve accelerates purely because its faster component is taking over. At the matched-block rates (Ituri ×0.806, NK ×1.402) the national ratio goes **1.085 → 1.162 → 1.231 → 1.287**, an unambiguous reacceleration by +2. This is why the simulation is a three-compartment model (§3.8) rather than a single national AR(1).
- **North Kivu's control system is failing at the margin, in the 2018–20 epidemic's worst geography.** Occupancy 150 % with no beds at Butembo or Katwa and 49 % of patients outside standards-compliant facilities; UN deputy special representative Damien Mama appealing from Beni on 11 September for **a treatment centre in each of the province's 16 affected health zones**, citing ~68 % lethality and warning explicitly that **"the epicentre could shift from Ituri to North Kivu if the epidemiological curve keeps rising there"** (Congo Quotidien, 13 Sep). The anchor week's confirmations spread across Katwa, Beni, Butembo, Kalunguta, Lubero, Masereka, Musienene, Mutwanga, Vuhovi, Mabalako, Biena and Kyondo — the whole Beni–Butembo–Katwa corridor.
- **Health-worker infection at triage in North Kivu.** Radio Moto (Butembo, 14 Sep) reports **16 care providers infected in Katwa health zone since May, three dead**, with a treating doctor attributing them to first contact at reception rather than to treatment-centre practice — the classic amplification route.
- **An IDP amplification site has ignited.** Three confirmed cases at the **Plaine de Savo displacement site (Djugu, Ituri)**, which holds **more than 70,000 displaced people** five to ten to a shelter with, per the site committee, too few water containers for handwashing (Radio Okapi and Congo Quotidien, 13 Sep). Patients evacuated ~20 km to Fataki — one of the two zones already short of burial teams.
- **School transmission has materialised.** Four confirmed cases in two Bunia schools including one pupil death, with classes kept open (Congo Quotidien, 11 Sep); teachers at Mambasa petitioned on 5 September for suspension and were refused; parents at Nizi are withholding enrolment. The nationwide teachers' strike that had blunted the 1 September reopening **was suspended around 14 September**, so full attendance effects land at **+2 to +4**.
- **Peripheral ignition continues and has lengthened its reach**: Kayna (North Kivu) on 4 September, **Bulu (Sud-Ubangi) on 10 September** — a seventh province roughly 1,500 km from the epicentre, reached by river and road. INSP's key messages now call for preparedness in "the provinces of the Fluvial Corridor and the other at-risk provinces".
- **Movement is undiminished**: 180,000–270,000 travellers recorded daily at points of entry and control across the affected provinces.
- **Contact tracing is at, not above, threshold, and weakest where growth is**: national follow-up 88.3 % (7 Sep), 86.5 % (8 Sep), **84.4 % (9 Sep, below threshold)**, 87.6 % (10 Sep), 87.5 % (11 Sep); North Kivu 84.3–87.6 %, Haut-Uélé collapsing to **70.7 % on 12 September**, Tshopo to 72.9 % on 10 September.

**Downward (toward `continued_trend` and `peak_decline`)**

- **Ituri — still 78.0 % of cumulative cases — is genuinely receding on an artifact-resistant measure.** Positivity 18.0 % → 14.1 % on more samples; WHO's independent 21-day comparison −18.3 %; bed occupancy down to 46.9 % of 1,015 beds; nine health zones nationally reported no confirmed case in the 21 days to 6 September (Adja, Kambala and Mahagi in Ituri; Goma; Lubunga, Tshopo and Wanie-Rukula; Miti-Murhesa; Buta).
- **Sixteen weeks elapsed in the original hotspots.** Bunia, Rwampara, Mongbwalu and Nizi have sustained transmission since mid-May; some local depletion and behaviour change is what the zone-level Ituri declines look like.
- **Therapeutics arrived inside the anchor week.** The INRB team began **prophylactic and specific treatment at the Isiro CTE (Haut-Uélé) on 12 September**, with providers briefed and informed consent obtained for the addition of a new molecule; 119 people in Tshopo have received experimental treatment (14 confirmed cases, 105 post-exposure prophylaxis) with 68 completed courses; 11 high-risk contacts under prophylaxis in Bas-Uélé.
- **Ervebo reaches the epicentre for the first time on the day of this forecast.** Vaccinator and sensitiser training in Ituri completed; **frontline-personnel vaccination was scheduled to begin at Bunia on 15 September**. Heavily discounted: the campaign remains confined to frontline workers, only 2,153 of 11,703 Tshopo targets (18.4 %) are vaccinated, Buta is in **stockout with vaccination suspended**, and Ervebo's protection against *Bundibugyo* virus is unestablished (WHO's Director-General: "we do not know whether it is effective against Bundibugyo"; `other_findings_summary[53]` logs outlets disagreeing on whether it is ineffective or merely unproven). No effect on the national curve within four weeks.
- **Response capacity keeps growing**: 25 active laboratories (from 22 a week earlier) with >3,180 samples/day capacity against ~470 used; new laboratory capacity at Lita, with more planned for Rwampara, Fataki, Bambu-Mine, Boga and Mambasa; the **CTE Meteo at Kisangani officially launched 10 September** and scored 90.3 % on its IPC assessment; CTE Bafwasende under construction; Matanda (Katwa) CTE under construction with community demand for it (Radio Moto, 8 Sep).
- **Roosa et al. (2020)**: once the 2018–20 DRC epidemic entered a genuine decline phase it ran roughly nine weeks. If Ituri is in one, it has further to run — and Ituri is still the larger half of the curve.
- **Government position**: the 98th cabinet council (13 Sep) urged response teams to "maintain the reported downward trend", with an interim financial report on treasury funds and accountability measures under consideration — a political commitment, discounted here as such.

### 3.7 Operational definition of the four regimes at this anchor

The anchor regime for **cases** is **g₀ = 1.02/week (ln = +0.0198; *r* ≈ +0.0028/day; Rt ≈ 1.05): a settled high shelf of ~580–600 confirmed cases/week with a mild upward tilt.** g₀ is taken from the matched 7-day ratio (1.059), the 14-day ratio (1.057) and the nowcast WoW (0.994), and deliberately sits below the 7-day figure because the 21-day ratio is 0.955 and the four matched laboratory days are nationally flat.

The anchor regime for **deaths** is also **g₀ = 1.02/week**: the decline that ran from 16 August to 5 September has **ended**, the last three weekly ratios are 0.894 → 1.022 → 1.047, and the artifact-resistant community-death channel is exactly flat (0.994) — so the underlying regime is "flat, tilting up", not "rising at 11 %".

Classification is on the **two-week centred weekly growth at the horizon endpoint**, ĝ_k = exp(½(ln I_{k+1} − ln I_{k−1})), together with the level departure from the counterfactual continuation of g₀, Δ_k = ln I_k − ln I_0 − k·ln g₀. A substantial change must **persist into the following week** (the simulation runs to +6 so the +4 classification can test +5 and +6) or must already have moved the level far off the counterfactual — which is exactly what makes paths that rise then fall back, or fall then recover, net to `plateau`, as the task requires.

| regime (cases) | operational threshold | implied *r*, Rt (GI 15.3/9.3) | meaning at this anchor |
|---|---|---|---|
| `continued_trend` | 0.946 ≤ ĝ ≤ 1.100 **and** \|Δ\| ≤ 0.22 | *r* ∈ −0.008 … +0.014/d; Rt ≈ 0.89–1.23 | the shelf holds — ~550–650 confirmed cases/week, Ituri's fall and North Kivu's rise still cancelling |
| `reacceleration` | ĝ > 1.122 with growth persisting into the next week, **or** Δ > +0.30 with ĝ ≥ 1.02 | *r* ≥ +0.016/d; Rt ≥ ~1.28 | North Kivu's growth outruns Ituri's decline and the national curve turns up markedly |
| `peak_decline` | ĝ < 0.928 with the decline persisting, **or** Δ < −0.30 with ĝ ≤ 0.99 | *r* ≤ −0.011/d; Rt ≤ ~0.85 | the 16 August peak finally consolidates: North Kivu is broken **and** Ituri keeps falling |
| `plateau` | everything else | — | the curve levels off at a level **materially different from** the continued-trend counterfactual — a step onto a new shelf, or an excursion that reverts |

Death bands are widened by that series' own volatility (weekly log-ratio sd **0.143** against **0.106** for cases over the six clean weeks w/e 2 Aug – 13 Sep, a ratio of 1.35): `reacceleration` ĝ > 1.159 sustained or Δ > +0.40; `peak_decline` ĝ < 0.898 sustained or Δ < −0.40; `continued_trend` 0.921 ≤ ĝ ≤ 1.129 and \|Δ\| ≤ 0.30; `plateau` otherwise.

**A note on `plateau`, stated plainly.** Because the case anchor is already near-flat, "incidence has levelled off relative to now" is close to the status quo, so `plateau` and `continued_trend` are neighbours. What survives in `plateau` is the genuine mechanism: **a level step — North Kivu adds 60–90 confirmed cases a week, the national curve moves onto a ~640–680 shelf and then goes flat** — or an **excursion that reverts**, of which the Damas health-zone reporting suspension from 13 September (suppress, then unwind) is a live, dated instance. Readers who prefer a single "the curve is not going to keep doing what it is doing now" number should read `any_substantial_change`, which is invariant to where exactly the plateau/continued boundary is drawn: the two band-width sensitivities in §3.8 move `plateau` between **0.05 and 0.36** while moving `reacceleration` and `peak_decline` by less than 0.01.

### 3.8 Quantitative anchoring (simulation) and the judgement adjustments applied

`2026-09-15_turning-point-forecast-full_sim.py`, 400,000 paths.

**Why three compartments this round.** The national curve is now the sum of two provincial curves of nearly equal size moving in opposite directions at similar magnitude. A single AR(1) on the national log-growth cannot represent the **compositional acceleration** that produces: as North Kivu's share rises, the national growth rate drifts toward North Kivu's own rate *even with both provincial rates held constant*. That drift is a mechanical consequence of the anchor composition, not a free parameter, so it is simulated rather than assumed. Compartments are seeded from the matched Mon–Sat block rescaled to the 582-case nowcast: **Ituri 48.6 %, North Kivu 44.7 %, Rest 6.7 %**.

**Compartment drifts** (weekly log-growth, drawn once per path, then AR(1) with φ = 0.35):

| compartment | δ (per week) | anchoring evidence |
|---|---|---|
| Ituri | N(−0.080, 0.060) | matched block ln(0.806) = −0.216; WHO 21-day −18.3 % ≈ −0.065/wk; central −7.7 %/wk |
| North Kivu | N(+0.140, 0.090) | matched block ln(1.402) = +0.338; WHO 21-day +47.4 % ≈ +0.129/wk; central +15 %/wk, wide |
| Rest (Haut-Uélé, Tshopo, Bas-Uélé, Sud-Ubangi) | N(0.000, 0.080) | Haut-Uélé matched 0.963; the others sporadic |

Plus two regime-switch hazards representing the named operational mechanisms: **North Kivu's growth is broken** at 12 %/week (Matanda and Musienene CTEs, the UN appeal, the 1,500 extra beds being sought), after which δ_N ~ N(−0.020, 0.060); and **Ituri's decline stalls** at 15 %/week (Damas suspension, Savo IDP site, school transmission, falling swab coverage), after which δ_I ~ N(+0.010, 0.060).

**Artifact hazards**, sized from documented events in this series: harmonisation/backfill 6 %/week at +0.10 log; provincial suppression 12 %/week at −0.07 log with 65 % unwinding the next week (the mechanism that generates excursion-and-return `plateau` paths — Damas being the live instance); new-focus ignition 10 %/week at +0.05 log, persistent (Kayna 4 Sep, Bulu 10 Sep, Savo). Death-specific: retrospective attachment 10 % at +0.07 (the 408 unallocated Ituri deaths); swab-access suppression 15 % at −0.08 with 60 % unwind (14 bodies unswabbed at Fataki/Mandima; 40 % swab coverage at Ituri control points on 12 Sep).

**Variance budget — solved, not assumed.** The innovation sd is calibrated by fixed-point iteration so the simulated *reported* national series reproduces this series' weekly log-ratio spread. Targets: **0.125 for cases, 0.165 for deaths** — a little above the six clean weeks w/e 2 Aug – 13 Sep, whose weekly log-ratios have sd **0.106 for cases and 0.143 for deaths** — to leave room for artifact weeks that have not occurred lately, and far below the spread over the nine weeks that include the 22 July harmonisation dump. Solution: σ = 0.1525 per compartment, σ_d = 0.1503, giving realised national sd **0.122 / 0.166**.

**Deaths** are a lagged convolution of the artifact-free national case path (weights **0.50/0.32/0.18** at 1/2/3-week lags — a *compressed* lag, because **68 % of confirmed deaths in the anchor week were community post-mortem swabs**, i.e. the death *is* the detection event) plus a small catch-up term (+0.020/week decaying with a 3-week half-life). This enforces the case-to-death lag structurally, which is why the simulated death change probabilities come out below the case ones at every horizon with no hand correction.

**Base run:**

| | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| cases: continued / plateau / peak / reacc | 0.501 / 0.171 / 0.104 / 0.223 | 0.392 / 0.197 / 0.122 / 0.290 | 0.297 / 0.215 / 0.147 / 0.341 | 0.236 / 0.231 / 0.160 / 0.373 |
| cases: any_substantial_change | **0.499** | **0.610** | **0.703** | **0.764** |
| deaths: continued / plateau / peak / reacc | 0.583 / 0.166 / 0.093 / 0.159 | 0.477 / 0.165 / 0.118 / 0.240 | 0.378 / 0.170 / 0.137 / 0.315 | 0.305 / 0.180 / 0.149 / 0.365 |
| deaths: any_substantial_change | **0.417** | **0.523** | **0.622** | **0.695** |

**Sensitivity envelope (`any_substantial_change`, +1..+4):**

| scenario | cases | deaths |
|---|---|---|
| **base** | **0.50 0.61 0.70 0.76** | **0.42 0.52 0.62 0.69** |
| North Kivu control likely (p = 0.30/wk) | 0.49 0.59 0.68 0.74 | 0.41 0.51 0.61 0.68 |
| North Kivu control unlikely (p = 0.04/wk) | 0.50 0.62 0.71 0.78 | 0.42 0.53 0.63 0.71 |
| North Kivu drift half (+0.07/wk) | 0.48 0.58 0.67 0.74 | 0.41 0.51 0.60 0.67 |
| North Kivu drift at WHO 21-day (+0.129) | 0.49 0.60 0.70 0.76 | 0.42 0.52 0.62 0.69 |
| **North Kivu drift at matched block (+0.30)** | **0.67 0.77 0.83 0.87** | **0.47 0.60 0.72 0.79** |
| Ituri decline at WHO 21-day (−0.065) | 0.50 0.61 0.70 0.76 | 0.42 0.52 0.62 0.70 |
| Ituri decline at matched block (−0.20) | 0.52 0.63 0.73 0.79 | 0.42 0.52 0.62 0.70 |
| Ituri stall likely (p = 0.30/wk) | 0.50 0.62 0.71 0.77 | 0.42 0.53 0.63 0.70 |
| **no compartment split (all drift 0)** | **0.46 0.56 0.66 0.72** | 0.41 0.51 0.60 0.67 |
| artifacts off | 0.49 0.59 0.69 0.75 | 0.41 0.51 0.61 0.69 |
| quieter / noisier weeks (σ ×0.7 / ×1.35) | 0.40 0.50 0.59 0.67 / 0.60 0.72 0.80 0.84 | 0.26 0.34 0.45 0.55 / 0.56 0.67 0.75 0.80 |
| stronger / weaker persistence (φ 0.55 / 0.15) | 0.52 0.64 0.74 0.80 / 0.47 0.58 0.67 0.73 | 0.42 0.54 0.64 0.72 / 0.41 0.51 0.61 0.68 |
| tighter / looser continued band | 0.65 0.77 0.83 0.87 / 0.38 0.46 0.56 0.63 | 0.60 0.71 0.79 0.83 / 0.30 0.40 0.51 0.59 |
| death gap closed (gap₀ = 0) | ≈ unchanged | 0.41 0.52 0.61 0.69 |
| death lag longer (0.35/0.35/0.30) | ≈ unchanged | 0.39 0.49 0.60 0.68 |

Composition envelope for cases across all scenarios: `continued_trend` 0.13–0.62, `reacceleration` **0.14–0.60**, `peak_decline` 0.05–0.23, `plateau` 0.05–0.35 (the last driven almost entirely by where the continued/plateau boundary is set, as noted in §3.7). Two scenarios bracket the whole forecast: **"no compartment split"** (0.46 0.56 0.66 0.72, `reacceleration` 0.14–0.26) is what the world looks like if the provincial handover is an illusion; **"North Kivu drift at matched block"** (0.67 0.77 0.83 0.87, `reacceleration` 0.49–0.60) is what it looks like if the last six days' provincial rates persist. The base run sits deliberately nearer the former.

**Judgement adjustments applied on top of the simulation:**

- **`reacceleration` trimmed for cases at +1 (0.223 → 0.21) and raised slightly at +3/+4 (0.341/0.373 → 0.35/0.39).** At +1 the curve would have to break out of a shelf that has held within ±2.5 % for six days *and* persist into +2, which the classifier requires; the matched 6-day national ratio is only 1.020 and the four matched laboratory days are nationally flat (positives ×0.98 on flat throughput). At +3/+4 the compositional crossover — North Kivu passing Ituri and pulling the national rate toward its own — is close to arithmetically forced unless the province is broken, and the AR(1) cannot represent the 150 % occupancy, the unpaid community workforce, the Katwa triage infections or the UN's explicit warning.
- **`plateau` raised slightly for cases (0.171/0.197/0.215/0.231 → 0.18/0.20/0.22/0.23).** The concrete level-shift scenario — North Kivu adds 60–90 cases/week, the national curve steps onto a ~640–680 shelf and flattens — is a real change in shape that the generous ±0.22 log band partly absorbs into `continued_trend`; and the Damas suspension is a dated, live excursion-and-revert generator. Raised toward, but far short of, the tighter-band sensitivity (0.32–0.36).
- **`peak_decline` trimmed for cases (0.104/0.122/0.147/0.160 → 0.09/0.11/0.13/0.15).** A *national* sustained steepening decline now requires North Kivu to be broken **and** Ituri to keep falling, simultaneously, within four weeks, while North Kivu's occupancy is rising through 150 % and the response there is being delivered by people unpaid for three months. The deterministic check makes the point: **Ituri −10 %/wk with North Kivu merely flat** gives a national WoW of only 0.951–0.959 — a *shallow* decline that classifies mostly as `plateau`, not `peak_decline`. Not trimmed further, because Ituri's decline is real and artifact-resistant and the "North Kivu control likely" scenario puts `peak_decline` at 0.14–0.23.
- **`continued_trend` held close to the simulation** (0.501/0.392/0.297/0.236 → 0.52/0.40/0.30/0.23) and remains the **modal single regime at +1 and +2**.
- **Deaths trimmed at every horizon (0.42/0.52/0.62/0.69 → 0.40/0.51/0.61/0.68), with the composition re-weighted.** The simulation treats the observed death rise as signal; §3.5 establishes that **the entire matched-block increase is intra-CTE (54 → 79) while the community post-mortem-swab channel is exactly flat (171 → 170)**, against an Ituri unallocated-death block that grew 366 → 387 → 408 in three days and a single 8 September day carrying 21 Ituri intra-CTE deaths "pending allocation". Part of the turn the simulation projects forward has therefore already happened as reclassification. `reacceleration` for deaths trimmed hardest at +1 (0.159 → 0.14) for that reason; `plateau` held at 0.17/0.17/0.18/0.18 because swab-access suppression and its unwind are the most likely single source of a death excursion that reverts; `peak_decline` held at 0.09/0.11/0.13/0.15.
- **Deaths held below cases at every horizon** (0.40 < 0.48, 0.51 < 0.60, 0.61 < 0.70, 0.68 < 0.77). The simulation already satisfies this structurally through the lagged convolution and the final numbers keep the margin.
- **No probability is 0.00 or 1.00 anywhere in the CSV.**

### 3.9 DRC — cases (final)

Anchor: **7,200 cumulative confirmed cases, 2026-09-12**; weekly incidence 640 (peak, w/e 16 Aug) → 563 → 516 → **586** → **≈582 (w/e 13 Sep, nowcast, ×0.994)**; rolling-7 **596**, within ±2.5 % for six straight days, **−9.1 %** below the 17 August post-dump maximum and **+22.4 %** above the 28 August trough; matched blocks 6-day **1.020**, 7-day **1.059**, 14-day **1.057**, 21-day **0.955**; *r* = **+0.0091/d over 21 days (CI −0.0023 … +0.0205)**, +0.0023/d over 28 days, −0.0024/d over 35 days — **no CI excludes zero at any window**; Rt proxy **1.15** on 21 days, renewal Rt **1.06**; the 21-day change-point scan finds **no detectable break** (F = 1.17), while the 28-day scan dates the August decline to a break at **27 August** with a flat-to-positive post-break slope (F = 4.40). Provincially: **Ituri 310 → 250 (×0.806), positivity 18.0 % → 14.1 % on 5.8 % more samples**; **North Kivu 164 → 230 (×1.402), positivity 16.5 % → 24.4 % on 5.5 % fewer samples**, now 44.7 % of the week and above Ituri on three of six days; Haut-Uélé flat (×0.963). WHO's independent 21-day comparison: national **1,665 vs 1,759 (−5.3 %)**, Ituri 1,356 → 1,108, North Kivu 293 → 432, Haut-Uélé 100 → 114. **State: a settled high shelf with a mild upward tilt, produced by a real Ituri decline and a real, faster North Kivu acceleration that are currently cancelling — and whose cancellation is arithmetically temporary.**

| horizon | continued_trend | plateau | peak_decline | reacceleration | any_substantial_change |
|---|---|---|---|---|---|
| +1 (2026-09-20) | **0.52** | 0.18 | 0.09 | 0.21 | **0.48** |
| +2 (2026-09-27) | **0.40** | 0.20 | 0.11 | 0.29 | **0.60** |
| +3 (2026-10-04) | 0.30 | 0.22 | 0.13 | **0.35** | **0.70** |
| +4 (2026-10-11) | 0.23 | 0.23 | 0.15 | **0.39** | **0.77** |

`continued_trend` — the shelf simply holds — is the modal single regime at +1 and +2. From +3 onward `reacceleration` leads, driven by the compositional crossover rather than by any assumed change in either province's own rate. Against the 2026-09-08 prior (0.52 / 0.61 / 0.68 / 0.73) the total is slightly **lower at +1** (the curve has visibly settled, so "no substantial change next week" is more likely than it was) and slightly **higher at +3/+4** (the handover has advanced from "beginning" to "nearly complete"). `reacceleration` moves 0.28/0.31/0.34/0.36 → 0.21/0.29/0.35/0.39: down at the short horizons, up at the long ones — a steepening of the same story.

### 3.10 DRC — deaths (final)

Anchor: **3,475 cumulative confirmed deaths, 2026-09-12** (CFR **48.3 %**); weekly 367 (peak, w/e 16 Aug) → 302 → 270 → **276** → **≈289 (w/e 13 Sep, nowcast, ×1.047)**, with ratios **0.823 → 0.894 → 1.022 → 1.047** — a decline that decelerated, stopped and reversed; rolling-7 bottomed at **264 on 5 September** and reached **300 on 12 September (+13.6 %)**, still **−18.3 %** below the 16 August peak; matched blocks 7-day **1.136**, 14-day **0.962**, 21-day **0.846**; *r* = **+0.0173/d over 10 days, +0.0113/d over 14, +0.0076/d over 21**, all with CIs straddling zero, against −0.0029/d over 28 days; renewal Rt **1.05** (from 0.87 at the last anchor); the 21-day change-point scan finds a break at **1 September with both segments strongly positive** (+0.0555 then +0.0362/d, F = 3.16), and the 28-day scan a break at 27 August separating a steep fall (−0.0511/d) from a flat segment (−0.0010/d). **But the rise is compositionally suspect**: community post-mortem-swab deaths are **exactly flat (171 → 170, ×0.994)** while intra-treatment-centre deaths rose **54 → 79 (×1.463)**, against an Ituri "to be allocated" block growing **366 (5 Sep) → 387 (7 Sep) → 408 (8 Sep)** and a single 8 September day carrying 21 Ituri intra-CTE deaths pending allocation; intra-CTE deaths have oscillated 79 → 54 → 79 across three blocks. Ascertainment remains a violent lever in both directions: Ituri burial coverage fell to **74.7 % on 10 September** with 14 bodies unswabbed at Fataki and Mandima for want of teams, only **40 % of bodies intercepted at Ituri control points were swabbed on 12 September**, and the Damas health zone suspended safe and dignified burials from 13 September. **State: the decline has ended and the series is flat-to-rising, but roughly half the observed rise is intra-treatment-centre reclassification rather than transmission; the artifact-resistant community channel is flat.**

| horizon | continued_trend | plateau | peak_decline | reacceleration | any_substantial_change |
|---|---|---|---|---|---|
| +1 (2026-09-20) | **0.60** | 0.17 | 0.09 | 0.14 | **0.40** |
| +2 (2026-09-27) | **0.49** | 0.17 | 0.11 | 0.23 | **0.51** |
| +3 (2026-10-04) | 0.39 | 0.18 | 0.13 | **0.30** | **0.61** |
| +4 (2026-10-11) | 0.32 | 0.18 | 0.15 | **0.35** | **0.68** |

Held below cases at every horizon (0.40 < 0.48, 0.51 < 0.60, 0.61 < 0.70, 0.68 < 0.77). Against the prior (0.32 / 0.50 / 0.60 / 0.70) the total is **up sharply at +1** — because the death *anchor* changed regime, from a decline with CIs excluding zero to a flat-to-rising series, which makes the next endpoint far more likely to differ from "now" in either direction. `reacceleration` for deaths climbs steeply from +2 because that is when the North Kivu case rise of 7–12 September arrives in the death series, on a province with a 61.9 % CFR and 150 % bed occupancy.

---

## 4. Uganda — dynamics read

### 4.1 State

- Cumulative confirmed cases **20**; confirmed deaths **2** (CFR 10.0 %); 18 recoveries; **0** current admissions; **0** contacts under active follow-up, all 831 contacts listed having completed 21-day follow-up. 594 alerts verified, 3,525 persons tested, 5,465 travellers screened. Dashboard as-of **2026-07-28**, **"Updated 49 days ago"** — scraped this run, unchanged for seven weeks.
- **New confirmed cases 0 on every reported day from 2026-06-22 to 2026-07-28 — 37 consecutive reported zero-incidence days.** Last confirmed case **2026-06-21**; **86 days** to `forecast_date` (12.3 weeks), more than ten BDBV incubation periods.
- **Closed at both levels, and re-confirmed this week.** MoH declared the outbreak over 2026-07-28; **WHO's weekly external situation report 17 (data as of 6 September) lists Uganda's outbreak status as `ended`**, with no new confirmed case or death in the last seven days. `spread_summary.json` carries Uganda country-level `status: ended`.
- No growth rate, doubling time or Rt is estimable from 37 zero days. **State: quiescent, formally closed, verification window long expired.** The only salient regime change is `reacceleration` — renewed sustained reported transmission after a re-introduction.

### 4.2 Re-introduction hazard

**Base rate.** Zero detected cases in 12.3 weeks. A Jeffreys posterior mean for a Poisson weekly rate with 0 events in T weeks is 0.5/T = **0.041/week** (down from 0.044 last round); the rule-of-three 95 % upper bound is 0.24/week. Both over-state the current configuration — the chain was fully reconstructed and every contact cleared 21-day follow-up.

**Pressure that keeps it off the floor — and it went up again this week.**

- **The accelerating DRC province is the Uganda-facing one, and it is now the largest.** North Kivu is at its highest incidence of the outbreak, is 44.7 % of the national week and exceeded Ituri on three of six anchor days. Its anchor-week confirmations include **Mutwanga** (1 case on 11 Sep, 1 on 12 Sep), which `cross_border__poe_passengers__static.csv` maps to the **Mpondwe** crossing at **1,047 passengers/day (7,326/week)** — the second-busiest of the seven monitored DRC–Uganda crossings and the main Beni–Kasese corridor — and **Beni** (9 on 11 Sep, **14 on 12 Sep**, the province's largest single-zone count that day). This is a further week-on-week **increase** in exportation pressure on the exact corridor that feeds Uganda.
- **A documented undetected transit of Uganda by an infected traveller.** The Sud-Ubangi index case's reconstructed itinerary (Actualité.cd, 14 Sep) runs Kamanyola → **Rwanda → Uganda** → re-entry via Ituri → Bunia → Kisangani → Lisala → Sud-Ubangi, arriving 3 September and dying 5 September, with symptoms reported to have begun on the boat from Lisala. `other_findings_summary[52]` flags that the date of death varies by three days across outlets and the point of symptom onset by ~700 km, so it is **not** established that he was infectious while in Uganda — but the route itself is now documented, and it is the route.
- Other monitored crossings, DRC side: Kamango/Busunga 1,308/day, Mahagi/Goli 593, Aru/Vurra 566, Ariwara/Odramacaku 448, Boga/Ntoroko 264, Binza/Busanza 131. *(Static May 2026 snapshot of formal flow; informal crossings are WHO's stated residual pathway.)*
- WHO continues to assess the risk of spread to countries sharing land borders with the DRC as **high** (rapid risk assessment maintained 6 September).
- Quiescence is not extinction: the 2021 Butsili cluster was genomically linked to the 2018–20 North Kivu/Ituri outbreak — a flare-up from persistence in a survivor. Uganda has 18 survivors.

**Offsetting downward pressure, and it also went up.** Eighty-six case-free days; a fully cleared contact base; both the national and WHO verification windows completed; mobile laboratories at Bwera and Arua with <24 h sample transport. **Uganda tightened its border measures inside the window**: the education ministry now requires **21 days of supervised quarantine** for pupils arriving from DR Congo, with entry conditional on a written health-service certificate, and **bars pupils who cross the DRC–Uganda border daily** from attending Ugandan schools while transmission remains active (Radio Okapi, 13 Sep). Because this is a forecast of *reported* cases, strong detection raises both the probability that a true importation appears in the reported curve **and** the probability that it is contained fast.

**Upper anchor, and why it is rejected.** The WHO stochastic SEIRD study (*Lancet Infect Dis*, 25 Jun 2026) put the 12-week Uganda importation probability at **94.2 %**, i.e. 0.211/week. Under that hazard the observed 12 consecutive case-free weeks would have probability 0.789¹² = **0.061**. The same model projected ~8,210 DRC cases by September against 7,200 observed, so it runs hot. Retained as an upper bound, not as a working value.

**Assembled hazard.** Weekly probability of ≥1 newly reported confirmed case in Uganda ≈ **0.060**, up from 0.055 last round: seven more case-free days pull the base rate down (0.044 → 0.041), while North Kivu reaching its highest-ever incidence on the Beni–Mutwanga–Kasindi corridor, the documented Uganda leg of the Sud-Ubangi case's itinerary and Uganda's own alarmed schools directive push up; the upward argument is again the stronger, by a little. Conditional split of such an event: ~40 % establishes renewed sustained transmission in force at the horizon (`reacceleration`), ~48 % is an isolated case contained on detection so incidence nets back to flat (`plateau`), ~12 % a small cluster that visibly peaks and is extinguished inside the window (`peak_decline`). Because a chain seeded early persists, the **snapshot** probability of `reacceleration` accumulates across horizons — 1 − exp(−0.024 t) for t = 0.71, 1.71, 2.71, 3.71 weeks gives 0.017 / 0.040 / 0.063 / 0.085 — while the transient-blip probabilities stay roughly per-week.

### 4.3 Uganda — cases (final)

Anchor: **20 cumulative confirmed cases, 2026-07-28**; 0 new cases on 37 consecutive reported days; **86 days** since the last confirmed case; formally closed by the MoH (28 July) and by WHO (status `ended` in external situation report 17, data as of 6 September). **State: quiescent.**

| horizon | continued_trend | plateau | peak_decline | reacceleration | any_substantial_change |
|---|---|---|---|---|---|
| +1 (2026-09-20) | 0.95 | 0.02 | 0.01 | 0.02 | **0.05** |
| +2 (2026-09-27) | 0.92 | 0.03 | 0.01 | 0.04 | **0.08** |
| +3 (2026-10-04) | 0.90 | 0.03 | 0.01 | 0.06 | **0.10** |
| +4 (2026-10-11) | 0.87 | 0.03 | 0.01 | 0.09 | **0.13** |

One point higher than last round at +2 and +4, unchanged at +1 and +3. The extra week of quiescence argues for a cut; North Kivu reaching its highest-ever incidence directly on the Mpondwe/Kasindi corridor, Beni's 14 confirmations on 12 September, and the documented Uganda transit in the Sud-Ubangi case's itinerary argue for a rise. The rise wins narrowly, as it did last week.

### 4.4 Uganda — deaths (final)

Anchor: **2 cumulative confirmed deaths, 2026-07-28**; static since early June. WHO additionally carries 1 probable death (3 total on 21 total cases); the confirmed series is used, consistent with the DRC arm. **State: quiescent.**

| horizon | continued_trend | plateau | peak_decline | reacceleration | any_substantial_change |
|---|---|---|---|---|---|
| +1 (2026-09-20) | 0.97 | 0.01 | 0.01 | 0.01 | **0.03** |
| +2 (2026-09-27) | 0.96 | 0.01 | 0.01 | 0.02 | **0.04** |
| +3 (2026-10-04) | 0.94 | 0.02 | 0.01 | 0.03 | **0.06** |
| +4 (2026-10-11) | 0.92 | 0.02 | 0.01 | 0.05 | **0.08** |

Below cases at every horizon, and by roughly the CFR-times-lag factor: a death regime change requires a case first, then survival of the ~9.3-day onset-to-death delay, on Uganda's observed 10 % confirmed CFR.

---

## 5. Leading indicators to watch before the next round

**The one number that decides this forecast: North Kivu's share of national confirmations in the week ending 20 September.** It ran 32.5 % in the block 31 Aug – 5 Sep and 44.7 % in 7–12 Sep. If it crosses and holds above **50 %**, the compositional crossover has happened and `reacceleration` becomes the modal case regime from +2 rather than +3. If it falls back below **40 %**, the province has been contained and `peak_decline` returns as a live branch.

1. **North Kivu laboratory positivity.** The single most artifact-resistant series available: 16.5 % → 24.4 % on falling throughput. Above ~22 % on ≥140 samples/day confirms the acceleration; back below ~15 % on the same throughput would mean the September block was an anomaly.
2. **North Kivu bed occupancy and the share of patients outside CTE** (139 % → 150 %; 49 % outside). Matanda (Katwa) and Musienene coming on line would relieve it; occupancy above 150 % with no new beds means demand is outrunning capacity and reported cases are a floor.
3. **Ituri's daily confirmations and its laboratory positivity** (250/6 d; 14.1 %). Ituri is still ~49 % of the curve; nothing national can decline while North Kivu is growing unless Ituri keeps falling, and Ituri's fall is the only thing currently offsetting it.
4. **Whether the Damas health zone resumes.** The suspension from 13 September suppresses Ituri cases and community deaths in the week ending 20 September and then unwinds — the most likely single source of a spurious "decline then rebound" across +1 and +2. Watch also the four-day ambulance-driver stoppages and the Bule evacuation bottleneck.
5. **The community-vs-intra-CTE death split** (170 / 79) **and the Ituri unallocated-death block** (408 on 8 September). Community post-mortem-swab deaths are the leading edge; intra-CTE deaths plus the unallocated block are where reclassification lives. If community deaths stay flat while intra-CTE deaths rise again, the death "turn" is reclassification; if community deaths start rising, it is transmission.
6. **Post-mortem swab and burial coverage in Ituri** (74.7 % burial coverage and 54/95 alerts swabbed on 10 September; 40 % of intercepted bodies swabbed on 12 September). Both can move the death series without any change in transmission.
7. **The Plaine de Savo displacement site** (>70,000 people, 3 confirmed cases, inadequate WASH) and **Sud-Ubangi/Bulu** (38 contacts quarantined, no surveillance data transmitted at all). Either could add a new persistent focus; Sud-Ubangi's silence means its first onward-transmission signal will arrive late.
8. **School-age and paediatric confirmations in Bunia, Nizi, Katwa and Butembo.** Four confirmed cases in two Bunia schools on 11 September, classes kept open, and the teachers' strike suspended around 14 September — full attendance effects land at +2 to +4.
9. **WHO weekly external situation report 18.** Report 17 (data as of 6 September) is the newest in repo; its successor's 21-day comparison for the period ending 27 September will be the first authoritative independent read on whether the crossover happened.
10. **Uganda:** any confirmed case at all, specifically any alert at Mpondwe/Bwera or Ntoroko; whether the MoH dashboard is refreshed at all (unchanged for seven weeks); and whether the 21-day pupil quarantine generates detections.

## 6. Key uncertainties

- **The anchor week is a 6/7-day nowcast, and last round's nowcast was low.** The ×0.994 case and ×1.047 death headlines depend on a day-of-week imputation for Sunday 13 September. Last round the same construction under-predicted by 3.1 % (cases) and 7.0 % (deaths). Every conclusion above is checked against imputation-free matched blocks (×1.020 on Mon–Sat, ×1.059 on 7-day for cases), so the *direction* is robust; the *magnitude* is not, and a hot Sunday would put the case week nearer 600 and the death week nearer 300.
- **The compositional crossover is arithmetic, but the provincial rates that drive it are not stable.** Ituri's matched-block rate (−19 %/wk) and WHO's 21-day rate (−6.5 %/wk) differ by a factor of three; so do North Kivu's (+40 %/wk vs +13 %/wk). The base run uses values nearer the WHO figures; the "matched block" sensitivities show that taking the last six days literally would push `any_substantial_change` to 0.67–0.87 and `reacceleration` to 0.49–0.60.
- **Roughly half the death rise is probably reclassification.** The community post-mortem-swab channel is exactly flat while intra-CTE deaths rose 46 %, against a 408-strong unallocated-death block and a single day carrying 21 Ituri intra-CTE deaths "pending allocation". A future harmonisation could redistribute that block and move the death series sharply with no change in transmission whatever.
- **North Kivu's 61.9 % CFR means its reported curve is a floor.** Its community-alert notification ran 38.6–53.5 % of expected on 11–12 September and its community workforce is unpaid. If ascertainment there improves, reported cases will rise for reasons that are good news, and this forecast will score that as `reacceleration`.
- **`plateau` versus `continued_trend` is definition-sensitive** because the case anchor is near-flat. The band-width sensitivities move `plateau` between 0.05 and 0.36 while leaving `reacceleration` and `peak_decline` essentially untouched. `any_substantial_change` is the robust quantity.
- **Four weeks is beyond the evaluated operational horizon.** The in-repo rolling-origin evaluation concludes 21 days is the longest routinely supportable horizon for this series; +4 (29 days from the anchor) is therefore the least reliable column.
- **Uganda's anchor is 49 days stale.** The dashboard has not moved since 28 July. A re-introduction would most likely surface first in WHO or Africa CDC reporting, not in this file.
- **Regime, not level.** These are probabilities that the *shape* of the curve changes. They say nothing about how many cases or deaths there will be, about geographic spillover, or about under-ascertainment.

## 7. Self-check (run by `…_write_csv.py`; output `SELF-CHECK: PASS`)

- `continued_trend + any_substantial_change = 1` at all 16 (country, metric, horizon) cells — checked to ±0.01.
- `any_substantial_change = plateau + peak_decline + reacceleration` at all 16 cells — checked to ±0.01.
- All 80 probabilities in [0, 1]; none equal to 0.00 or 1.00.
- 40 rows per country (2 metrics × 5 events × 4 horizons); 80 rows total; header exact.
- `days_from_anchor` recomputed from `horizon_date − anchor_date` for every row; every `horizon_date` is a Sunday on or after `forecast_date`.
- Death `any_substantial_change` ≤ case `any_substantial_change` at every horizon for both countries.
- No monotonicity imposed across horizons; each cell is an endpoint comparison against the anchor trajectory defined in §3.7.
