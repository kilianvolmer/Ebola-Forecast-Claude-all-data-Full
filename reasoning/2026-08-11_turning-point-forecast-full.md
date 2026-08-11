# Turning-point / regime-change forecast — 2026 Bundibugyo virus disease outbreak (DR Congo; cross-border Uganda)

**forecast_date:** 2026-08-11 (Tuesday, run context)
**Output CSV:** `/home/user/Ebola-Forecast-Claude-all-data-Full/forecasts/turning_points/2026-08-11_full.csv` (80 rows = 2 countries × 2 metrics × 5 events × 4 horizons)
**Scripts (this run):**
- `/home/user/Ebola-Forecast-Claude-all-data-Full/reasoning/2026-08-11_turning-point-forecast-full_analysis.py` — series reconstruction and re-dating, weekly incidence, WoW ratios, log-linear *r*, doubling/halving time, Wallinga–Lipsitch Rt proxy, single-changepoint scan, Uganda quiescence hazard, horizon construction
- `/home/user/Ebola-Forecast-Claude-all-data-Full/reasoning/2026-08-11_turning-point-forecast-full_sim.py` — Monte-Carlo regime classifier (300k paths, 10 sensitivity scenarios)
- `/home/user/Ebola-Forecast-Claude-all-data-Full/reasoning/2026-08-11_turning-point-forecast-full_write_csv.py` — CSV emitter with the coherence self-check built in (prints `SELF-CHECK: PASS`)

This forecast estimates **P(the shape of the curve changes)** — a regime classification. It is **not** a forecast of case or death counts, of geographic spillover, or of under-ascertainment.

---

## 0. Headline changes from the 2026-08-04 prior

Two things changed, one of them a data-integrity finding that reverses the naive read.

**(a) The processed CSV's last row is mis-dated by one day, and one row is a bad scrape.** The row labelled `2026-08-08` carries 4,209 cases / 1,916 deaths. Those are exactly the figures INSP publishes in **situation report N°085 for the reporting day of 7 August 2026** (`spread_summary.json`, DRC record; Africa CDC executive brief 82, same reporting date, same pair, plus 828 recoveries which is also the CSV's recovered value). The arithmetic closes it: 4,209 − 3,973 (data of 4 Aug) = **236 = 80 (5 Aug) + 67 (6 Aug) + 89 (7 Aug)**, the three published daily confirmation counts. There is **no 8 August data anywhere in the repository**. Taken at face value the row implies 236 new cases over four days (59/day) and looks like a sharp deceleration; correctly dated it is 236 over **three** days (**78.7/day**), i.e. no deceleration at all. Separately, the row labelled `2026-08-06` (5 cases / 53 deaths / 3 recovered) is a mis-scrape from the INSP-PDF fallback path (`metadata.json` → `insp_gap_fallbacks`, `post_url` `sitrep-n084-mvebdb-06-08-2026`) — a cumulative count cannot fall from 3,973 to 5 — and is dropped.

**(b) The plateau the prior run identified as a "candidate, unconfirmed turning point" is now confirmed and three weeks old — but it has not converted into decline.** Weekly confirmed cases: 460 (wk ending 19 Jul) → 541 (26 Jul) → **540 (2 Aug)** → **407 over the five reported days 3–7 Aug = 81.4/day**. The 7-day rolling mean of adjusted daily incidence went 65.7 → 77.2 → 77.1 → **81.4/day**. The 21-day growth rate is **+0.0041/day (95% CI −0.0114 to +0.0196)** under allocation A and −0.0008/day under B — indistinguishable from zero — and the Rt proxy on that window is **1.06 (95% CI 0.83–1.33)**.

The consequence for this forecast is structural: **last week's leading *change* (plateau) has become this week's *baseline***. `continued_trend` now means "the high-level plateau persists", so probability mass moves out of `plateau` and into `continued_trend` at the near horizons, while `peak_decline` and `reacceleration` — the two ways a plateau can break — carry more of the change mass at the far horizons. `P(any_substantial_change)` for DRC cases therefore **falls at +1 (0.58 → 0.35)** and **rises at +4 (0.63 → 0.68)**. This is not a reversal of view; it is the same view one week further on, with the anchor regime re-baselined.

---

## 1. Sources

### 1.1 In-repo outbreak figures — every outbreak number below traces to one of these

| File | Content used | Latest date in file |
|---|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | DRC national cumulative confirmed cases / confirmed deaths / recoveries / suspects in isolation, daily | row label **2026-08-08** = data of **2026-08-07** (see §0a) |
| `data/processed/DRC_numerical_data_daily_metadata.json` | Provenance: INRB-UMIE/BDBV2026-Data `insp_sitrep/processed` CSVs with per-file blob SHAs and raw URLs; the `insp_gap_fallbacks` block that exposes the bad 2026-08-06 row and the empty 2026-08-07 fallback | — |
| `data/spread-summaries/spread_summary.json` (67 location records) | Country/province/health-zone status and last-confirmed-case dates; **data-dated** INSP sitrep N°080–085 and Africa CDC brief 77–82 national totals (this is what re-dates the anchor and fills 5–6 Aug) | **2026-08-07** |
| `data/context-summaries/context_summary.json` (180 records) | Reporting cadence (`report_history`), data-quality footnotes, harmonisation events, internal inconsistencies, WHO/INSP phase assessments | INSP **2026-08-08** (data of 7 Aug), Africa CDC 2026-08-07, WHO AFRO 2026-08-02 |
| `data/npi-summaries/npi_summary.json` (139 records) | Daily sample volumes and test positivity, alert management, contact follow-up, burials and post-mortem swabs, decontamination, PoE screening, strike status | data of **2026-08-07** |
| `data/pharma-summaries/pharma_summary.json` (58 records) | Bed capacity and occupancy, admissions/exits, intra-CTE mortality, trial enrolment, strike effects on admissions | data of **2026-08-07** |
| `data/processed/uganda/numerical_data_uganda_cases.csv` | Uganda daily new + cumulative confirmed cases (66 rows) | **2026-07-28** |
| `data/processed/uganda/numerical_data_uganda_numerical_values.csv` + `…_metadata.json` | Uganda snapshot: cumulative deaths, recoveries, admissions, contacts, testing, travellers; `dashboard_as_of_date` 2026-07-28, `dashboard_updated_relative` "Updated 10 days ago" | 2026-07-28 |
| `data/web_research/{effectiveness,acceptance,other_findings,flexible}_summary.json` | Contact-tracing coverage, responder-pay/strike episode, community resistance, source discrepancies, external Rt/growth estimates, Uganda declaration, WHO start-date revision | accessed **2026-08-11**, latest publication 2026-08-10 |
| `data/raw/bdbv2026_mobility_data/README_bdbv2026_mobility_data.md` + `data/cross-border-movements/processed/cross_border__poe_passengers__static.csv` | Uganda-bound point-of-entry passenger volumes, 7 monitored PoEs mapped to DRC health zones | `retrieved_on: 2026-05-18`; mirror `checked_at: 2026-07-27` (**unchanged this run**) |

**Reporting cadence verified.** `context_summary.json` `report_history` gives WHO AFRO report dates 2026-05-18, 05-24, 05-31, 06-07, 06-14, 06-21, 06-28, 07-05, 07-12, 07-19, 07-26, **08-02** — every one a **Sunday**. Week-ending = Sunday confirmed. INSP publishes daily (publication dates to 2026-08-08, i.e. data to 7 Aug); Africa CDC near-daily (reporting dates to 2026-08-07).

**Reconciliation on matching dates (WHO / national MoH over aggregators).** Every recent national figure used here appears in ≥2 in-repo records with the *same data date*:

| data date | cases / deaths | corroborating in-repo records |
|---|---|---|
| 2026-08-02 | 3,802 / 1,707 | processed CSV; INSP N°080 (`spread_summary.json`) |
| 2026-08-03 | 3,874 / 1,751 | processed CSV; INSP N°081 |
| 2026-08-04 | 3,973 / 1,801 | processed CSV; INSP N°082 (published 5 Aug) |
| 2026-08-05 | 4,053 / 1,850 | INSP N°083; Africa CDC brief 80 (1,851 in its provincial table — a 1-unit internal inconsistency INSP itself carries) |
| 2026-08-06 | 4,120 / 1,887 | INSP N°084; Africa CDC brief 81 |
| **2026-08-07** | **4,209 / 1,916** | INSP N°085; Africa CDC brief 82; processed CSV row mis-labelled 2026-08-08 |
| 2026-07-28 | 3,442 / 1,521 | DRC Ministry of Communication & Media situation point posted 30 Jul (`other_findings_summary.json[0]`) — fills the CSV's 27→30 Jul gap exactly |

Aggregator/news dating lags the data date by ~2 days and is *not* used for levels: Al Jazeera's "3,973 / 1,801 on 6 August" and "4,053 / 1,850 on 7 August" are the 4 Aug and 5 Aug data days (`other_findings_summary.json[8]`, which also records that the same 3,874/1,751 pair is attributed to the health ministry by AP/ABC, to the response by Radio Okapi and to WHO by Africanews). Where sources disagree, INSP/WHO/Africa CDC data-dated figures win.

### 1.2 Methods taken from the web (how to forecast — **no** current-outbreak figures taken from the web)

