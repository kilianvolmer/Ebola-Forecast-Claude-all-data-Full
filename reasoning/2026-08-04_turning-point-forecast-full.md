# Turning-point / regime-change forecast — 2026 Bundibugyo virus disease outbreak (DR Congo; cross-border Uganda)

**forecast_date:** 2026-08-04 (run context)
**Output CSV:** `/home/user/Ebola-Forecast-Claude-all-data-Full/forecasts/turning_points/2026-08-04_full.csv` (80 rows = 2 countries x 2 metrics x 5 events x 4 horizons)
**Scripts (this run):**
- `/home/user/Ebola-Forecast-Claude-all-data-Full/reasoning/2026-08-04_turning-point-forecast-full_analysis.py` — weekly incidence, WoW, log-linear r, doubling time, Wallinga–Lipsitch Rt proxy, changepoint scan, Uganda hazard, horizon construction
- `/home/user/Ebola-Forecast-Claude-all-data-Full/reasoning/2026-08-04_turning-point-forecast-full_sim.py` — Monte-Carlo regime classification (300k paths x 3 harmonisation allocations x 8 scenarios)
- `/home/user/Ebola-Forecast-Claude-all-data-Full/reasoning/2026-08-04_turning-point-forecast-full_write_csv.py` — CSV emitter with built-in coherence self-check

This forecast estimates **P(the shape of the curve changes)** — a regime classification. It is **not** a forecast of case or death counts, of spillover, or of under-ascertainment.

**Headline change from the 2026-07-28 prior:** the DRC case curve stopped growing in the week ending 2026-08-02. On the harmonisation-adjusted series, weekly confirmed cases went 460 → 541 → **540** (WoW 1.36 → 1.18 → **1.00**), the 14-day log-linear growth rate collapsed from +0.056/day to **+0.004/day (95% CI −0.030 to +0.038)**, and Ituri apparent test positivity halved from **51.3% (25 Jul) to 23–27% (30 Jul – 2 Aug)** on stable-to-higher sample volume. A changepoint scan puts a break at **22–24 July** under every harmonisation allocation and window tested. `P(any_substantial_change)` for DRC cases therefore rises from the prior's 0.25–0.41 to **0.58–0.63**, with `plateau` the leading change category. The four-week-ago prior's most likely change (plateau) appears to have arrived.

---

## 1. Sources

### 1.1 In-repo outbreak figures — every outbreak number below traces to one of these

| File | Content used | Latest date in file |
|---|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | DRC national cumulative confirmed cases / confirmed deaths, daily (73 reporting days) | **2026-08-02** |
| `data/processed/DRC_numerical_data_daily_metadata.json` | Provenance: INRB-UMIE/BDBV2026-Data `insp_sitrep/processed` CSVs, per-file blob SHAs and raw URLs | latest per-file 2026-08-01 |
| `data/processed/uganda/numerical_data_uganda_cases.csv` | Uganda new + cumulative confirmed cases, daily (66 rows) | **2026-07-28** |
| `data/processed/uganda/numerical_data_uganda_numerical_values.csv` | Uganda snapshot: cumulative deaths, contacts, testing, travellers | 2026-07-28 |
| `data/processed/uganda/numerical_data_uganda_metadata.json` | `dashboard_as_of_date` 2026-07-28, `dashboard_updated_relative` "Updated 7 days ago" | — |
| `data/context-summaries/context_summary.json` | 172 qualitative threads; `report_history` INSP daily to **2026-08-03**, Africa CDC to 2026-08-01, WHO AFRO weekly to 2026-07-26 | 2026-08-03 |
| `data/spread-summaries/spread_summary.json` | 64 location records, per-location status and last confirmed case | 2026-08-02 |
| `data/npi-summaries/npi_summary.json` (136 records) | Sample volumes and positivity, alert management, decontamination, PoE screening, strike status | 2026-08-03 |
| `data/pharma-summaries/pharma_summary.json` (52 records) | Bed capacity / occupancy, admissions and exits, free-care scheme, trial enrolment | 2026-08-03 |
| `data/web_research/{effectiveness,acceptance,other_findings,flexible}_summary.json` | Contact-tracing coverage, strike episode, community resistance, source discrepancies, external growth/Rt estimates, Uganda declaration | accessed to 2026-08-04 |
| `data/raw/bdbv2026_mobility_data/README_bdbv2026_mobility_data.md` + `data/cross-border-movements/processed/cross_border__poe_passengers__static.csv` | Uganda-bound point-of-entry passenger volumes, 7 monitored PoEs | `retrieved_on: 2026-05-18` |

**Reporting cadence verified:** WHO AFRO report dates in `context_summary.json` `report_history` are 2026-05-18, 05-24, 05-31, 06-07, 06-14, 06-21, 06-28, 07-05, 07-12, 07-19, **07-26** — every one a **Sunday**. Week-ending = Sunday confirmed. INSP publishes daily (to 2026-08-03), Africa CDC near-daily (to 2026-08-01).

**Reconciliation on matching dates.** `other_findings_summary.json[8]` records that AFP (Medical Xpress, 2 Aug), the World Socialist Web Site (3 Aug) and the News Agency of Nigeria (3 Aug) all cite **WHO** for **3,605 confirmed cases and 1,587 deaths as of 30 July 2026** — identical to the in-repo INSP row for 2026-07-30. Al Jazeera's government-sourced 3,442/1,521 "as of 30 July" is in fact the DRC Ministry of Communication's **28 July** figure (posted 30 July). The file has no 28 July row (gap 27 Jul → 30 Jul); even-spreading that gap gives 3,360 + 81.7 = **3,442** cases and 1,487 + 33.3 = **1,520** deaths for 28 July — an exact match to the government post. This independently validates both the anchor series and the gap-interpolation used below. Where aggregators differ from WHO/INSP, WHO/INSP is used.

### 1.2 Methods taken from the web (how to forecast — no current-outbreak figures taken from the web)