- **Wallinga J, Lipsitch M.** "How generation intervals shape the relationship between growth rates and reproductive numbers." *Proc R Soc B* 2007;**274**(1609):599–604. <https://royalsocietypublishing.org/doi/10.1098/rspb.2006.3754> (accessed 2026-08-11). Used for the Rt proxy **R = (1 + r/b)^a** with a gamma generation interval of shape *a* = (mean/sd)² and rate *b* = mean/sd². The paper's point — that the growth-rate→R mapping is determined by the assumed generation-interval shape — is why three GI parameterisations are carried below rather than one.
- **Nash RK, Bhatia S, Morgenstern C, et al.** "Ebola virus disease mathematical models and epidemiological parameters: a systematic review." *Lancet Infect Dis* 2024;**24**(12):e762–e773. doi:10.1016/S1473-3099(24)00374-8 — <https://pubmed.ncbi.nlm.nih.gov/39127058/> (accessed 2026-08-11). Pooled priors used: **serial interval 15.4 d (95% CI 13.2–17.5)**, incubation 8.5 d, **symptom-onset-to-death 9.3 d (8.5–10.1)**, onset-to-recovery 13.0 d. The review flags that the evidence base is overwhelmingly *Zaire ebolavirus*; these are Zaire priors applied to Bundibugyo with caution.
- **Cori A, Ferguson NM, Fraser C, Cauchemez S.** "A new framework and software to estimate time-varying reproduction numbers during epidemics." *Am J Epidemiol* 2013;**178**(9):1505–1512 — <https://pubmed.ncbi.nlm.nih.gov/24043437/> (accessed 2026-08-11). Instantaneous-Rt framing used conceptually; it is also the method behind the two external preprints cited in §4.6.
- **US CDC, Center for Forecasting and Outbreak Analytics — "Rt: Estimating the direction of disease transmission"** <https://www.cdc.gov/cfa-modeling-and-forecasting/modeling-handbook/mh-rt.html> (accessed 2026-08-11). Defines the epidemic peak as the turning point where transmission falls below the threshold at which each infected person no longer causes more than one new infection, and warns that reporting delays make the most recent data incomplete. Basis for treating the 3–7 Aug window as provisional and for reading Rt ≈ 1 as "on the threshold, not past it".
- **Right-truncation / nowcasting bias.** Recent surveillance values are systematically biased *downward* because reporting delays mean not all events have arrived, so the most recent week routinely suggests a decline that is not real; nowcasting is needed to correct it. See the epinowcast baseline-nowcasting note <https://www.epinowcast.org/posts/2025-08-17-baselinenowcast/> and "Nowcast-It: A Practical Toolbox for Real-Time Adjustment of Reporting Delays in Epidemic Surveillance" <https://pmc.ncbi.nlm.nih.gov/articles/PMC12737790/> (both accessed 2026-08-11). This is the formal justification for moving mass from `plateau`/`peak_decline` toward `continued_trend`/`reacceleration` at +1/+2 (§4.7).
- **Structural-break testing.** Single-changepoint piecewise log-linear fit with an F test on the reduction in SSE (2 extra parameters, n−4 residual df) — the standard Chow-type break test, applied by scanning every admissible break with ≥5 days per segment.
- **Historical base rates for how EVD curves plateau, peak and rebound** (used to keep `peak_decline` calibrated against how rarely a *clear peak plus sustained decline* is confirmed inside four weeks):
  - **Kivu 2018–2020:** 3,470 cases over 1 Aug 2018 – 25 Jun 2020, with a **multimodal curve** — a first wave 30 Jul–13 Aug 2018, a second resurgence from 24 Sep 2018 attributed to armed conflict disrupting contact tracing, monitoring and vaccination, an intervening **~35 cases/week steady plateau**, a peak only in April 2019 (~8 months in), and a restart after 52 case-free days in April 2020. WHO event page <https://www.who.int/emergencies/situations/Ebola-2019-drc->; *Kivu Ebola epidemic* <https://en.wikipedia.org/wiki/Kivu_Ebola_epidemic>; reporting-delay/Rt trajectory in *Epidemics* <https://www.sciencedirect.com/science/article/pii/S175543651830166X>; multi-model forecast performance in *J R Soc Interface* 2020;17:20200447 <https://royalsocietypublishing.org/rsif/article/17/169/20200447/36191/> (all accessed 2026-08-11). **Lesson taken:** long plateaus at high incidence that later resolve *upward* are the norm in a conflict setting, and the eventual peak came far later than four weeks from any plateau.
  - **Mbala-Kingebeni P, et al.** "Ebola Virus Transmission Initiated by Systemic Ebola Virus Disease Relapse." *NEJM* 2021;**384**(13):1240–1247 — <https://pmc.ncbi.nlm.nih.gov/articles/PMC7888312/> (accessed 2026-08-11). A survivor relapsed **149 days** after ETU discharge and seeded 91 cases across six health zones. This is what keeps Uganda's post-declaration `reacceleration` probability off the floor.

---

## 2. Countries included / excluded

| Country | In-repo status | Decision |
|---|---|---|
| **DR Congo** | `spread_summary.json`: country-level **`active`**, last confirmed case **2026-08-07**; **53 of 140 health zones** and 246 of 3,104 health areas across five provinces (Ituri 28/36, North Kivu 12/34, Haut-Uélé 6/13, Tshopo 6/23, South Kivu 1/34). INSP through the data of 7 Aug: "sustained transmission with a high level of viral circulation". | **Included** |
| **Uganda** | `spread_summary.json`: country-level **`ended`**, last confirmed case 2026-06-21. MoH declared the outbreak over **2026-07-28**. WHO weekly external situation report 12 (data as of 2026-08-02) records Uganda at 20 confirmed cases / 2 confirmed deaths (+1 probable case, +1 probable death), one affected district (Kampala), **42 days elapsed** since the last case, all contacts having completed 21-day follow-up and none under active monitoring, while stating Uganda **remains at high risk of reintroduction** because of the ongoing DRC outbreak along cross-border mobility corridors. Africa CDC briefs 77–82 retain Uganda only as a closed historical total. | **Included, with an explicit caveat.** Under a strict "not formally closed" reading Uganda would now be **excluded** — it is formally closed, and unlike last week its own 42-day window from the last confirmed case has now **closed** (WHO sitrep 12). It is retained because (i) the parent request explicitly covers cross-border Uganda; (ii) WHO's post-declaration verification runs 28 Jul → **8 September 2026**, i.e. past horizon +4 (6 Sep); (iii) the salient regime question — post-declaration **re-emergence** — is live while DRC transmission continues in the border health zones. Its probabilities are re-emergence probabilities, not epidemic-curve probabilities. |
| **France** | `spread_summary.json`: **`silent`**, first/last case 2026-06-24 — single imported ALIMA physician, recovered and discharged 4 Jul; all five flight contacts completed 21-day follow-up with no secondary transmission; 39 days elapsed at WHO's 2 Aug report | **Excluded** — single imported, recovered case, no transmission chain. Noted per the definition. |
| **Germany** | `spread_summary.json`: `active` but with **no first/last case date** — a single US humanitarian worker medically evacuated to the Frankfurt high-level isolation unit; Germany does not appear in WHO's country summary table | **Excluded** — single evacuated case, no local chain. Noted per the definition. |
| **Bas-Uélé** (DRC province, not a country) | Not yet affected, but Tshopo's laboratory received 12 samples from Bas-Uélé suspects on 3 Aug and continued receiving them on 6 Aug | Not a separate country; recorded as an upward-pressure indicator for DRC (§4.5). |
| South Sudan, Kenya, Burundi, Rwanda, Angola, Tanzania, CAR, Congo, Ethiopia, Zambia | WHO priority preparedness countries; no confirmed cases | **Excluded** — at risk, not affected. |

---

## 3. Frame

- `forecast_date` = **2026-08-11** (Tuesday).
- Horizons = the next four weekly reporting week-endings (**Sunday**, verified in §1.1) on/after `forecast_date`.

| horizon | horizon_date | weekday | DRC `days_from_anchor` (anchor 2026-08-07) | Uganda `days_from_anchor` (anchor 2026-07-28) |
|---|---|---|---|---|
| +1 | 2026-08-16 | Sunday | 9 | 19 |
| +2 | 2026-08-23 | Sunday | 16 | 26 |
| +3 | 2026-08-30 | Sunday | 23 | 33 |
| +4 | 2026-09-06 | Sunday | 30 | 40 |

Each horizon is a **point-in-time snapshot** — the regime at `horizon_date` versus the anchor trajectory, not a cumulative "emerged by +k". Probabilities are therefore **not** forced monotone in *k*. Paths that rise then fall back (or fall then recover) net to `plateau`.

### 3.1 Anchors

| Country | anchor_date | Cumulative confirmed cases | Cumulative confirmed deaths | Source |
|---|---|---|---|---|
| **DRC** | **2026-08-07** | **4,209** | **1,916** | INSP sitrep N°085 for the reporting day of 7 Aug (published 8 Aug); Africa CDC brief 82, same reporting date; processed CSV row mis-labelled 2026-08-08 (§0a). CFR 45.5%; 828 recoveries; 89 new cases and 29 deaths in 24 h. |
| **Uganda** | **2026-07-28** | **20** | **2** | Uganda MoH dashboard snapshot (`numerical_data_uganda_*.csv`, `dashboard_as_of_date` 2026-07-28, not updated since). Corroborated unchanged by WHO weekly sitrep 12 with data as of 2026-08-02 (20 confirmed / 2 confirmed, plus 1 probable case and 1 probable death). |