- **Wallinga J, Lipsitch M.** "How generation intervals shape the relationship between growth rates and reproductive numbers." *Proc R Soc B* 2007;274(1609):599–604. <https://royalsocietypublishing.org/rspb/article-abstract/274/1609/599/48188/> (accessed 2026-08-04). Used for the Rt proxy R = (1 + r/b)^a with a gamma generation interval of shape a = (mean/sd)² and rate b = mean/sd².
- **Nash RK, Bhatia S, Morgenstern C, et al.** "Ebola virus disease mathematical models and epidemiological parameters: a systematic review." *Lancet Infect Dis* 2024;24(12):e762–e773. doi:10.1016/S1473-3099(24)00374-8 — <https://pubmed.ncbi.nlm.nih.gov/39127058/> (accessed 2026-08-04). Random-effect pooled estimates used as priors: **serial interval 15.4 d (95% CI 13.2–17.5)**, incubation 8.5 d (7.7–9.2), **symptom-onset-to-death 9.3 d (8.5–10.1)**, onset-to-recovery 13.0 d. The review explicitly flags that most evidence is Zaire-ebolavirus-derived and that other *Ebolavirus* species are "a key gap in our knowledge" — so these are Zaire priors applied to Bundibugyo with caution.
- **Cori A, Ferguson NM, Fraser C, Cauchemez S.** "A new framework and software to estimate time-varying reproduction numbers during epidemics." *Am J Epidemiol* 2013;178(9):1505–1512 — <https://pubmed.ncbi.nlm.nih.gov/24043437/> (accessed 2026-08-04). The instantaneous-Rt framing used conceptually (and the method used by the external preprint cited in §4.5).
- **US CDC, Center for Forecasting and Outbreak Analytics, "Rt: Estimating the direction of disease transmission"** — <https://www.cdc.gov/cfa-modeling-and-forecasting/modeling-handbook/mh-rt.html> (accessed 2026-08-04). Defines the epidemic peak as "a turning point that occurs when transmission falls below a critical threshold where, on average, each infected person no longer causes more than one new infection", and warns that reporting delays mean recent data are incomplete and require nowcasting. This is the basis for treating the anchor week's flatness as provisional.
- **Historical base rates for how EVD curves plateau, peak and rebound** (used to calibrate how rarely a clear peak-then-decline appears inside a 4-week window):
  - Kivu 2018–2020: 3,470 cases over 1 Aug 2018 – 25 Jun 2020, with **two early waves** (surge 30 Jul–13 Aug 2018, second surge from 24 Sep 2018 linked to armed conflict disrupting interventions), an intervening **steady ~35 cases/week plateau**, a peak only in April 2019 (~8 months in), and a **restart after 52 case-free days** in April 2020. WHO event page <https://www.who.int/emergencies/situations/Ebola-2019-drc-> and *Kivu Ebola epidemic* (Wikipedia, accessed 2026-08-04) <https://en.wikipedia.org/wiki/Kivu_Ebola_epidemic>; Rt trajectory 2.25 → 1.08 → 0.74 documented in Assessing reporting delays and the effective reproduction number, *Epidemics* — <https://www.sciencedirect.com/science/article/pii/S175543651830166X>.
  - **Mbala-Kingebeni P, et al.** "Ebola Virus Transmission Initiated by Systemic Ebola Virus Disease Relapse." *N Engl J Med* 2021;384(13):1240–1247. doi:10.1056/NEJMoa2024670 — <https://pmc.ncbi.nlm.nih.gov/articles/PMC7888312/> (accessed 2026-08-04). A survivor relapsed **149 days after ETU discharge**, infecting 29 people directly and seeding 62 further cases across six health zones over four months. This is the mechanism that keeps Uganda's post-declaration `reacceleration` probability off the floor.

---

## 2. Countries included / excluded

| Country | In-repo status | Decision |
|---|---|---|
| **DR Congo** | `spread_summary.json`: country-level `active`, last confirmed case **2026-08-02**; 51 of 140 health zones across five provinces (Ituri, North Kivu, Haut-Uélé, Tshopo, South Kivu). INSP 2 Aug: "sustained transmission with a high level of viral circulation over weeks 26 to 31". | **Included** |
| **Uganda** | `spread_summary.json`: country-level **`ended`**, last confirmed case 2026-06-21. **Uganda's Ministry of Health declared the outbreak over on 2026-07-28** (Health Minister Chris Baryomunsi; `effectiveness_summary.json[9]`, `other_findings_summary.json[10]`; Al Jazeera and Xinhua both 28 Jul). WHO **DON614 (1 Aug 2026)** records that "WHO monitoring continues for 42 days from Uganda's outbreak end declaration date of 28 July 2026 to confirm no missed transmission chains" (`flexible_summary.json[50]`). The MoH dashboard has not updated since 28 Jul. | **Included, with an explicit caveat.** Under a strict reading of the "not formally closed" criterion Uganda would now be **excluded**: it is formally closed. It is retained because (i) the parent request explicitly covers cross-border Uganda; (ii) WHO's own 42-day verification window runs from 28 Jul to **8 September 2026** — beyond horizon +4 (30 Aug) — so the event is declared over but not yet verified free of missed chains; (iii) the declaration was **early** relative to a 42-day countdown from the 16 Jul discharge (which would have ended ~27 Aug, i.e. between +2 and +3), and the three published accounts of the countdown start date are mutually inconsistent (`other_findings_summary.json[10]`: Al Jazeera counts from 16 Jun, Xinhua says the ministry justified an early declaration, Matooke Republic 16 Jul implied ~27 Aug). The salient regime question for Uganda is therefore **post-declaration re-emergence only**. |
| **France** | `spread_summary.json`: `silent`, first/last case 2026-06-24 — single imported case (ALIMA physician), recovered and discharged 4 Jul 2026 | **Excluded** — single imported, recovered case, no transmission chain. Noted per the definition. |
| **Germany** | `spread_summary.json`: no first/last case date — single medical evacuation to a Frankfurt high-level isolation unit | **Excluded** — single evacuated case, no local chain. Noted per the definition. |
| South Sudan, Kenya, Burundi, Rwanda, Angola, Tanzania, CAR, Congo, Ethiopia, Zambia | WHO Priority 1B/2 preparedness countries; no confirmed cases | **Excluded** — at-risk, not affected. |

---

## 3. Frame

- `forecast_date` = **2026-08-04** (Tuesday).
- Horizons = the next four weekly reporting week-endings (Sunday, verified in §1.1) on/after `forecast_date`.

| horizon | horizon_date | weekday | DRC `days_from_anchor` (anchor 2026-08-02) | Uganda `days_from_anchor` (anchor 2026-07-28) |
|---|---|---|---|---|
| +1 | 2026-08-09 | Sunday | 7 | 12 |
| +2 | 2026-08-16 | Sunday | 14 | 19 |
| +3 | 2026-08-23 | Sunday | 21 | 26 |
| +4 | 2026-08-30 | Sunday | 28 | 33 |

Each horizon is a **point-in-time snapshot** — the regime at `horizon_date` versus the anchor trajectory, not a cumulative "emerged by +k". Probabilities are therefore **not** forced monotone in k. Paths that rise then fall back (or fall then recover) net to `plateau`.

### 3.1 Anchors

| Country | anchor_date | Cumulative confirmed cases | Cumulative confirmed deaths | Source |
|---|---|---|---|---|
| DRC | **2026-08-02** | **3,802** | **1,707** | `DRC_numerical_data_daily.csv` last row (INSP sitrep published 2026-08-03 for reporting day 2 Aug) |
| Uganda | **2026-07-28** | **20** | **2** | Uganda MoH dashboard snapshot, `numerical_data_uganda_*.csv`; `dashboard_as_of_date` 2026-07-28 |

### 3.2 Operational definition of the four regimes (stated explicitly, because the anchor is ambiguous)

The DRC anchor is genuinely ambiguous: the **established** regime is growth (28-day r = +0.0220/d, 95% CI +0.0098 to +0.0342, significantly > 0; Rt proxy 1.22–1.38 on the 21–28-day windows; both WHO on 26 Jul and INSP on 2 Aug describe sustained/intensifying transmission), while the **latest single week** reads exactly flat and is the datum most exposed to consolidation revision, provider strike and provincial reporting blackout.