The DRC anchor is **4 days stale** relative to `forecast_date` (nothing later than the data of 7 Aug exists in the repository), which is why `days_from_anchor` at +1 is 9 rather than 7. Uganda's is 14 days stale by dashboard and 9 days by WHO corroboration.

### 3.2 Operational definition of the four regimes — and why it had to be re-based this week

**The DRC anchor regime is now a plateau, not growth.** Three consecutive weekly figures of 541 / 540 / ~570-equivalent, a 21-day *r* of +0.004/day (CI −0.011 to +0.020), a changepoint firmly located at 22–26 July under every allocation, and a stable death-to-case ratio together make "flat at ~77–81 confirmed cases/day" the established regime rather than a candidate one. That creates the degeneracy the prior run warned about: under a pure endpoint-level test, `plateau` ("net near-zero change") and `continued_trend` ("the current regime persists") become the *same event*.

I resolve it by keeping `continued_trend` as the wide neighbourhood a reader of the curve would call "the same picture", and reserving `plateau` for a **shift to a materially different flat shelf, or a large excursion that returns** — a real change of shape whose endpoint nets out small. Concretely, classifying on ρ = (reported weekly incidence at the horizon) ÷ (anchor-week rate, ~570 cases/week ≈ 81/day; ~293 deaths/week ≈ 42/day):

| regime | operational threshold | implied *r*, Rt (GI 15.4/9.3 d) |
|---|---|---|
| `continued_trend` | ρ ∈ (0.88, 1.22) with no earlier excursion — the high-level plateau persists | *r* ∈ (−0.018, +0.028)/d; Rt ≈ 0.92–1.50 |
| `plateau` | ρ ∈ [0.75, 0.88] (step down to a lower shelf that holds), **or** ρ ≤ 0.75 without the decline continuing, **or** ρ back inside (0.88, 1.22) after an earlier excursion beyond [0.75, 1.22] | net small change, shape visibly altered |
| `peak_decline` | ρ ≤ 0.75 **and** the decline continues into the following week (ρ_{k+1} ≤ 1.05·ρ_k) **and** the endpoint is below the running maximum | *r* ≤ −0.041/d; Rt ≤ ~0.82 |
| `reacceleration` | ρ ≥ 1.22 — a marked step up on both the plateau level and the 4-week mean | *r* ≥ +0.028/d; Rt ≥ ~1.50 |

Requiring the decline to *continue into the following week* is what makes `peak_decline` mean "a clear peak followed by sustained decline" rather than "one low week"; the simulation therefore runs five weeks so the +4 classification can test week 5.

For **Uganda**, at zero reported incidence and formally closed, the salient change is `reacceleration` = renewed sustained reported transmission (a new confirmed case with an onward chain in force at the endpoint). `plateau` there means a transient isolated detection that is contained, so incidence at the endpoint nets back to flat; `peak_decline` means a small cluster that visibly peaks and is extinguished inside the window.

---

## 4. DR Congo — dynamics read

### 4.1 Series reconstruction, gaps and harmonisation allocations

The reconstructed series has **79 reporting days** from 2026-05-14, with gap increments spread evenly across missing days. Gaps: 14→17 May, 11→13 Jun, 25→27 Jun, 27→29 Jun, 15→17 Jul, and 27→30 Jul. The 27→30 Jul gap is now closed on its middle day by the Ministry of Communication situation point for 28 Jul (3,442 / 1,521), leaving only 29 Jul interpolated — and that interpolation is tight (3,442 → 3,605 over two days). **The 5, 6 and 7 August data days are not interpolated**: they come from INSP N°083/084/085 and Africa CDC briefs 80/81/82 via `spread_summary.json` (§1.1).

Documented retrospective attachments, all from `context_summary.json` (INSP footnotes verbatim):

| date | event | size |
|---|---|---|
| 2026-07-22 | INSP "integrated the harmonised provincial databases of Ituri and North Kivu"; footnotes that the large increases "result mainly from the integration of the harmonised provincial databases and **do not reflect only the notifications of the last 24 hours**"; redistributed Mongbwalu 364→482, Nizi 224→308, Mangala 61→86, Lita 79→101, Tchomia 23→39, Nyankunde 99→114 | raw increment **+369 cases / +236 deaths**; neighbour-mean (20, 21, 23, 24 Jul) replacement 70.8/37.8 → **excess ≈ +298 cases / +198 deaths** |
| 2026-07-26 / 27 | North Kivu deaths harmonisation, Katwa | −2 then **+11** deaths, retrospective |
| 2026-07-30 | the 7 Haut-Uélé deaths "under harmonisation" integrated (province → 53 cases / 28 deaths); Tshopo's Wanie-Rukula **excluded** from cumulative counts pending harmonisation | +7 deaths; ≥1 case withheld |
| 2026-08-02 | North Kivu cumulative deaths advanced 23 units although **only 14 confirmed deaths were recorded in 24 h** (nine attached retrospectively; Katwa +6 cases/+14 deaths, Butembo −1 case/+2 deaths); Haut-Uélé deaths 30→34 | **≈ +13 retrospective deaths** |
| 2026-08-06 | INSP announces **15 new confirmed deaths on its cover and 42 in its key messages**, while the cumulative advances **+37** | ≈ +22 unexplained/retrospective deaths |

WHO's report on the data of 2 Aug independently attributes that week's "markedly lower proportional increases (16.6% cases, 18.8% deaths)" to **the absence of the large retrospective reconciliation that had inflated the previous week**, and again shades its most recent epidemiological week as incomplete. For the week to 26 July WHO had quantified the effect: of 839 additional cases and 470 additional deaths, **272 cases and 174 deaths came from retrospective reconciliation (batch reporting)** and "do not necessarily represent new infections or deaths that occurred during the reporting period".

Because the destination of the 22 July excess remains unknowable from published data, three allocations are carried throughout:

- **A (base, weight 0.45):** excess removed by neighbour-mean replacement.
- **B (0.40):** excess redistributed backward pro rata over the four weeks ending 19 Jul.
- **C (0.15):** raw series, excess left where published.

### 4.2 Weekly incidence (week ending Sunday)

**Confirmed cases**

| week ending | A | WoW | B | WoW | C (raw) | WoW | days |
|---|---|---|---|---|---|---|---|
| 2026-06-21 | 240.0 | 0.93 | 240.0 | 0.93 | 240 | 0.93 | 7 |
| 2026-06-28 | 255.5 | 1.06 | 310.9 | 1.30 | 255.5 | 1.06 | 7 |
| 2026-07-05 | 320.5 | 1.25 | 390.0 | 1.25 | 320.5 | 1.25 | 7 |
| 2026-07-12 | 339.0 | 1.06 | 412.5 | 1.06 | 339.0 | 1.06 | 7 |
| 2026-07-19 | 460.0 | 1.36 | 559.8 | 1.36 | 460.0 | 1.36 | 7 |
| 2026-07-26 | 540.8 | 1.18 | 540.8 | 0.97 | 839.0 | 1.82 | 7 |
| 2026-08-02 | **540.0** | **1.00** | **540.0** | **1.00** | 540.0 | 0.64 | 7 |
| 2026-08-09 (part) | **407.0** | **1.06** | 407.0 | 1.06 | 407.0 | 1.06 | **5** |

**Confirmed deaths**

| week ending | A | WoW | B | WoW | C (raw) | WoW | days |
|---|---|---|---|---|---|---|---|
| 2026-07-12 | 198.0 | 1.40 | 254.1 | 1.40 | 198 | 1.40 | 7 |
| 2026-07-19 | 248.0 | 1.25 | 318.2 | 1.25 | 248 | 1.25 | 7 |
| 2026-07-26 | 271.8 | 1.10 | 271.8 | 0.85 | 470 | 1.90 | 7 |
| 2026-08-02 | **270.0** | **0.99** | 270.0 | 0.99 | 270 | 0.57 | 7 |
| 2026-08-09 (part) | **209.0** | **1.08** | 209.0 | 1.08 | 209 | 1.08 | **5** |

WoW for the partial week is computed on a per-reporting-day rate, so it is comparable. **All three allocations now agree that the regime is flat, and that the flat regime has *not* tipped downward.** 7-day rolling means (allocation A): cases 45.8 (5 Jul) → 48.4 → 65.7 → 77.2 → **77.1 (2 Aug)** → **81.4/day (3–7 Aug)**; deaths 20.2 → 28.3 → 35.4 → 38.8 → **38.6** → **41.8/day**.

One caveat on the partial week, stated because it cuts *against* the mild uptick: 3–7 Aug is **Monday–Friday**, and Sundays in this series read low (54 on 2 Aug, 62 on 26 Jul). If 8–9 Aug land near 60/day the full week is ~527 (75/day, WoW 0.98) rather than ~570. Either way the week ending 9 Aug lands inside the plateau band.

Published daily confirmations, data-dated: 98 (27 Jul), 82 (28 Jul), 81.5 (29–30 Jul, interpolated), 69 (31 Jul), 74 (1 Aug), 54 (2 Aug), 72 (3 Aug), **99 (4 Aug)**, 80 (5 Aug), 67 (6 Aug), 89 (7 Aug). Deaths: 50, 34, 33, 34, 36, 50, 44, 50, 49, 37, 29.

### 4.3 Growth rate, doubling/halving time, Rt proxy

Log-linear regression of log(daily incidence) on time, windows ending at the anchor data day (2026-08-07):

| metric | window | A: *r*/day | 95% CI | B: *r*/day | C: *r*/day | doubling / halving (A) |
|---|---|---|---|---|---|---|
| cases | 10 d | +0.0080 | −0.0299 … +0.0460 | +0.0080 | +0.0080 | 86.6 d |
| cases | 14 d | **−0.0129** | −0.0407 … +0.0149 | −0.0129 | −0.0129 | halving 53.9 d |
| cases | **21 d** | **+0.0041** | **−0.0114 … +0.0196** | **−0.0008** | −0.0088 | 170 d (≈ flat) |
| cases | 28 d | +0.0163 | +0.0058 … +0.0267 | +0.0071 | +0.0140 | 42.6 d |
| deaths | 10 d | +0.0141 | −0.0307 … +0.0589 | +0.0141 | +0.0141 | 49.2 d |
| deaths | 14 d | −0.0011 | −0.0289 … +0.0268 | −0.0011 | −0.0011 | ≈ flat |
| deaths | **21 d** | **+0.0042** | **−0.0086 … +0.0170** | **−0.0019** | −0.0101 | 165 d (≈ flat) |
| deaths | 28 d | +0.0119 | +0.0024 … +0.0215 | +0.0003 | +0.0094 | 58.1 d |

The 14-day case rate is negative only because the window opens on 25 July's 125-case day (the tail of the harmonisation week); the 21-day window is the cleanest read of the current regime and it is **zero within noise**. The 28-day rate remains significantly positive under allocation A (+0.0163, CI excludes 0) but not under B (+0.0071) — the residual positive tilt is partly an artefact of where the 22 July excess is placed.

**Wallinga–Lipsitch Rt proxy** (allocation A, cases):

| GI mean / sd | Rt from 14-d *r* | Rt from **21-d *r*** | Rt from 28-d *r* |
|---|---|---|---|
| 14.0 / 9.0 d | 0.83 | **1.06** | 1.24 |
| **15.4 / 9.3 d** (Nash 2024 pooled SI) | 0.81 | **1.06** | 1.27 |
| 12.0 / 5.2 d | 0.85 | **1.05** | 1.21 |

95% CI on the 21-day estimate: **Rt ∈ [0.83, 1.33]**; on the 14-day estimate: Rt ∈ [0.49, 1.25].

**Trajectory of this quantity across three runs:** ~1.5–2.1 (four weeks ago, lower bound never touching 1) → 1.07–1.38 (one week ago) → **1.05–1.27, best estimate 1.06 with the CI straddling 1**. Rt is sitting *on* the CDC-defined peak threshold, and has now sat there for three weeks without crossing it. Converting the plateau into sustained decline no longer needs a large transmission reduction — perhaps 5–15% — but nothing in the data yet shows that reduction having happened.

### 4.4 Changepoint scan

Single-break piecewise log-linear fit of log(daily incidence), all three allocations × four windows:

| metric | alloc | window | single *r* | best break | *r* before | *r* after | F(2, n−4) |
|---|---|---|---|---|---|---|---|
| cases | A | 28 d | +0.0163 | **2026-07-26** | +0.0514 | +0.0014 | **5.44** |
| cases | A | 35 d | +0.0193 | **2026-07-24** | +0.0251 | −0.0168 | 3.48 |
| cases | A | 42 d | +0.0214 | **2026-07-24** | +0.0254 | −0.0168 | 3.18 |
| cases | A | 49 d | +0.0196 | 2026-07-16 | +0.0112 | +0.0045 | 3.20 |
| cases | B | 28 d | +0.0071 | 2026-07-20 | +0.0789 | +0.0062 | 3.66 |
| cases | B | 35–49 d | +0.011…+0.015 | 2026-07-14/16 | −0.018…+0.017 | −0.003…+0.000 | 2.50–2.88 |
| cases | C | 28–49 d | +0.014…+0.023 | **2026-07-22** | +0.019…+0.039 | −0.0384 | **6.55–7.38** |
| deaths | A | 28 d | +0.0119 | 2026-08-02 | +0.0123 | −0.0932 | 2.51 |
| deaths | A/B | 35–49 d | +0.009…+0.027 | 2026-07-01/13 | unstable signs | — | 3.2–13.1 |
| deaths | C | 35–49 d | +0.020…+0.028 | **2026-07-22** | +0.028…+0.038 | −0.0380 | 5.2–7.7 |

**A break in the case series in the second half of July is now preferred under every allocation.** Allocation A's best break is 24–26 July with *r* flipping from +0.025…+0.051 to **+0.001 … −0.017** (F = 3.2–5.4, p ≈ 0.005–0.06); allocation C's is 22 July, exactly the harmonisation date, which is why C is down-weighted; allocation B, which *back-spreads* the excess and so digs no hole on 22 July, still finds a mid-July break with F = 2.5–3.7. The decisive point for this forecast is the **sign and size of the post-break slope: it is flat, not falling** (+0.001 to −0.017/day under A). The death series still shows no stable break under A or B — best breaks wander between 1 Jul and 2 Aug with implausible signs — consistent with deaths being noisier, lagged, and contaminated by retrospective attachment.

### 4.5 Confounder / reporting-artifact assessment

**Artifacts that could mimic a downward turn (inflating `plateau` / `peak_decline`):**

1. **The responder pay dispute escalated into open strike action during the anchor week — the single largest near-term artifact risk, and it is live at `forecast_date`.** After the 29 Jul start of bonus disbursement, the daily risk premium at Elikya, Rwampara and Lita was halved from **US$25 to US$12**; staff blocked the main entrance of Mongbwalu general referral hospital on **3 Aug** with a 24-hour strike ultimatum over three months' arrears; **hygienists struck at the CTE CME in Bunia on 5 Aug, which INSP records as having "interrupted or slowed the admissions to the CTE, with only a timid resumption of work"**; on **6 Aug** AP (via ABC News) and Al Jazeera report **dozens of health workers, including nurses caring for Ebola patients, protesting outside the provincial governor's office in Bunia and abandoning several health facilities**, saying they had received no wages or bonuses since mid-May; on **7 Aug** INSP records demotivation in North Kivu over more than two months' non-payment, and Al Jazeera reports walkouts recurring nationally since mid-July. Bunia, Rwampara and Mongbwalu are the three largest Ituri foci. A depressed +1 week that later reverts is a very live possibility, and it would look exactly like a peak.
2. **Progressive consolidation / right-truncation — large, and historically upward in this series.** INSP repeats in every report through the data of 4 Aug that "recent fluctuations must be interpreted with caution because of notification delays and the progressive consolidation of the data", and shades the most recent period of its onset curve as potentially incomplete (the curve rests on only 3,066 confirmed cases with vital status and onset date, against 3,874 cumulative, on 3 Aug). Demonstrated revision size: **+298 cases / +198 deaths** in one day on 22 July; **272 cases / 174 deaths** of batch reporting in the week to 26 July per WHO. Any consolidation raises the flat weeks. This is the standard nowcasting bias (§1.2) and it points mass toward `continued_trend`/`reacceleration` at +1/+2.
3. **Provincial reporting completeness is poor and worsening in places.** On the data of 7 Aug: Ituri's burial and decontamination pillars report from only **10 of 29 health zones (34%)**; North Kivu from **5 of 11**; **Tshopo transmitted no laboratory data at all**; North Kivu laboratory reporting was incomplete. Africa CDC (6 Aug) states it **carried the contacts-under-follow-up denominator over from the previous day** for want of an update and left health-worker/frontline cases frozen at 154, calling the data in need of reconciliation. A national "plateau" computed while parts of three provinces are dark is provisional.
4. **Community-acceptance-driven suppression of presentation.** Failed safe and dignified burials at Bambu, Nyankunde, Rwampara and Tchomia (6 Aug) and at Aru, Mangala and Mandima (7 Aug); a body taken away by the family at **Isiro** in Haut-Uélé amid denial of the disease and opposition to burial (7 Aug); only **20 of 66 case households decontaminated in Ituri** (7 Aug); "the disease does not exist" and "you are fabricating cases to earn money" recorded as community feedback in Tshopo (5 Aug), with a religious leader in Kisangani broadcasting denial; eight high-risk contacts at Kongakonga refusing treatment; escapes from care in Haut-Uélé (2–3 Aug) and Tshopo (5 Aug). `acceptance_summary.json[14]` and `other_findings_summary.json[26]` document pregnant women avoiding facilities in Ituri, prenatal registrations at one Bunia clinic falling from ~60/month to ~10, and Ituri maternal deaths outside health centres rising from 9.1% to 17.4%. Falling presentation suppresses counts now and produces late, fatal, community-detected cases later.
5. **Post-mortem swab throughput ceiling (deaths specifically).** Ituri: 99 death alerts / 81 burials / 60 swabs (2 Aug) → **74 alerts / 56 burials (76%) / 44 swabs (7 Aug)**; North Kivu 46 burials with 43 swabbed (6 Aug), 42 with 44 sampled (7 Aug). Community deaths remain 63–71% of confirmed deaths (30 of 44 on 3 Aug; 33 of 49 on 5 Aug). Falling *alerts* alongside falling *swabs* is ambiguous between real improvement and reduced reach; it is **not** evidence of falling mortality on its own.
6. **Detection-ceiling precedent in this very series.** `flexible_summary.json[11]` (medRxiv, Bouhentala, 17 Jul 2026, doi 10.64898/2026.07.16.26358218): Richardson–Lucy deconvolution plus the Cori method gave Rt = 1.28 on 7 Jul and found **confirmed cases plateauing at 40–52/day for 18 days (25 Jun – 13 Jul)**, which the author read as saturated detection, not a turning point. That plateau resolved **upward** to 66–81/day. One apparent plateau in this outbreak has already been a false turn — the strongest single argument for weighting `continued_trend` and `reacceleration` at the expense of `peak_decline`.