I therefore treat the anchor regime as **growth that has just decelerated sharply — a candidate but unconfirmed turning point** — rather than as an established plateau. This keeps the four categories non-degenerate (if the anchor were declared "flat", `plateau` and `continued_trend` would be the same event). Concretely, classifying on the smoothed 2-week weekly log-growth ĝ at the horizon endpoint:

| regime | operational threshold |
|---|---|
| `plateau` | −0.07 ≤ ĝ ≤ +0.07 (weekly incidence flat within ±7%, WoW 0.93–1.07): the observed levelling is confirmed and still in force |
| `peak_decline` | ĝ < −0.07 **and** endpoint weekly incidence below the running maximum: clear peak passed, sustained decline |
| `reacceleration` | ĝ ≥ +0.25 (WoW ≥ 1.28): marked step up on both the last week (0.00) and the 4-week mean (+0.13) — includes a documented consolidation/backfill that restores the growth path |
| `continued_trend` | +0.07 < ĝ < +0.25: the flat week proves to be noise, truncation or suppression and growth persists at broadly the recent pace |

For **Uganda**, at zero reported incidence and formally closed, the salient change is `reacceleration` = renewed reported transmission (a new confirmed case with an onward chain in force at the endpoint). `plateau` there means a transient single detection that is contained, so incidence at the endpoint nets back to flat; `peak_decline` means a small cluster that visibly peaks and is extinguished inside the window.

---

## 4. DR Congo — dynamics read

### 4.1 Interpolation and the documented retrospective backfill

The anchor file has 73 reporting days with 6 gaps (14→17 May, 11→13 Jun, 25→27 Jun, 27→29 Jun, 15→17 Jul, **27→30 Jul**). Gap increments are spread evenly across the missing days; the 27→30 Jul gap (+245 cases / +100 deaths over 3 days = 81.7 / 33.3 per day) is validated against the DRC Ministry of Communication's 28 July figures (§1.1).

Documented retrospective attachments, all from `context_summary.json` (INSP footnotes verbatim):

| date | event | size |
|---|---|---|
| 2026-07-22 | INSP "integrated the harmonised provincial databases of Ituri and North Kivu"; footnotes that "the large increases observed in the cumulative counts result mainly from the integration of the harmonised provincial databases and **do not reflect only the notifications of the last 24 hours**" | raw increment **+369 cases / +236 deaths**; neighbour-mean (20, 21, 23, 24 Jul) replacement 70.8 / 37.8 → **excess +298 cases / +198 deaths** |
| 2026-07-26 | North Kivu deaths harmonisation, Katwa | −2 deaths |
| 2026-07-27 | North Kivu deaths harmonisation | +11 deaths added retrospectively |
| 2026-07-30 | the 7 Haut-Uélé deaths "under harmonisation" integrated (province to 53 cases / 28 deaths) | +7 deaths |
| 2026-08-02 | North Kivu cumulative deaths advanced 23 units although **only 14 confirmed deaths were recorded in the 24 hours** (nine earlier deaths attached retrospectively; Katwa +6 cases/+14 deaths, Butembo −1 case/+2 deaths); Haut-Uélé cumulative deaths raised 30 → 34 | **≈ +13 retrospective deaths** |

Africa CDC independently attributed the ~50% weekly rise in the death toll to "a backlog of cases and deaths that had not yet been confirmed or recorded" (Al Jazeera 30 Jul; `other_findings_summary.json[11]`).

Because the destination of the 22 July excess is unknowable from the published data, three allocations are carried throughout:

- **A (base, weight 0.45):** excess removed via neighbour-mean replacement.
- **B (weight 0.40):** excess redistributed backward pro-rata over the four weeks ending 19 Jul.
- **C (weight 0.15):** raw series, excess left where published.

### 4.2 Weekly incidence (week-ending Sunday) under all three allocations

**Confirmed cases**

| week ending | A (neighbour-mean) | WoW | B (back-spread) | WoW | C (raw) | WoW |
|---|---|---|---|---|---|---|
| 2026-06-21 | 240.0 | 0.93 | 240.0 | — | 240 | 0.93 |
| 2026-06-28 | 255.5 | 1.06 | 310.9 | 1.30 | 255 | 1.06 |
| 2026-07-05 | 320.5 | 1.25 | 390.0 | 1.25 | 320 | 1.25 |
| 2026-07-12 | 339.0 | 1.06 | 412.5 | 1.06 | 339 | 1.06 |
| 2026-07-19 | 460.0 | 1.36 | 559.8 | 1.36 | 460 | 1.36 |
| 2026-07-26 | 540.8 | 1.18 | 540.8 | **0.97** | 839 | 1.82 |
| **2026-08-02** | **540.0** | **1.00** | **540.0** | **1.00** | **540** | **0.64** |

**Confirmed deaths** (A includes the death-only retrospective corrections in §4.1; the bracketed A figures omit them)

| week ending | A | WoW | B | WoW | C (raw) | WoW |
|---|---|---|---|---|---|---|
| 2026-07-12 | 198.0 | 1.40 | 254.1 | 1.40 | 198 | 1.40 |
| 2026-07-19 | 248.0 | 1.25 | 318.2 | 1.25 | 248 | 1.25 |
| 2026-07-26 | 273.8 | 1.10 | 271.8 | 0.85 | 470 | 1.90 |
| **2026-08-02** | **239.0** | **0.87** | **270.0** | **0.99** | **270** | **0.57** |

**All three allocations agree that the growth regime has ended.** They differ only on whether the curve is flat (A: one flat week; B: two flat weeks with the peak in the week ending 19 Jul) or already falling (C, which is artefact-driven). Deaths read flat (WoW 0.99 without the death-backfill correction) to declining (WoW 0.87 with it).

7-day rolling mean of adjusted daily incidence (A): cases 36.5 (28 Jun) → 45.8 → 48.4 → 65.7 → 77.2 (26 Jul) → **77.1 (2 Aug)**; deaths 16.1 → 20.2 → 28.3 → 35.4 → 39.1 → **34.1**.

### 4.3 Growth rate, doubling time, Rt proxy

Log-linear regression of log(daily incidence) on time, allocation A, windows ending 2026-08-02:

| metric | window | r (per day) | 95% CI | doubling / halving time |
|---|---|---|---|---|
| cases | 10 d | **−0.0570** | −0.0973 … −0.0167 | halving 12.2 d |
| cases | 14 d | **+0.0042** | −0.0295 … +0.0378 | 166 d (indistinguishable from flat) |
| cases | 21 d | +0.0136 | −0.0027 … +0.0298 | 51.1 d |
| cases | 28 d | **+0.0220** | +0.0098 … +0.0342 | 31.5 d |
| deaths | 10 d | −0.0326 | −0.0672 … +0.0020 | — |
| deaths | 14 d | −0.0088 | −0.0296 … +0.0120 | — |
| deaths | 21 d | −0.0011 | −0.0111 … +0.0090 | — |
| deaths | 28 d | +0.0107 | −0.0009 … +0.0223 | 64.7 d |

Sensitivity: under allocation B the 21-day case r is +0.0011 and the 28-day +0.0115; under C the 14-day case r is −0.0285. Deaths under B: 21-day −0.0098, 28-day +0.0017.