**Discriminating evidence that the plateau is at least partly real (supporting `plateau` / eventually `peak_decline`):**

7. **Ituri apparent test positivity has stayed roughly halved for eleven days on stable-to-higher sample volume.** `npi_summary.json[5]`: 25 Jul **51.3% (115/224)** — the outbreak record — then 25.7% (30 Jul), 27.1% (31 Jul), 23.1% (1 Aug), 25.2% (2 Aug), **23.3% (64/275, 3 Aug)**, **36.8% (91/247, 4 Aug)**, **23.6% (70/297, 5 Aug)**, **20.8% (42/202, 6 Aug)**; nationally **27.3% (89/326, 7 Aug)**. A detection ceiling implies high and *rising* positivity; testing scale-up implies falling positivity *with rising counts*. Sustained low-20s positivity on 200–300 samples/day with flat counts is the signature of genuinely flat incidence in the epicentre. The 4 Aug spike to 36.8% coincides with that day's 99 confirmations and is the one discordant reading. Caveat from `flexible_summary.json[71]` (Preprints.org, 3 Aug 2026, Tambe): re-samplings inflate the numerator (18 of 67 Ituri positives on 1 Aug, 6 of 64 on 3 Aug, 6 of 91 on 4 Aug), and a 5-percentage-point positivity change needs contextual corroboration before it is read as a transmission change.
8. **The weekly death-to-case ratio is flat, not rising** — 248/460 = 0.54 (wk 19 Jul), 272/541 = 0.50 (26 Jul), 270/540 = 0.50 (2 Aug), 209/407 = **0.51** (3–7 Aug). This removes precisely the inconsistency the medRxiv author used to reject the June–July plateau, and is the strongest single argument that the current flatness is not pure detection saturation.
9. **Care capacity expanded while occupancy eased.** Ituri installed beds 821 (2 Aug) → **833 (6 Aug)** → **840 (7 Aug, 412 confirmed / 428 suspected)**, with occupancy 57–59%; national isolation load 707 (2 Aug) → 717 (3 Aug) → 721 (6 Aug) → **595 on 860 beds, 69.2% (7 Aug)**; Nizi CTE 322% (30 Jul) → still saturated but no longer at that extreme. The **100-bed centre at Rwankole near Bunia — the largest built in this outbreak — was inaugurated on 4 August**, and CTs are under construction at Musienene and Beni (MSF) and a transit centre at the Kigonze displacement camp.
10. **Contact follow-up of *listed* contacts improved sharply on INSP's measure:** 79.2% (2 Aug) → 78.4% (3 Aug) → **83.7% (6 Aug)** → **83.4% (7 Aug, 14,923 of 17,896)**, with Ituri at 88.8%. Alert verification reached **93.8% within 24 h (6 Aug)**; 1,318 alerts recorded and verified across the four reporting provinces on 7 Aug.
11. **The largest response scale-up of the outbreak lands inside the forecast window.** WHO Director-General, WHO AFRO Regional Director and Africa CDC Director-General were in Kinshasa **4–6 August**; President Tshisekedi chaired a crisis meeting on **5 August** agreeing free healthcare, stabilisation of the health workforce, an integrated health–humanitarian plan, digital transformation of the response, safeguarding school reopening, accelerated countermeasure development and intensified cross-border cooperation; Africa CDC announced a shift to a **village-centred community response**. Interventions of this kind have a 2–4-week effect lag, i.e. they would bite between +2 and +4.

**Upward forces (toward `continued_trend` / `reacceleration`):**