**Comparison with the prior run (anchor 25 Jul):** cases 14-day r was +0.0562, 21-day +0.0322, 28-day +0.0316. The 14-day rate has fallen by an order of magnitude; the 28-day rate has fallen by ~30%. The r computed from **cumulative endpoints** is still +0.030 to +0.032/day, but that measure is contaminated by the 22 July level shift and is not usable here.

**Wallinga–Lipsitch Rt proxy** (gamma generation interval), allocation A:

| GI mean / sd | Rt from 14-d r | Rt from 21-d r | Rt from 28-d r |
|---|---|---|---|
| 14.0 / 9.0 d | 1.06 | 1.20 | 1.34 |
| **15.4 / 9.3 d** (Nash 2024 pooled SI) | **1.07** | **1.22** | **1.38** |
| 12.0 / 5.2 d | 1.05 | 1.17 | 1.29 |

95% CI on the 14-day estimate: Rt ∈ **[0.61, 1.70]**; on the 21-day estimate: Rt ∈ **[0.96, 1.53]**.

**This is the single most important quantitative change from the prior.** Four weeks ago Rt sat at 1.5–2.1 with the lower CI bound never touching 1. It is now **1.07–1.38 with the lower bound at or below 1**. Rt is hovering around the peak threshold defined by CDC (§1.2) rather than sitting comfortably above it. Reaching a clear, sustained decline no longer requires a 35–55% transmission reduction — it requires roughly 5–25%.

### 4.4 Changepoint scan

Single-break piecewise log-linear fit of log(daily adjusted cases), all three allocations x three windows:

| alloc | window | single-slope r | best break | r before | r after | F(2, n−4) |
|---|---|---|---|---|---|---|
| A | 35 d | +0.0223 | **2026-07-24** | +0.0229 | −0.0570 | 3.65 |
| A | 42 d | +0.0228 | **2026-07-24** | +0.0229 | −0.0570 | 3.85 |
| A | 49 d | +0.0221 | **2026-07-24** | +0.0216 | −0.0570 | 3.74 |
| B | 35 d | +0.0142 | 2026-07-24 | +0.0166 | −0.0570 | 2.73 |
| B | 42 d | +0.0166 | 2026-07-24 | +0.0189 | −0.0570 | 3.09 |
| B | 49 d | +0.0201 | 2026-07-24 | +0.0233 | −0.0570 | 3.60 |
| C | 35–49 d | +0.024 to +0.025 | 2026-07-22 | +0.021 to +0.023 | −0.0860 | 8.10–9.41 |

A break at **22–24 July** is preferred under every allocation and every window, with r flipping from ~+0.02/day to −0.057…−0.086/day (F ≈ 2.7–9.4, i.e. p ≈ 0.08 to <0.001). Allocation A's break date coincides with the harmonisation date, which is a red flag — but allocation **B**, which *back-spreads* the excess and so creates no hole on 22 July, still finds the same break at 24 July with F = 3.1–3.6 (p ≈ 0.03–0.06). The break is therefore not purely an artefact of the adjustment. The death series shows no stable break under allocation A (best breaks at 1–6 Jul with implausible signs), consistent with deaths being both noisier and lagged.

### 4.5 Confounder / reporting-artifact assessment

**Artifacts that could mimic a turn without a transmission change (downward — inflating `plateau`/`peak_decline`):**

1. **Progressive consolidation / right-truncation (large, and historically upward).** INSP repeats in every report 30 Jul – 2 Aug that "recent fluctuations … must be interpreted with caution because of notification delays and the progressive consolidation of the data", and shades the most recent week of its onset curve as potentially incomplete. The 22 July event shows revisions of +298 cases / +198 deaths. Pending items at the anchor: Tshopo's fifth health zone (Wanie-Rukula, case confirmed 29 Jul) is **still excluded from the cumulative counts pending harmonisation** on 30 Jul, 31 Jul and 1 Aug. **Any consolidation would raise the flat week and reveal continued growth.** This is the single largest artifact risk in the *upward* direction.
2. **Responder strike, live at the forecast date.** INSP's second-ranked challenge on 30 Jul, 31 Jul, 1 Aug and 2 Aug remains "non-payment of providers (strike in the Bunia and Rwampara health zones)". `effectiveness_summary.json[14]`: government bonus disbursement began 29 Jul (Actualité.cd), then the daily risk premium was **halved from US$25 to US$12** at Elikya, Rwampara and Lita, and on **Monday 3 August** nurses, hygienists, sanitation staff and lab technicians **blocked the main entrance of Mongbwalu general referral hospital** over three months of unpaid salaries with a 24-hour ultimatum (Radio Okapi, Journal de Kinshasa, both 3 Aug). Bunia, Rwampara and Mongbwalu are the three largest Ituri foci (Mongbwalu alone was reallocated to 482 cases in the 22 Jul harmonisation). A depressed +1 week is a live possibility that would mimic a peak.
3. **Community-acceptance collapse in North Kivu, suppressing presentation.** `acceptance_summary.json[13]`: Butembo Kyaghala burial team confronted and body handled by residents (31 Jul); Beni Cité Belge ambulance **stoned** while transferring a suspected patient (1 Aug); **Crinovic hospital and the Zawadi health post burned 30 Jul – 1 Aug**; both outlets draw the comparison with the rumour-driven disruption of the 2018–20 North Kivu response. `acceptance_summary.json[14]` (AP, 3–4 Aug): pregnant women avoiding facilities in Ituri, prenatal registrations at one Bunia clinic falling from ~60/month to ~10, and the share of Ituri maternal deaths outside health centres rising from 9.1% to 17.4% between 25 May and 19 Jul.
4. **Extension-province reporting blackout.** Haut-Uélé presented **no alert-management slide** on 1 and 2 Aug (indicators "not available", excluded from national totals); its contact follow-up was frozen at the identical 66.7% (375/562) for three consecutive days; only **1 of its 13 planned laboratories** is operational and it received/analysed just **4 samples on 2 Aug**. **Tshopo transmitted no deck at all for 2 August** and reported no specimen for 1 August (cumulative 7 positives of 51 tests). Only 4 of Tshopo's 19 and 10 of Haut-Uélé's 33 planned points of entry are activated. These provinces are effectively invisible at the anchor, so national counts understate them now and will catch up later.
5. **Post-mortem swab throughput ceiling (deaths).** Ituri: 72 death alerts / 54 burials (56%) / 42 swabs on 30 Jul; 71 alerts / 48 burials / 34 swabs on 1 Aug; **99 alerts / 81 burials / 60 swabs on 2 Aug**. Reluctance to post-mortem sampling with community resistance and insecurity targeting burial teams remains INSP's **first-ranked** challenge every day 30 Jul – 2 Aug (nine refusals persisting on 2 Aug at Nia-Nia, Mandima, Bunia, Nyankunde). 60.9% of Ituri's confirmed deaths on 2 Aug were community deaths; 209 of North Kivu's 285 cumulative confirmed deaths occurred in the community; Al Jazeera (30 Jul) reports 63% of confirmed deaths in the preceding two weeks occurred outside treatment centres. **Rising death alerts with flat confirmed deaths is a swab-capacity signature, not falling mortality.**
6. **Detection-ceiling precedent in this very series.** `flexible_summary.json[11]` (medRxiv preprint, Bouhentala, 17 Jul 2026, doi 10.64898/2026.07.16.26358218): Richardson–Lucy deconvolution of onsets plus the Cori method gave reconstructed Rt = 1.28 on 7 Jul and found **confirmed cases plateauing at 40–52/day for 18 days (25 Jun – 13 Jul)**; the author argued a flat case count with a rising death-to-case ratio was inconsistent with a genuine transmission plateau and read it as **saturated case detection, not a turning point**. That earlier plateau resolved **upward** (to 66–77/day). One apparent plateau in this series has already been a false turn.

**Discriminating evidence that the current turn is at least partly real:**

7. **Ituri apparent test positivity halved on stable-to-higher sample volume.** `npi_summary.json[5]`: 25 Jul **51.3% (115/224)** — the outbreak record — then 30 Jul **25.7% (62/241)**, 31 Jul **27.1% (64/238)**, 1 Aug **23.1% (67/290)**, 2 Aug **25.2% (53/210)**. Sample volumes are equal or higher and positivity halved. A detection ceiling implies **high and rising** positivity (you test only the sickest); testing scale-up implies falling positivity **and** rising case counts. Halved positivity on unchanged volume with flat counts is the signature of genuinely falling incidence in the epicentre. The prior run named Ituri positivity "the cleanest discriminator between real transmission change and testing artifact"; it has moved decisively.
8. **The weekly death-to-case ratio is flat to falling, not rising** — 248/460 = 0.54 (wk 19 Jul), 274/541 = 0.51 (wk 26 Jul), 239/540 = 0.44 (wk 2 Aug). This removes the specific inconsistency the medRxiv author used to reject the June–July plateau.
9. **Isolation load and Ituri occupancy fell while beds increased.** National patients in isolation 748 (30 Jul, 71.3% of 1,049 beds) → 760 (72.4%) → **690 (65.7%)** → **707** on 1,050 beds; Ituri 63.8% → 63.9% → 58.0% → **57.0%** on 821 beds; Nizi CTE 322% (30 Jul) → 144% (1 Aug).
10. **The epicentre's share of new confirmations fell.** Ituri: 88.8% of the day's confirmations on 27 Jul → 71.2% (30 Jul) → 76.8% → 66.2% → **67.2%** (2 Aug); its share of cumulative cases 88.9% → **87.2%**.
11. **Contact follow-up of listed contacts improved in Ituri** to 83.4% (1 Aug) and 82.1% (2 Aug) from 75.5% (30 Jul), and Ituri's 24-hour alert-investigation rate recovered from 70.0% (30 Jul) to 86.1% (1 Aug); national alert investigation 84.1% → 78.7% → 87.2% → **92.0%**.
12. **Response scale-up timing.** The July surge (16 labs, +ETC beds, free-care preparation, new national Incident Manager Prof. Steve Ahuka in Bunia from 22 Jul, PM and presidential engagement 23 Jul) has a 2–4-week effect lag and would be expected to bite exactly now. A 100-bed centre — the DRC's largest — was reported by UN OCHA as due to open in the week of 3 August (`effectiveness_summary.json[15]`), and an Ebola transit centre opened at the Kigonze displacement camp.

**Upward forces (toward `continued_trend` / `reacceleration`):**

13. **North Kivu is re-accelerating and is grossly under-detected.** INSP 2 Aug: North Kivu concentrates **31.0% of the day's new cases**, passes 400 confirmed (414 after harmonisation), reaches a **twelfth affected health zone of 34** (Lubero's first case, and Vuhovi reactivated, taking the national total from 49 to **51 of 140 health zones**), and shows a case fatality of **68.8% against 41.7% in Ituri** — a 27-point gap INSP reads as **very late detection**. 48% of its validated suspects that day were community deaths; intra-treatment-centre mortality 35%; bed occupancy **131.9% on 141 beds** whose capacity has not been reported for seven cycles, which INSP calls "the most acute point of tension in the national system"; only 2 of 11 treatment centres and none of 36 transit centres built to standard; 5 of 30 ambulances and 0 of 20 hearses functional; no health zone free of IPC stockouts. Ituri's deceleration and North Kivu's acceleration can net to a plateau — the modal "change" path — but North Kivu can also drive the national curve back up.
14. **No deployable vaccine.** The world's first BDBV vaccine (ChAdOx1 BDBV, Oxford BD-Ebov / BD-EBOV-01) dosed its **first volunteer on 24 July 2026** in a 50-adult Phase 1 in Oxford; 620,000 doses are stockpiled by the Serum Institute but **nothing is deployed in DRC or Uganda** and no efficacy data exist (`flexible_summary.json[54]`, `effectiveness_summary.json[8]`). Therapeutic trial enrolment is **22 participants cumulative** (19 on product/placebo, 3 on remdesivir) as of 1 Aug (`pharma_summary.json[29,32]`) — no population-level effect within four weeks. The tool that bent the 2018–20 Kivu curve is absent.
15. **Contact tracing still covers ~10% of expected contacts.** Africa CDC via Xinhua (22 Jul): of ~97,000 contacts that should have been traced, ~10,000 identified and 8,500 actively followed; STAT/AP (22 Jul): <9% of expected contacts monitored and ~80% of new cases from unknown chains. National follow-up of *listed* contacts was 75.3% (30 Jul) → 78.0% → 80.1% → **79.2% (2 Aug)**, all far below the 95% threshold, and the WSWS (3 Aug) reports the listed-contact rate **falling** from 82% in mid-July to 78.3% on 28 Jul. Three Ituri health zones with cumulative cases (Kambala, Logo, Damas) still have **no contact listed at all**; Mangala alone accounts for 904 of the 2,062 contacts not seen.
16. **Structural weaknesses unchanged.** Only **181 of Ituri's 1,170 health facilities (15%)** have a functional triage unit; 140–142 infected frontline providers with 41–43 deaths in Ituri (CFR ~30%); household decontamination within 48 h at 34.6–38.9%; absconding continuing (2 on 30 Jul, 4 on 1 Aug, 2 on 2 Aug in Ituri; an escaped case recovered at Pawa); insecurity (CODECO, ADF) and burial-team attacks in INSP's first-ranked challenge every day; the Ituri free-care scheme costed at **US$2.21–3.98 M/month** with the enabling directive still unissued and phase 2 not started; a reported decline in US aid (`other_findings_summary.json[13]`).
17. **Under-ascertainment 2–4x** (WHO DG "more than double", STAT/AP "two to four times"; `other_findings_summary.json[1]`). The reported and true curves can diverge in **shape**, not only level: improving ascertainment manufactures apparent re-acceleration, worsening access manufactures apparent plateau.
18. **Authoritative assessments have not yet endorsed a turn.** WHO 26 Jul: the outbreak "continued to intensify … the sustained increase in transmission and mortality indicates that the outbreak remains uncontrolled", and it is now the largest BDBV outbreak on record. INSP 30 Jul – 2 Aug: "sustained transmission with a high level of viral circulation over weeks 26 to 31". Neither has declared a plateau. WHO's next IHR Emergency Committee meets **18 August 2026** with an updated Rapid Risk Assessment in preparation (`flexible_summary.json[50]`) — inside the window, between +2 and +3.