12. **Geographic diffusion resumed during the anchor week, and INSP says so explicitly.** 49 of 140 health zones (1 Aug) → **51 (2 Aug: Lubero's first case, Vuhovi reactivated)** → **53 (5 Aug: Gombari in Haut-Uélé and Bafwasende in Tshopo, both linked to the Nia-Nia axis)**. INSP describes the reaching of two new health zones in two distinct provinces within 24 hours as "a geographic diffusion after several days of stability". 246 of 3,104 health areas are now affected. Haut-Uélé has gone 5→6 zones and Tshopo 5→6. A sixth province is knocking: **Tshopo's laboratory received 12 samples from Bas-Uélé suspects on 3 Aug and continued receiving them on 6 Aug.**
13. **North Kivu remains grossly under-detected, and the DRC-side border zones re-activated.** North Kivu CFR **67.0%** against Ituri's **42.3%** — a 25-point gap INSP reads as very late detection; intra-CTE mortality **39%** on 235 cumulative admissions (6 Aug); incomplete laboratory reporting (7 Aug); 5-of-11-zone reporting completeness; a **major incident at the Mukulia point of control on 7 Aug, providers and security personnel assaulted by provincial deputies**, with equipment removed from the Vulindi point of control, which INSP lists among the causes of insufficient point-of-entry functionality and restricted access. Border zones: **Aru's last confirmed case advanced from 22 Jul to 5 Aug**, Beni to 5 Aug, Katwa to 5 Aug, Butembo to 4 Aug, Mahagi 27 Jul, Ariwara 20 Jul.
14. **Contact tracing remains the binding constraint.** 60–70% of new cases arise outside monitored contacts (Africa CDC via AP/Al Jazeera/Euronews/PBS, 5–10 Aug), or 80% per WHO via Mongabay (3 Aug); Africa CDC's Kaseya says DRC lists **~10 contacts per patient against >40 in Uganda** and that "contact lists do not mean anything because they are not accurate" (Health Policy Watch, 7 Aug). The government's own published follow-up rate has drifted **81.3% (28 Jun) → 78.6% (9 Jul) → 78.3% (28 Jul) → 77.7% (5 Aug)** — well below the 95% threshold and moving the wrong way, which sits oddly against INSP's 83–84% and is recorded as an unreconciled denominator split in `other_findings_summary.json[0]`.
15. **No deployable vaccine and no population-level therapeutic effect.** Only Phase 1: ChAdOx1 BDBV (Oxford) dosed its first volunteer 24 Jul; a Moderna mRNA BDBV Phase 1 was announced 5 Aug; repurposing Ervebo for BDBV remains a proposal (`effectiveness_summary.json[17]`). In-country trial enrolment is **PARTNERS 60 and EBO-PEP 41 participants** (5 Aug). The tool that bent the 2018–20 Kivu curve is absent. Community expectation of a vaccine is itself now listed by INSP (7 Aug) among the challenges to adherence.
16. **The outbreak is older than the declaration-based timeline suggests.** WHO stated on 10 August, on genomic evidence, that transmission **began in February 2026**, with early cases misattributed to malaria and typhoid (`other_findings_summary.json[22]`; AP/PBS and Al Jazeera). Independently, US CDC's branching-process model back-inferred a spillover date of **19 February 2026** (`flexible_summary.json[4]`, MMWR 11 Jun). This is ~6 months of transmission, not 3 — which makes a genuine peak more plausible than the prior run assumed, but also means the epidemic has already sustained itself through several apparent lulls.
17. **No authoritative body has endorsed a turn.** WHO AFRO Regional Director, 5 Aug: while progress is recognised, "the scale and trajectory of the outbreak **now demand a significant ramp-up of the response**… the time to scale up is now". Africa CDC's Director-General, 31 Jul: the outbreak "continues to expand at an alarming pace". INSP, through the data of 7 Aug: "sustained transmission with a high level of viral circulation". WHO's own assessment on the data of 2 Aug attributes the week's lower percentage increases to the *absence of a backfill*, not to a transmission change.
18. **Structural weaknesses unchanged.** Absence of a standard treatment centre in all six affected Haut-Uélé health zones (7 Aug); saturation at Rwampara, ISTM and Nizi with extensions requested for Bambu, Nizi and Logo; 31 of 32 assessed Tshopo facilities below 50% on the IPC scorecard (6 Aug), Katwa at 29% (7 Aug); IPC-pillar frontline-infection counts frozen and diverging from the surveillance register; the Kongakonga displacement site in Tshopo housing 5,853 people in 1,342 households with 16 latrines, 11 showers and no handwashing device in any of its 46 tents; a reported decline in external funding.

### 4.6 External quantitative reads (context, not inputs)

- `flexible_summary.json[1]` — INRB phylodynamic doubling time **11.7 d (95% HPD 6.8–17.5)** from 139 genomes sampled 2 May – 23 Jun, with "a possible deceleration by early June". Genome-based and independent of the case series; the current case-based doubling time of 42–170 d is far longer, consistent with genuine deceleration since June.
- `flexible_summary.json[4]` — US CDC MMWR (11 Jun) median **R0 = 2.51 (IQI 2.27–2.82)**; scenario projections to 22 Aug 2026 spanning <10,000 cases under 70% isolation to ≥20,000 under 20%. The realised trajectory (4,209 confirmed by 7 Aug, 2–4× under-ascertained) sits between those arms.
- `flexible_summary.json[72]` — Preprints.org (30 Jul, Tambe) health-zone Rt at a 24 Jul data lock: **Bambu 1.97, Butembo 1.96, Katwa 1.94** against **Bunia 1.16, Tchomia 0.72, Rwampara 0.71, Mangala 0.66, Beni 0.53**. This is the mechanism behind a national plateau: the Ituri epicentre at or below 1 while three North Kivu zones run near 2. The author states holdout prediction intervals covered observations only 66.7–75% of the time and that the results support preparedness comparison, not calibrated short-term forecasting.
- `flexible_summary.json[66]` — *Nature Medicine* (accepted 6 Aug): the 2026 sequences form a distinct cluster consistent with a **new zoonotic spillover**, not resurgence of the 2007–08 Uganda or 2012 Isiro variants; 25 mutations in the cluster, 9 with ADAR-editing signatures. No evidence of a transmissibility change is claimed, and `other_findings_summary.json[24]` records the question of viral change as a *proposed study*, not a finding — so no Rt adjustment is made for it.
- `flexible_summary.json[67]` — EBOV-specific rapid assays can miss BDBV (pan-*Orthoebolavirus* testing gap), implying early under-ascertainment; relevant to level, not to the shape forecast here.

### 4.7 Quantitative anchoring (simulation) and the judgement adjustments applied

`2026-08-11_turning-point-forecast-full_sim.py`, 300,000 paths. Weekly log-growth is AR(1) (φ = 0.35, σ = 0.13, both calibrated on the observed weekly log-ratios) around an uncertain control drift δ ~ N(−0.045, 0.050)/week — so ~18% of paths still have an accelerating mean — plus per-week reporting-artifact hazards (backfill 15% at +0.25 log, disruption/strike 20% at −0.20 log, 65% of each unwinding the following week, which is what generates the excursion-and-return `plateau` paths). Deaths are a lagged convolution of the case path (weights 0.45/0.35/0.20 at 1/2/3-week lags) times a drifting reported CFR, with additional retrospective-attachment (20%) and swab-suppression (18%) hazards — this enforces the case-to-death lag structurally rather than by fiat.

Simulated `any_substantial_change`:

| scenario | cases +1..+4 | deaths +1..+4 |
|---|---|---|
| **base** | **0.38 0.62 0.76 0.84** | **0.17 0.36 0.59 0.75** |
| no control drift (δ = 0) | 0.36 0.60 0.74 0.83 | 0.17 0.36 0.58 0.74 |
| strong control (δ = −0.08/wk) | 0.41 0.65 0.79 0.87 | 0.17 0.37 0.60 0.77 |
| weak control (δ = −0.02/wk) | 0.37 0.60 0.75 0.83 | 0.17 0.36 0.59 0.74 |
| artifacts off | 0.26 0.52 0.67 0.76 | 0.01 0.11 0.37 0.57 |
| artifacts high (25%/30%) | 0.43 0.66 0.79 0.87 | 0.17 0.38 0.61 0.76 |
| higher current tilt (g₀ = +0.10) | 0.37 0.61 0.76 0.84 | 0.17 0.36 0.59 0.75 |
| zero current tilt (g₀ = 0.00) | 0.40 0.63 0.76 0.84 | 0.17 0.37 0.60 0.75 |
| noisier weeks (σ = 0.17) | 0.45 0.68 0.81 0.89 | 0.17 0.38 0.63 0.79 |
| quieter weeks (σ = 0.10) | 0.32 0.56 0.71 0.80 | 0.17 0.35 0.56 0.72 |
| no artifact reversion | 0.38 0.63 0.76 0.84 | 0.17 0.34 0.58 0.74 |

The base split for cases is continued 0.62/0.38/0.24/0.16, plateau 0.23/0.32/0.35/0.37, peak 0.04/0.13/0.21/0.26, reacceleration 0.12/0.17/0.20/0.21.

**Judgement adjustments applied on top of the simulation:**

- **`plateau` trimmed (0.23/0.32/0.35/0.37 → 0.17/0.25/0.28/0.29), mass moved to `continued_trend`.** Two reasons. First, the simulation's `continued_trend` band (ρ ∈ 0.88–1.22) is narrower than how a reader classifies a curve; three weeks at 541/540/~570 would be called "unchanged" even if the fourth week came in at 490 or 620. Second, right-truncation in this series is **upward and large** (§4.5 item 2): the +1 and +2 reported weeks will initially under-read and then be revised up, which moves mass out of `plateau`/`peak_decline` and into `continued_trend`/`reacceleration`. The trim is largest at +1, where truncation bites hardest.
- **`peak_decline` held modestly below the simulation (0.04/0.13/0.21/0.26 → 0.05/0.11/0.17/0.22).** Rt is 1.06 with the CI straddling 1 and has sat there for three weeks without crossing; the 28-day rate is still positive under allocation A; no vaccine is deployed; 60–80% of cases arise off known contact lists and ~10 contacts are listed per patient; three North Kivu zones run at Rt ≈ 2; the outbreak just diffused into two new health zones in two provinces and is knocking at a sixth; and no authority endorses a turn. Against that, the largest scale-up of the outbreak lands at +2 to +4 and the Ituri epicentre (85–87% of cumulative cases) is genuinely cooling — which is why `peak_decline` still climbs steeply with horizon rather than being suppressed. The Kivu 2018–20 base rate (a multimodal curve, a months-long ~35/week plateau, a peak only ~8 months in, a restart after 52 case-free days) says a *confirmed* clear peak plus sustained decline inside four weeks remains a minority outcome; WHO's 10 Aug redating of the outbreak's start to February 2026 makes it less of a minority than the prior run assumed. The resulting +4 level (0.22) is essentially unchanged from the prior run's 0.23 — a deliberate hold: three more weeks of flatness have brought a genuine turn closer, but three more weeks without Rt crossing below 1 have also shown how sticky this plateau is, and the two considerations offset.
- **`reacceleration` set to 0.13/0.15/0.16/0.17, slightly below the simulation at the far horizons.** The simulation lets drift uncertainty compound, but the concrete upward drivers are largely **per-week hazards rather than accumulating ones**: a harmonisation dump (demonstrated at +298 cases in a day), a Bas-Uélé or sixth-province confirmation, a Tshopo/Haut-Uélé catch-up, a strike resolution producing a rebound. Held above the prior run's 0.13–0.14 at +3/+4 on the resumed geographic diffusion and North Kivu's 25-point CFR gap.
- **Deaths held below cases at every horizon** (§4.9).
- **No probability is 0.00 or 1.00 anywhere in the CSV.**

### 4.8 DRC — cases (final)

Anchor: **4,209 cumulative confirmed cases, 2026-08-07**; ~81 confirmed/day over 3–7 Aug (77.1/day the week before, 77.2/day the week before that); *r* = +0.004/d (21 d, CI −0.011…+0.020), +0.016/d (28 d); Rt proxy **1.05–1.27, best 1.06 [0.83–1.33]**; changepoint 22–26 Jul with a **flat, not falling**, post-break slope. **State: a confirmed three-week plateau at high incidence, with a faint residual upward tilt on the 4-week window, resumed geographic diffusion, and Rt sitting on the peak threshold.**

| horizon | continued_trend | plateau | peak_decline | reacceleration | any_substantial_change |
|---|---|---|---|---|---|
| +1 (2026-08-16) | **0.65** | 0.17 | 0.05 | 0.13 | **0.35** |
| +2 (2026-08-23) | **0.49** | 0.25 | 0.11 | 0.15 | **0.51** |
| +3 (2026-08-30) | 0.39 | 0.28 | 0.17 | 0.16 | **0.61** |
| +4 (2026-09-06) | 0.32 | 0.29 | 0.22 | 0.17 | **0.68** |

`continued_trend` — the plateau simply persists — is the modal single regime at +1 and +2 and remains the largest single category at +3 and +4, but it stops being a majority after +1. Among the changes, `plateau` (a shift to a materially lower shelf, or an excursion that returns) leads at every horizon, with `peak_decline` closing the gap by +4 as the 4–6 August scale-up package, the Rwankole 100-bed centre and the improving Ituri indicators have time to convert levelling into decline. `reacceleration` is roughly flat per week because its drivers — harmonisation dumps, dark provinces, new-province confirmations, strike rebound — are per-week hazards rather than accumulating ones.

Against the 2026-08-04 prior (0.58 / 0.60 / 0.62 / 0.63), `any_substantial_change` falls sharply at +1 and rises at +4. The fall is a **re-baselining, not a change of view**: the prior's leading change — a plateau — has arrived, been confirmed over three weeks, and become the baseline against which change is now measured.

### 4.9 DRC — deaths (final)

Anchor: **1,916 cumulative confirmed deaths, 2026-08-07** (CFR 45.5%); ~41.8/day over 3–7 Aug (38.6/day and 38.8/day the two preceding weeks); weekly WoW 0.99 then 1.08; *r* = −0.001/d (14 d), +0.004/d (21 d, CI −0.009…+0.017), +0.012/d (28 d) under A and +0.000/d under B; no stable changepoint. Daily deaths 44, 50, 49, 37, **29** across 3–7 Aug — the last two days soft, but on n = 29–50 and with INSP announcing 15 new deaths on its 6 Aug cover against a +37 cumulative advance. **State: flat, tracking cases with the expected lag, but the reported series is supply-limited by post-mortem swabbing (44 swabs against 74 Ituri death alerts on 7 Aug) and repeatedly contaminated by retrospective attachment.**

| horizon | continued_trend | plateau | peak_decline | reacceleration | any_substantial_change |
|---|---|---|---|---|---|
| +1 (2026-08-16) | **0.78** | 0.13 | 0.03 | 0.06 | **0.22** |
| +2 (2026-08-23) | **0.60** | 0.22 | 0.07 | 0.11 | **0.40** |
| +3 (2026-08-30) | 0.48 | 0.26 | 0.13 | 0.13 | **0.52** |
| +4 (2026-09-06) | 0.40 | 0.28 | 0.18 | 0.14 | **0.60** |

Death change probabilities are held **below** the corresponding case probabilities at every horizon (0.22 ≤ 0.35, 0.40 ≤ 0.51, 0.52 ≤ 0.61, 0.60 ≤ 0.68), and `peak_decline` for deaths is below `peak_decline` for cases at every horizon too (0.03/0.07/0.13/0.18 vs 0.05/0.11/0.17/0.22). The lag structure: onset-to-death 9.3 d (Nash 2024) plus post-mortem swab and confirmation delay gives a 1–3-week case→death lag. The case regime broke 22–26 July, so the corresponding death signal is due roughly 2–16 August, i.e. **at or just before +1** — which is exactly what the flat death series shows. Because that lag has now largely played out, the gap between the death and case probabilities **narrows** with horizon rather than widening (0.13 → 0.11 → 0.09 → 0.08). The near-horizon death regime is more strongly pinned to the current trend than cases because the reported count is throughput-limited and because a large fraction of any week's reported deaths are retrospective attachments.

---

## 5. Uganda — dynamics read

### 5.1 State

- Cumulative confirmed cases **20**; confirmed deaths **2** (CFR 10.0%); 18 recoveries; **0** current admissions; **0** contacts under active follow-up since 13 July, with all **831–836** contacts identified since the start having completed 21-day follow-up. 594 alerts verified, 2,482 persons tested, 5,465 travellers screened. Dashboard as-of **2026-07-28**, "Updated 10 days ago" — no update since.
- **New confirmed cases 0 every reported day from 2026-06-22 to 2026-07-28 — 37 consecutive reported zero-incidence days.** Last confirmed case **2026-06-21** (a truck driver on the DRC–Uganda international route, onset 15 Jun, entered Uganda 19 Jun, isolated 20 Jun). **51 days** from that case to `forecast_date`.
- **Outbreak declared over 2026-07-28** (MoH, Health Minister Chris Baryomunsi). WHO weekly sitrep 12 (data as of 2 Aug) records **42 days elapsed** since the last confirmed case, the last patient discharged 16 July, and no case since — so unlike last week the 42-day window from the last confirmed case has now **closed**, resolving the prior run's concern that the declaration was premature. WHO nonetheless keeps Uganda at **high risk of reintroduction**, and its post-declaration verification runs to **8 September 2026** — past +4.
- Africa CDC briefs 77–82 (2–7 Aug) retain Uganda only as a closed historical total and repeatedly state that **Mahagi, Aru and Ariwara require sustained cross-border readiness even though Uganda's outbreak has been declared over**.
- No growth rate, doubling time or Rt is estimable from 37 zero days. **State: quiescent, formally closed, under WHO verification.** The salient regime change is `reacceleration`.

### 5.2 Re-emergence / re-introduction hazard

**Empirical base rate.** Zero detected cases in 5.29 weeks of reported quiescence. A Jeffreys posterior mean for a Poisson weekly rate with 0 events in T weeks is 0.5/T = **0.095/week** → P(≥1 detected case in a week) = 0.090; the rule-of-three 95% upper bound is 0.568/week. That is an over-estimate for the current configuration: the chain was fully reconstructed ("all confirmed cases epidemiologically linked, transmission chains reconstructed and all identified contacts placed in institutional quarantine"), every contact has cleared 21-day follow-up, and **51 days** have now elapsed — more than three BDBV incubation periods and beyond the completed 42-day window.

**Pressure that keeps it off the floor:**

- **Cross-border flow concentrated on the corridors that are currently hottest on the DRC side.** `cross_border__poe_passengers__static.csv` (Imperial College MRC GIDA report of 18 May 2026; `retrieved_on: 2026-05-18`, mirror unchanged): 7 monitored PoEs carry **≈4,357 passengers/day** into Uganda — Kamango/Busunga **1,308**, Mutwanga/Mpondwe **1,047**, Mahagi/Goli 593, Aru/Vurra 566, Ariwara/Odramacaku 448, Boga/Ntoroko 264, Binza/Busanza 131. The two largest are the **North Kivu** corridors, and North Kivu is the province with a 67% CFR, incomplete reporting and Rt ≈ 2 in three health zones; the 7 Aug assault on the Mukulia point of control and removal of Vulindi's equipment degrade exactly the screening that would intercept an exportation. This is a static May snapshot predating the 27 May official-crossing closures, so it bounds *formal* flow; informal crossings are WHO's stated residual pathway. Africa CDC has continued to call for borders to be kept open safely with maintained screening.
- **DRC border health zones re-activated during the anchor week.** `spread_summary.json`: **Aru's last confirmed case moved from 22 Jul to 5 Aug**; Beni 5 Aug, Katwa 5 Aug, Butembo 4 Aug; Mahagi 27 Jul, Ariwara 20 Jul — all `active`. This is a genuine increase in importation pressure relative to last week and is the reason Uganda's `reacceleration` is not cut further despite the extra case-free days.
- **Survivor relapse.** Mbala-Kingebeni et al. (*NEJM* 2021) document a Kivu survivor relapsing **149 days** after ETU discharge and seeding 91 cases across six health zones; the Kivu 2020 restart after **52 case-free days** is the same lesson. Uganda has 18 survivors, the earliest discharged around June 2026 — well inside that interval.
- **Detection capability is strong**, which matters because this is a forecast of *reported* cases: mobile laboratories at Bwera (Kasese) and Arua, <24 h sample transport, national plus 6 regional EOCs, task forces in all 31 high-risk districts, >3,028 VHT members and >3,500 health workers trained, enhanced surveillance and digital Passenger Locator Forms. A re-introduction would very likely be detected and reported quickly — which raises the probability that a true change shows up in the reported curve *and* that it is contained fast.
- **Counter-signal on compliance.** `acceptance_summary.json[9]`: the "disease is not real" denial narrative is recorded across DRC *and Uganda*, and replies to the MoH's 28 July "Uganda is officially Ebola free" post were mixed, including accusations of "crying wolf" — residual distrust that would slow compliance after a further importation.

**Assembled hazard.** Weekly probability of ≥1 newly reported confirmed case in Uganda ≈ **0.04–0.05** — below the naive Jeffreys 0.09 because of the cleared contact base, the closed 42-day window and 51 case-free days, and slightly below last week's 0.05–0.07 on those grounds, but not lower still because Aru and the North Kivu corridors have re-activated. Conditional split of such an event: ~40% establishes renewed sustained transmission in force at the horizon (`reacceleration`), ~48% is an isolated case contained on detection so incidence nets back to flat (`plateau`), ~12% a small cluster that visibly peaks and is extinguished inside the window (`peak_decline`). Because a chain seeded early persists, the **snapshot** probability of `reacceleration` accumulates across horizons while the transient-blip probabilities stay roughly per-week.

### 5.3 Uganda — cases (final)

Anchor: **20 cumulative confirmed cases, 2026-07-28** (WHO corroborates unchanged at 2 Aug); 0 new cases for 37 consecutive reported days; 51 days since the last confirmed case; formally closed, 42-day window completed, WHO verification to 8 Sep. **State: quiescent.**

| horizon | continued_trend | plateau | peak_decline | reacceleration | any_substantial_change |
|---|---|---|---|---|---|
| +1 (2026-08-16) | 0.95 | 0.02 | 0.01 | 0.02 | **0.05** |
| +2 (2026-08-23) | 0.93 | 0.02 | 0.01 | 0.04 | **0.07** |
| +3 (2026-08-30) | 0.91 | 0.03 | 0.01 | 0.05 | **0.09** |
| +4 (2026-09-06) | 0.89 | 0.03 | 0.01 | 0.07 | **0.11** |

Marginally below the prior's 0.06 / 0.08 / 0.11 / 0.12 at +1 to +3 (the 42-day window from the last confirmed case has now closed, 51 days are case-free and every contact is cleared) and essentially unchanged at +4 (Aru re-activated on 5 Aug, the North Kivu corridors carry the largest passenger volumes and North Kivu is the least-controlled province, and points of control on that axis were physically disrupted on 7 Aug).

### 5.4 Uganda — deaths (final)

Anchor: **2 cumulative confirmed deaths, 2026-07-28**; static since early June. WHO additionally carries 1 probable death (3 total deaths, CFR 14.3% on 21 total cases) — the confirmed series is used, consistent with the DRC arm. **State: quiescent.**

| horizon | continued_trend | plateau | peak_decline | reacceleration | any_substantial_change |
|---|---|---|---|---|---|
| +1 (2026-08-16) | 0.97 | 0.01 | 0.01 | 0.01 | **0.03** |
| +2 (2026-08-23) | 0.96 | 0.01 | 0.01 | 0.02 | **0.04** |
| +3 (2026-08-30) | 0.95 | 0.01 | 0.01 | 0.03 | **0.05** |
| +4 (2026-09-06) | 0.94 | 0.01 | 0.01 | 0.04 | **0.06** |

Deaths sit below cases at every horizon: a death requires a case first, then survives the ~9.3-day onset-to-death delay, then the CFR filter — and Uganda's CFR in this chain was **2/20 = 10%** against 42.3% in Ituri and 67.0% in North Kivu, because cases were detected among followed contacts, all patients received remdesivir, and >40 contacts were listed per patient against ~10 in DRC (Africa CDC via Health Policy Watch, 7 Aug). The 0.01 floors reflect that a small cluster could genuinely peak and extinguish inside a horizon week, and that reporting revisions can produce that shape.

---

## 6. Leading indicators to watch

1. **Whether the week ending 2026-08-09 lands inside the plateau band once INSP publishes 8–9 August.** The 3–7 Aug window is Monday–Friday and Sundays read low in this series (54 on 2 Aug, 62 on 26 Jul); a full week between ~500 and ~620 confirms `continued_trend`, below ~480 opens `plateau`/`peak_decline`, above ~700 opens `reacceleration`. Treat the first published value as right-truncated (§1.2).
2. **Ituri apparent test positivity with its sample denominator, stripping re-samplings.** 51.3% (25 Jul) → 20.8–27% across 3–7 Aug on 202–297 samples/day, with one discordant 36.8% on 4 Aug. A sustained stay below ~22% on ≥200 samples/day would start converting the plateau into `peak_decline`; a rebound above ~35% for more than two days means growth resumed regardless of the case count. Apply the 5-percentage-point / 20%-volume corroboration rule from `flexible_summary.json[71]`.
3. **The Ituri responder pay dispute.** Premium halved US$25→US$12; Mongbwalu hospital entrance blocked 3 Aug; CTE CME Bunia hygienist strike slowed admissions 5 Aug; dozens protesting at the governor's office and abandoning facilities 6 Aug; North Kivu demotivation over >2 months' arrears 7 Aug. A full strike across Bunia, Rwampara and Mongbwalu would depress +1/+2 and mimic a peak; its resolution would produce a catch-up spike. **This is the most likely single source of a false turn in either direction.**
4. **The count of affected health zones and any new province.** 49 (1 Aug) → 51 (2 Aug) → **53 (5 Aug)**, with Gombari (Haut-Uélé) and Bafwasende (Tshopo) on the Nia-Nia axis, and Bas-Uélé samples already flowing to Tshopo's laboratory. A sixth affected province, or Haut-Uélé/Tshopo passing ~8 zones each, would make a national plateau untenable.
5. **North Kivu's share of national confirmations and its case fatality.** 67.0% CFR against Ituri's 42.3% on 7 Aug, 39% intra-CTE mortality, incomplete laboratory reporting, 5-of-11-zone reporting completeness, Rt ≈ 1.9–2.0 in Bambu/Butembo/Katwa per `flexible_summary.json[72]`. If North Kivu's share rises while its CFR stays ~25 points above Ituri's, the plateau is Ituri-only and will not hold.
6. **Any new INSP footnote about integration of harmonised provincial databases**, especially for Haut-Uélé, Tshopo and North Kivu. Treat any single-day jump >150 cases as artifact until INSP says otherwise; a repeat of 22 July would produce a spurious `reacceleration`.
7. **Post-mortem swab completion against death alerts, and the community-death share.** Ituri 60 swabs / 99 alerts (2 Aug) → 44 / 74 (7 Aug); community deaths 63–71% of confirmed deaths. Falling alerts *and* falling swabs together are ambiguous between real improvement and reduced reach; rising alerts with flat swabs is a throughput ceiling, not falling mortality.
8. **Reporting completeness itself.** Ituri 10/29 health zones and North Kivu 5/11 on several pillars, Tshopo silent on 7 Aug, Africa CDC carrying denominators forward. Any turn computed while completeness is at these levels is provisional.
9. **Whether an authoritative body endorses a turn.** WHO's next weekly external situation report (Sunday cadence) and any updated Rapid Risk Assessment or IHR Emergency Committee output. As of 5 August WHO AFRO was still demanding "a significant ramp-up"; the first authoritative acknowledgement of a plateau would move `peak_decline` up materially.
10. **Uganda:** any confirmed case before **8 September 2026** would break WHO's post-declaration verification window. Watch the Bwera (Kasese) and Arua mobile-lab positives, alert verifications, and the Kamango/Busunga and Mutwanga/Mpondwe corridors from North Kivu plus Aru/Vurra — Aru's last DRC-side case advanced to 5 August — and the trucking-corridor pathway that produced the 21 June case.

## 7. Key uncertainties

- **Dating of the anchor.** The repository's own processed row label (2026-08-08) and the authoritative sitrep attribution (reporting day 7 August) disagree by one day. The arithmetic (80 + 67 + 89 = 236) settles it in favour of 7 August, and I have used that, but if the upstream label were right the recent daily rate would be 59/day rather than 79/day and the read would shift from "plateau holding" toward "plateau tipping down" — which would raise `peak_decline` at +1/+2 by roughly 0.05–0.08 and lower `continued_trend` correspondingly. **This is the single largest single-assumption risk in the forecast.** It is mitigated by three independent in-repo corroborations of the 5, 6 and 7 August daily counts.
- **Where the 22 July harmonisation excess belongs.** Allocations A, B and C give a 28-day *r* of +0.016, +0.007 and +0.014/day and place the changepoint on 24–26 Jul, 14–20 Jul and 22 Jul respectively. All agree the regime is flat; they disagree on whether a faint upward tilt survives, which is what separates `continued_trend` from `plateau` at the endpoint.
- **Whether the plateau is transmission or detection.** The flat death-to-case ratio (0.50 → 0.51) and halved Ituri positivity on stable volume argue transmission; the strike, the 34%/45% provincial reporting completeness, the community-avoidance evidence and the swab throughput ceiling argue detection. The June–July plateau in this same series was detection and resolved upward — the reason `continued_trend` and `reacceleration` together still carry 0.78 of the +1 mass.
- **Timing of the 4–6 August scale-up.** The Rwankole 100-bed centre, the presidential policy package, the village-centred strategy and the WHO/Africa CDC ramp-up have a 2–4-week lag with wide uncertainty. If they bite early, +2/+3 `peak_decline` is under-stated; if the pay dispute negates them, +3/+4 `reacceleration` is under-stated.
- **North Kivu and the newly affected provinces are the swing.** A national plateau composed of a cooling Ituri (85–87% of cases) plus three North Kivu zones at Rt ≈ 2 plus fresh diffusion into Haut-Uélé and Tshopo is arithmetically unstable; which side wins inside four weeks is the central unknown.
- **Under-ascertainment (2–4×, plus the pre-declaration February–May period WHO acknowledged on 10 August) can change the reported curve's *shape*, not only its level.** Improving ascertainment manufactures apparent re-acceleration; worsening access manufactures an apparent plateau. This forecast is explicitly about the *reported* series.
- **Uganda's hazard is not estimable from 37 zero days.** The 0.04–0.05/week figure is an assembled judgement from a Jeffreys base rate, the cleared contact base, the closed 42-day window, PoE volumes from a May snapshot and the relapse literature — not a fitted quantity.

---

## 8. Self-check (run by `…_write_csv.py`; output `SELF-CHECK: PASS`)

- `continued_trend + any_substantial_change = 1` at all 16 (country, metric, horizon) cells — enforced by construction (`continued_trend` is derived as `1 − any`).
- `any_substantial_change = plateau + peak_decline + reacceleration` at all 16 cells — enforced by construction.
- All 80 probabilities ∈ [0, 1]; none equal to 0.00 or 1.00.
- Death `any_substantial_change` ≤ case `any_substantial_change` at every horizon for both countries (DRC 0.22/0.40/0.52/0.60 ≤ 0.35/0.51/0.61/0.68; Uganda 0.03/0.04/0.05/0.06 ≤ 0.05/0.07/0.09/0.11).
- 40 rows per country, 80 total; header exactly `forecast_date,anchor_date,days_from_anchor,country,metric,event,horizon,horizon_date,probability`.
- Each regime is read as the net change at the endpoint versus the anchor; no monotonicity is forced across horizons (DRC `reacceleration` is near-flat at 0.13→0.17 while `plateau` rises then flattens at 0.28→0.29).
- Every outbreak figure traces to a file listed in §1.1; every method or parameter taken from the web carries a URL and access date in §1.2.