### 4.6 Quantitative anchoring (simulation)

`2026-08-04_turning-point-forecast-full_sim.py`, 300,000 paths per allocation, mixed A/B/C at 0.45/0.40/0.15. Weekly log-growth is AR(1) (φ = 0.35) around a mean with an **uncertain control drift** δ ~ N(−0.035, 0.045)/week — so ~22% of paths still have an *accelerating* mean — plus per-week reporting-artifact hazards (backfill 15%, disruption 15%, calibrated on the events in §4.1 and §4.5). Deaths are a lagged convolution of the case path (weights 0.45/0.35/0.20 at lags 1/2/3 weeks) times a drifting reported-CFR, which enforces the case-to-death lag structurally, with additional retrospective-attachment (20%) and swab-suppression (18%) hazards.

Simulated `any_substantial_change` for **cases**:

| scenario | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| base (smoothed classifier) | 0.77 | 0.68 | 0.71 | 0.75 |
| base, forward-only classifier | 0.72 | 0.68 | 0.71 | 0.75 |
| forward-only, allocation A only | 0.66 | 0.62 | 0.66 | 0.71 |
| forward-only, allocation B only | 0.72 | 0.69 | 0.72 | 0.76 |
| smoothed, allocation C dropped | 0.74 | 0.66 | 0.69 | 0.74 |
| no control drift (δ = 0) | 0.73 | 0.63 | 0.65 | 0.68 |
| strong control (δ = −0.07/wk) | 0.80 | 0.73 | 0.78 | 0.83 |
| artifacts off | 0.81 | 0.65 | 0.69 | 0.74 |
| artifacts high (25%/25%) | 0.75 | 0.69 | 0.71 | 0.75 |
| higher base growth (+0.05 shift) | 0.72 | 0.63 | 0.66 | 0.71 |

For **deaths** the base run gives 0.85 / 0.63 / 0.70 / 0.71, and forward-only allocation A gives 0.55 / 0.52 / 0.65 / 0.67.

**Judgement adjustments applied on top of the simulation (all downward on `any_substantial_change`, and specifically on `peak_decline`):**

- **The classifier's `continued_trend` band is narrow by construction** (+0.07 < ĝ < +0.25, width 0.18 against a weekly innovation sd of ~0.12), so the simulation mechanically over-produces "change". A reader of the curve would treat a wider neighbourhood of the current state as "no substantial change".
- **Right-truncation cuts the other way from the simulation's symmetric noise.** Consolidation in this series has historically been **upward and large**; the +1 and +2 observations will initially under-read. Mass moves from `plateau`/`peak_decline` to `continued_trend`/`reacceleration`.
- **`peak_decline` is held well below the simulation.** Rt is 1.07–1.38 with the lower CI bound only just at 1; there is no vaccine; ~10% of expected contacts are ever identified; ~80% of cases arise off known chains; North Kivu is expanding with 69% CFR; and the historical base rate is against it (Kivu 2018–20 peaked ~8 months in with several intervening plateaus and re-accelerations; the current outbreak is ~4 months from its 1 April index cluster). A *clear peak followed by sustained decline* confirmed inside four weeks remains a minority outcome even now.
- **`plateau` carries most of the change mass**, because (i) the anchor already reads flat, (ii) several plausible mechanisms produce levelling rather than decline (Ituri cooling offset by North Kivu growth; swab-throughput ceiling; strike suppression that reverts), and (iii) the June–July precedent in this series was a plateau, not a decline.
- **`reacceleration` is raised above the prior's 0.10–0.11 to 0.13–0.14**, on the pending Tshopo/Haut-Uélé harmonisations, the Haut-Uélé and Tshopo reporting blackouts, North Kivu's two new health zones and 31% share of new cases, and the demonstrated size of backfill events.
- **Deaths are held below cases at every horizon** (§4.8).

### 4.7 DRC — cases (final)

Anchor: **3,802 cumulative confirmed cases, 2026-08-02**; ~77 confirmed/day 7-day mean; r = +0.004/d (14 d), +0.014/d (21 d), +0.022/d (28 d); Rt proxy 1.07–1.38; changepoint 22–24 Jul. **State: growth has stalled — decelerating sharply into a candidate plateau, not yet confirmed.**

| horizon | continued_trend | plateau | peak_decline | reacceleration | any_substantial_change |
|---|---|---|---|---|---|
| +1 (2026-08-09) | 0.42 | **0.35** | 0.09 | 0.14 | **0.58** |
| +2 (2026-08-16) | 0.40 | **0.33** | 0.14 | 0.13 | **0.60** |
| +3 (2026-08-23) | 0.38 | **0.30** | 0.19 | 0.13 | **0.62** |
| +4 (2026-08-30) | 0.37 | 0.26 | 0.23 | 0.14 | **0.63** |

`plateau` is the modal single regime at +1 to +3 and is essentially tied with `continued_trend` at +4. `peak_decline` climbs monotonically as the response scale-up and the falling Rt have more time to convert levelling into decline; `plateau` correspondingly eases at +4 because a pure four-more-weeks plateau is less likely than the situation resolving one way or the other. `reacceleration` is roughly flat per-week: the harmonisation and North Kivu risks are ongoing rather than accumulating.

### 4.8 DRC — deaths (final)

Anchor: **1,707 cumulative confirmed deaths, 2026-08-02**; ~34/day 7-day mean (down from 39.1); adjusted weekly WoW **0.87** (0.99 without the death-backfill correction); r = −0.009/d (14 d), −0.001/d (21 d), +0.011/d (28 d). **State: growth has stopped; flat to mildly declining, but the reported series is supply-limited by post-mortem swabbing and contaminated by retrospective attachment.**

| horizon | continued_trend | plateau | peak_decline | reacceleration | any_substantial_change |
|---|---|---|---|---|---|
| +1 (2026-08-09) | 0.50 | **0.32** | 0.08 | 0.10 | **0.50** |
| +2 (2026-08-16) | 0.46 | **0.31** | 0.12 | 0.11 | **0.54** |
| +3 (2026-08-23) | 0.42 | **0.29** | 0.17 | 0.12 | **0.58** |
| +4 (2026-08-30) | 0.40 | 0.26 | 0.21 | 0.13 | **0.60** |

Death change probabilities are held **below** the corresponding case probabilities at every horizon (0.50 ≤ 0.58, 0.54 ≤ 0.60, 0.58 ≤ 0.62, 0.60 ≤ 0.63), consistent with onset-to-death 9.3 d (Nash 2024) plus post-mortem swab and confirmation delay — a 1–3 week lag. The case break dates to 22–24 July, so the corresponding death break is due between roughly 2 and 16 August, i.e. at +1 to +2; the gap between the death and case probabilities therefore **narrows** with horizon rather than widening. The near-horizon death regime is more strongly pinned to the current trend because the reported death count is throughput-limited (99 Ituri death alerts against 60 swabs on 2 Aug) and because ~31 of the week's 270 reported deaths were retrospective attachments — both of which make the reported death series a noisy read on the underlying turn.

---

## 5. Uganda — dynamics read

### 5.1 State

- Cumulative confirmed cases **20**; cumulative deaths **2**; 18 recoveries; 0 current admissions (dashboard as-of **2026-07-28**; `dashboard_updated_relative` "Updated 7 days ago", i.e. no update since).
- **New confirmed cases 0 every day from 2026-06-22 to 2026-07-28 — 37 consecutive reported zero-incidence days** in the anchor file. Last confirmed case **2026-06-21** (a truck driver on the DRC–Uganda international route); **44 days** from that case to `forecast_date`.
- All **831–836** contacts identified since the start completed 21-day follow-up; **0** under active follow-up since 13 July. 594 alerts verified, 2,482 persons tested, 5,465 travellers screened.
- **Uganda's Ministry of Health declared the outbreak over on 2026-07-28.** WHO DON614 (1 Aug) accepts 28 July as the end date and runs its own 42-day verification to **8 September 2026** — after horizon +4.
- No growth rate, doubling time or Rt is estimable from 37 zero days. **State: quiescent / formally closed.** The salient regime change is `reacceleration`.

### 5.2 Re-emergence / re-introduction hazard

**Empirical base rate.** Zero detected cases in 5.29 weeks of quiescence in the anchor file. A Jeffreys posterior mean for a Poisson weekly rate with 0 events in T weeks is 0.5/T = **0.095/week**, giving P(≥1 detected case in a week) = 0.090; the rule-of-three 95% upper bound is 0.568/week. That base rate is an over-estimate for the *current* configuration for three reasons: the quiescence was achieved with all contacts cleared, the chain fully reconstructed (Uganda MoH, 28 Jul: "all confirmed cases epidemiologically linked, transmission chains reconstructed and all identified contacts placed in institutional quarantine"), and 44 days now elapsed since the last case — longer than one BDBV incubation-plus-serial interval.

**Pressure that keeps it off the floor:**

- **Cross-border flow, concentrated on the newly accelerating province.** `cross_border__poe_passengers__static.csv` (retrieved 2026-05-18): 7 monitored PoEs carry **≈4,357 passengers/day** into Uganda — Kamango/Busunga **1,308**, Mutwanga/Mpondwe **1,047**, Mahagi/Goli 593, Aru/Vurra 566, Ariwara/Odramacaku 448, Boga/Ntoroko 264, Binza/Busanza 131. The two largest by far are the **North Kivu** corridors, and North Kivu is precisely where transmission is now accelerating (§4.5 item 13) and where community acceptance is collapsing. This is a static May snapshot predating the 27 May official-crossing closures, so it bounds formal flow; informal crossings are WHO's stated residual pathway. Africa CDC's briefs of 30–31 Jul and 1 Aug call for **borders to be kept open safely with maintained screening**, which if implemented raises formal flow relative to closure.
- **DRC border health zones remain active.** `spread_summary.json`: Mahagi last confirmed case 2026-07-27, Aru 2026-07-22, Ariwara 2026-07-20 — all `active`. Africa CDC states in each of its 30 Jul, 31 Jul and 1 Aug briefs that Mahagi, Aru and Ariwara **"require sustained cross-border readiness even though Uganda's outbreak has been declared over"**. WHO (26 Jul) keeps Uganda and South Sudan at **high risk of importation** along the Ariwara–Aru–Mahagi and Beni–Kasindi corridors.
- **The declaration may have been early.** WHO's own 42-day countdown from the 16 July discharge would have ended ~27 August — between +2 and +3. If the countdown properly started on 16 July rather than 16 June, a late-emerging case from a residual chain is possible inside this window.
- **Survivor relapse.** Mbala-Kingebeni et al. (*NEJM* 2021) document a Kivu survivor relapsing **149 days after ETU discharge** and seeding 91 cases across six health zones. Uganda has 18 survivors, the earliest discharged around June 2026 — well inside that interval. The Kivu 2020 restart after **52 case-free days** is the same lesson.
- **Detection capability is strong**, which matters because this is a forecast of *reported* cases: mobile laboratories at Bwera (Kasese) and Arua confirmed operational, <24 h sample transport, national plus 6 regional EOCs, task forces in all 31 high-risk districts, >3,028 VHT members and >3,500 health workers trained, enhanced surveillance and digital Passenger Locator Forms still in place (WHO 26 Jul). A re-introduction would very likely be detected and reported quickly — raising the probability that a true change appears in the reported curve, and also that it is contained fast.
- **Counter-signal on compliance.** `acceptance_summary.json[18]`: replies to the MoH's 28 July "Uganda is officially Ebola free" post were mixed, including accusations of "crying wolf" — residual distrust that would slow compliance if a further importation occurred.

**Assembled hazard.** Weekly probability of ≥1 newly reported confirmed case in Uganda ≈ **0.05–0.07**, below the naive Jeffreys 0.09 because of the cleared contact base and the 44 case-free days, but above zero because of the North Kivu corridor volumes, the early declaration and survivor relapse. Conditional split of such an event: ~40% establishes renewed sustained transmission in force at the horizon (`reacceleration`), ~50% is an isolated case contained on detection so incidence nets back to flat (`plateau`), ~10% a small cluster that visibly peaks and is extinguished inside the window (`peak_decline`). Because a chain seeded early persists, the **snapshot** probability of `reacceleration` accumulates across horizons while the transient-blip probability stays roughly per-week.

### 5.3 Uganda — cases (final)

Anchor: **20 cumulative confirmed cases, 2026-07-28**; 0 new cases for 37 consecutive reported days; outbreak declared over 28 Jul. **State: quiescent, formally closed, under WHO verification to 8 Sep.**

| horizon | continued_trend | plateau | peak_decline | reacceleration | any_substantial_change |
|---|---|---|---|---|---|
| +1 (2026-08-09) | 0.94 | 0.03 | 0.01 | 0.02 | **0.06** |
| +2 (2026-08-16) | 0.92 | 0.03 | 0.01 | 0.04 | **0.08** |
| +3 (2026-08-23) | 0.89 | 0.04 | 0.01 | 0.06 | **0.11** |
| +4 (2026-08-30) | 0.88 | 0.04 | 0.01 | 0.07 | **0.12** |

Marginally below the prior's 0.08/0.10/0.11/0.13 at +1 and +2 (the chain is now formally extinguished with 44 case-free days and every contact cleared) and marginally above it at +3 and +4 (the North Kivu corridors carry the largest cross-border passenger volumes and North Kivu is the province now accelerating; the declaration was early relative to WHO's own countdown).

### 5.4 Uganda — deaths (final)

Anchor: **2 cumulative confirmed deaths, 2026-07-28**; static since early June. **State: quiescent.**

| horizon | continued_trend | plateau | peak_decline | reacceleration | any_substantial_change |
|---|---|---|---|---|---|
| +1 (2026-08-09) | 0.97 | 0.01 | 0.01 | 0.01 | **0.03** |
| +2 (2026-08-16) | 0.96 | 0.01 | 0.01 | 0.02 | **0.04** |
| +3 (2026-08-23) | 0.95 | 0.02 | 0.01 | 0.02 | **0.05** |
| +4 (2026-08-30) | 0.94 | 0.02 | 0.01 | 0.03 | **0.06** |

Deaths sit below cases at every horizon: a death requires a case first, then survives the ~9.3 d onset-to-death delay, then the CFR filter — and Uganda's CFR in this chain was 2/20 = 10% (against 41.7% in Ituri and 68.8% in North Kivu) because cases were detected among followed contacts and treated early at the Mulago isolation centre.

No probability anywhere in the CSV is 0.00 or 1.00. The 0.01 floors on `peak_decline` reflect that a small cluster could genuinely peak and extinguish inside a horizon week, and that reporting revisions can produce that shape.

---

## 6. Leading indicators to watch

1. **Ituri apparent test positivity, with the sample denominator.** The cleanest discriminator. It halved from 51.3% (25 Jul) to 23–27% (30 Jul – 2 Aug) on 210–290 samples/day. A **sustained** stay below ~25% on ≥200 samples/day would confirm the plateau and start converting it into `peak_decline`; a rebound above ~35% means growth resumed regardless of what the case count does. Watch that re-samplings are stripped from the numerator (18 of the 67 Ituri positives on 1 Aug and 18 of 53 on 2 Aug were re-samplings).
2. **North Kivu's share of national new confirmations, and its case fatality.** 31.0% of new cases and 68.8% CFR on 2 Aug, with two new health zones (Lubero, Vuhovi) that day and beds at 131.9%. If North Kivu's share keeps rising while its CFR stays ~27 points above Ituri's, the national plateau is Ituri-only and will not hold.
3. **Any new INSP footnote about "integration of harmonised provincial databases"**, especially for **Tshopo** (Wanie-Rukula still excluded from cumulative counts pending harmonisation on 1 Aug) and **Haut-Uélé**. Treat any single-day jump >150 cases as artifact until INSP says otherwise; a repeat of 22 July would produce a spurious `reacceleration`.
4. **The Mongbwalu / Bunia / Rwampara pay dispute.** Responders blocked Mongbwalu general referral hospital's main entrance on 3 August with a 24-hour strike ultimatum, after the daily risk premium was halved from US$25 to US$12. A strike across the three largest Ituri foci would depress the +1 and +2 weeks and mimic a peak; its resolution would produce a catch-up.
5. **Haut-Uélé and Tshopo reporting completeness.** Haut-Uélé filed no alert-management slide on 1–2 Aug and has 1 of 13 planned labs operational (4 samples analysed on 2 Aug); Tshopo filed no deck at all on 2 Aug. Any national "plateau" computed while two of five provinces are dark is provisional.
6. **Post-mortem swab completion against death alerts.** Ituri 42/72 (30 Jul), 34/71 (1 Aug), 60/99 (2 Aug). Rising alerts with flat swabs and flat confirmed deaths = throughput ceiling, not falling mortality. Also watch the community-death share of validated suspects (44.7% nationally on 2 Aug).
7. **Contact-tracing denominator.** Africa CDC's ~10,000 identified of ~97,000 expected. Movement of *identified* contacts toward the expected figure is the precondition for holding Rt < 1; the listed-contact follow-up percentages (75–80%) are not informative on their own and have been falling (82% mid-July → 78.3% on 28 Jul).
8. **North Kivu community acceptance.** Burial-team confrontation at Butembo Kyaghala (31 Jul), ambulance stoned at Beni Cité Belge (1 Aug), Crinovic hospital and Zawadi health post burned (30 Jul – 1 Aug). Falling presentation suppresses counts now and generates late, fatal, community-detected cases later.
9. **The IHR Emergency Committee on 18 August 2026** and the updated WHO Rapid Risk Assessment prepared for it — the first authoritative verdict on whether a turn has occurred, landing between +2 and +3.
10. **Uganda:** any confirmed case before 8 September 2026 would break WHO's post-declaration verification window. Watch the Bwera (Kasese) and Arua mobile-lab positives, alert verifications, and the Kamango/Busunga and Mutwanga/Mpondwe corridors from North Kivu — the two highest-volume PoEs — plus the trucking-corridor pathway that produced the 21 June case.

## 7. Key uncertainties

- **Where the 22 July harmonisation excess belongs.** Allocations A, B and C give a one-week plateau, a two-week plateau with the peak in the week ending 19 July, or an outright 36% drop. All three agree growth has ended; they disagree on whether the peak is already behind us. This is the dominant numerical uncertainty and is carried explicitly through the simulation weights (0.45/0.40/0.15).
- **Whether the flat week survives consolidation.** INSP's own standing caveat is that recent figures are incomplete. Historically consolidation in this series has revised **upward and by a lot**. If the week ending 2 August is revised up materially, `plateau` here is over-priced and `continued_trend` under-priced.
- **The detection-ceiling counter-hypothesis.** The medRxiv preprint of 17 July found an 18-day plateau in this same series (25 Jun – 13 Jul) and read it as saturated detection, not a turning point — and it resolved upward. The two pieces of evidence that discriminate now (halved positivity on unchanged sample volume; flat-to-falling death-to-case ratio) both point the other way, but they are single-province (Ituri) indicators applied to a national curve.
- **Ituri deceleration versus North Kivu acceleration.** These net to a plateau if they stay balanced. Ituri holds 87.2% of cumulative cases but only 67.2% of the day's confirmations, and North Kivu's 69% CFR implies its true incidence substantially exceeds its reported incidence. Which side wins is the dominant structural uncertainty.
- **Zaire-derived parameters applied to Bundibugyo.** Nash et al. (2024) explicitly flag non-Zaire species as a knowledge gap. If the BDBV generation interval is shorter than 15.4 d, the Rt proxies here are over-estimates (control is easier and `peak_decline` under-priced); if longer, under-estimates. The INRB phylodynamic doubling time of 11.7 d (95% HPD 6.8–17.5), which itself noted "a possible deceleration by early June 2026" (`flexible_summary.json[1]`), and the US CDC branching-process R0 of 2.51 (IQI 2.27–2.82; MMWR 11 Jun 2026, `flexible_summary.json[4]`) bracket the range.
- **Under-ascertainment of 2–4x** means the reported curve and the true curve can diverge in *shape*. This forecast is explicitly about the **reported** curve.
- **Uganda's inclusion is a judgement call.** The country is formally closed (MoH 28 Jul; WHO DON614 accepts that date; `spread_summary.json` status `ended`), so a strict reading of the inclusion criterion would drop it. It is retained because WHO's own 42-day verification runs past +4, because the declaration was early relative to a countdown from the 16 July discharge, and because the parent request covers cross-border Uganda. If Uganda is treated as out of scope, only the 40 DRC rows apply.
- **Uganda's zero-case run** could reflect genuine interruption plus effective border control, or undetected informal-crossing importation. The former justifies the 0.88–0.94 `continued_trend`; if the latter, `reacceleration` is under-priced.
