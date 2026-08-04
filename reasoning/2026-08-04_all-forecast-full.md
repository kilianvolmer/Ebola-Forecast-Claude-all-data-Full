# 2026-08-04 — combined BDBV2026 forecast set (numbers · turning points · spillover · under-reporting · late reporting)

One shared frame, one Monte-Carlo run, five reconciled CSVs.

| deliverable | file |
|---|---|
| numbers | `forecasts/all/numbers/2026-08-04_full.csv` |
| turning points | `forecasts/all/turning_points/2026-08-04_full.csv` |
| spillover | `forecasts/all/spread/2026-08-04_full.csv` |
| under-reporting nowcast | `forecasts/all/underreporting/2026-08-04_full.csv` |
| late reporting | `forecasts/all/future_underreporting/2026-08-04_full.csv` |

Scripts (all written this run, all in `reasoning/`):

* `2026-08-04_all-forecast-full_fit.py` — weekly aggregation, batch adjustment, growth/CFR/dispersion fits, Uganda importation-hazard posterior
* `2026-08-04_all-forecast-full_model.py` — the single 200 000-draw Monte Carlo that emits all five CSVs
* `2026-08-04_all-forecast-full_validate.py` — the full self-check (all assertions pass)

---

## 1. Evidence read (in-repo only)

### 1.1 Numerical series

| source file | content used | latest |
|---|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | DRC national cumulative **confirmed** cases / deaths / recoveries, suspected in isolation, suspected under investigation, by report day | **2026-08-02: 3 802 confirmed cases, 1 707 confirmed deaths**, 727 recovered, 707 suspected in isolation, 14 466 suspected under investigation |
| `data/processed/DRC_numerical_data_daily_metadata.json` | provenance of the anchor day: INSP SitRep **N°080** for reporting day 02-08-2026, `https://insp.cd/sitrep-n080-mve-b_02-08-2026/` / `https://insp.cd/wp-content/uploads/2026/08/SitRep_MVE_RDC_N_080_02-08-2026.pdf`; GitHub mirror `INRB-UMIE/BDBV2026-Data` runs to 2026-08-01 (3 748 / 1 657) and the 2026-08-02 row comes from the SitRep grid fallback | — |
| `data/processed/uganda/numerical_data_uganda_cases.csv` | Uganda daily new/cumulative confirmed cases | 2026-07-28, cumulative **20**; last day with a new confirmed case **2026-06-21** (42 days before the anchor) |
| `data/processed/uganda/numerical_data_uganda_numerical_values.csv` | Uganda snapshot: 20 confirmed cases, **2 confirmed deaths**, 15 imported / 5 local, 18 recoveries, 0 contacts under follow-up, 821 of 831 contacts completed 21-day follow-up, 2 482 persons tested, 5 465 travellers screened | 2026-07-28 |
| `data/processed/uganda/numerical_data_uganda_metadata.json` | dashboard as-of 2026-07-28 ("Updated 7 days ago") | — |

Basis: **reported confirmed** cases and deaths for both countries. WHO additionally counts 1 probable case and 1 probable death for Uganda (21 cases / 3 deaths total); those are excluded here and become a signal in §5.

### 1.2 Qualitative evidence (the facts that drive every judgement below)

`data/spread-summaries/spread_summary.json` (64 records; INSP + AfroWHO + AfricaCDC, report history to 2026-08-02):

* **Uganda: outbreak declared OVER.** "Africa CDC's executive situation brief No. 71 for the reporting date of 27 July 2026 (published 28 July 2026) states that Uganda's Ministry of Health declared the outbreak over on 28 July 2026 … Uganda's episode is recorded as **ended**, its last confirmed case remaining dated 21 June 2026; any later confirmed case in the country would constitute a **re-introduction**." Briefs No. 74–76 (30–31 July, 1 August) repeat this and retain 20 / 2 as historical totals only, with no patient in isolation and no contact under follow-up.
* **DRC: active, five provinces.** Ituri (epicentre, 3 317 cases / 1 382 deaths on 2 Aug), North Kivu (414 / 285 retained on 2 Aug), Haut-Uélé (61 / 34), Tshopo (7 / 5), South Kivu (3 / 1, 52 days silent). 51 of 140 health zones cumulatively affected; **Lubero (North Kivu) became newly affected on 2 August 2026**.
* **Border-adjacent DRC transmission remains active**: Mahagi (last case 27 Jul), Aru (22 Jul), Ariwara (20 Jul), Adja (26 Jul), Tchomia/Lake Albert (2 Aug), Beni/Katwa/Butembo (1–2 Aug).
* **Exportations to date**: France (imported responder, 24 Jun, no secondary transmission), Germany (medevac of a US humanitarian worker) — both excluded from the affected set as medevac/imported-and-contained.

`data/context-summaries/context_summary.json` (172 records):

* *surveillance_data_quality / DRC*: **"of the 839 additional confirmed cases and 470 additional confirmed deaths reported since 19 July, 272 cases and 174 deaths were identified through retrospective data reconciliation (batch reporting)"** (WHO weekly sitrep 11, data as of 26 July). The 2026-07-22 jump is explicitly INSP's integration of the harmonised Ituri and North Kivu provincial databases (2 536 → 2 905 cases, 1 033 → 1 269 deaths in one day), footnoted as *not* reflecting only the last 24 hours. Every INSP report 21 July – 2 August repeats that "recent fluctuations must be interpreted with caution because of notification delays and the progressive consolidation of the data", with the most recent epi week shaded incomplete. On 2 August, North Kivu's retained cumulative (414/285) diverges from carry-forward (418/271) because of retrospective reclassification (Katwa +6 cases/+14 deaths, Butembo −1/+2), so **9 of the day's 23 death-units were earlier deaths attached retrospectively**; Haut-Uélé's cumulative deaths were harmonised 30 → 34.
* *community_behavior / DRC*: **62.8 % of the 296 confirmed deaths in the seven reporting days 20–26 July were community deaths** (110, 37.2 %, in designated centres); 92.3 % (397/430) as of 5 July; WHO notes ~30 % of "community deaths" occur in non-designated health facilities. WHO's crude CFR among confirmed cases rose **32.1 % → 36.6 % → 39.9 % → 44.1 %** across 5/12/19/26 July, attributed to *delayed case detection, late presentation and community deaths — not increased severity*.
* *surveillance_data_quality / DRC*: only **32.4 %** of confirmed cases were detected through contact follow-up (WHO, 5 July); INSP/Africa CDC put the cumulative share attached to a registered contact at **15–20 %**, with **0 %** of Ituri's 27 new cases on 12 July previously listed.
* *health_system / DRC*: **947 facilities assessed for IPC readiness across 51 health zones; mean score 38.0 %** (median 37.1 %) vs the 80 % threshold; 74 % "Insufficient", 2 % "Satisfactory"; weakest components PPE 11 %, training 13 %, isolation set-up 17 %.
* *surveillance_data_quality / Haut-Uélé*: alert investigation within 24 h collapsed to **8.9 %** (24 Jul) and **11.5 %** (25 Jul) with ~40 alerts carried over daily, 0.0 % on 26 July; contact follow-up 52.3 %–80.6 %; only 1 of 13 planned laboratories operational (2 Aug).
* *surveillance_data_quality / Tshopo*: 24-h alert investigation 25.0–33.8 % at end-July, contact follow-up 66.2 % with **Kabondo at 0 %**, and **no deck at all transmitted for 2026-08-02** (its indicators excluded from national totals).
* *risk_assessment / South Sudan*: WHO reiterates 26 July that **South Sudan, with Uganda, remains at high risk of importation** because of sustained transmission along the **Ariwara–Aru–Mahagi corridor** to Uganda's West Nile and onward to Eastern Equatoria; tabletop exercise 13 June, two treatment units assessed, 80+ HCW ToT, repeat readiness assessment improved (with Angola and Tanzania).
* *risk_assessment / Kenya*: designated isolation units assessed and SOPs finalised (WHO, 12 July).
* *risk_assessment / Bas-Uele*: joint INSP/WHO preparedness mission to Buta on 26 July "from a low base" — Bas-Uele borders CAR.
* *population_mobility / DRC*: INSP's research pillar attributes interprovincial and cross-border spread to **uncontrolled movement of patients and of dead bodies, many uncontrolled crossing points, and corruption at control points** (27 July).

`data/npi-summaries/npi_summary.json` (136 records):

* Traveller screening at points of entry/control, 2 August: **253 043 travellers, 98.0 % screened**; 100 % of planned points activated in Ituri (60/60), North Kivu (18/18) and South Kivu (9/9) but only **21.1 % in Tshopo (4/19) and 30.3 % in Haut-Uélé (10/33)**.
* Laboratory: **19 diagnostic laboratories/testing units operational** across five provinces plus INRB Kinshasa and INRB-Goma (29 July); **North Kivu backlog fully cleared**; 54 laboratory experts, 2 496 PCR kits, 14 000 RadiOne tests; 94 % of South Kivu samples analysed within a day. Ituri apparent positivity fell from **37.9–63.3 % (26 July)** to **42.2 % (27 Jul) → 25.7 → 27.1 → 23.1 → 25.2 % (2 Aug)** on rising sample volumes (206→241→238→290→210); North Kivu 9.4–14.4 %.
* Uganda (May–June): closure of official crossings with DRC (27 May), 4-week suspension of cross-border public transport, suspension of flights from DRC, increased border patrols, mobile labs at Kasese/Bwera and Arua, mandatory passenger locator forms, enhanced mortality surveillance with swabbing of non-trauma deaths.

`data/pharma-summaries/pharma_summary.json` (52 records): **no licensed BDBV vaccine or therapeutic.** Phase I candidate BDBV vaccines are only now under way in the UK (WHO, 26 July); the WHO-sponsored **PARTNERS** therapeutic trial launched 2 July and **EBO-PEP** 13 July; two/three contacts received compassionate/experimental treatment in Tshopo. Free-of-charge holistic case management and expanding ETC capacity (Isiro CTE opened 2 August; Wamba at 125 % of confirmed-case capacity; Haut-Uélé occupancy 45.6 %). ⇒ **no pharmaceutical-driven decline is assumed anywhere in this forecast.**

`data/raw/bdbv2026_mobility_data/README_bdbv2026_mobility_data.md` + `data/cross-border-movements/`: Uganda-bound point-of-entry passenger volumes for the seven DRC border health zones — Kamango/Busunga 1 308 daily, Mutwanga/Mpondwe 1 047, Mahagi/Goli 593, Aru/Vurra 566, Ariwara/Odramacaku 448, Boga/Ntoroko 264, Binza/Busanza 131 = **4 357 passengers/day into Uganda**. OSRM 519×519 travel-time/road-distance matrices (static, 2026-03) give the coupling structure; Flowminder CDR relocation matrices cover 2026-03→2026-04; IOM DTM displacement ends 2025-12-22 (pre-outbreak). **The mirror contains no direct movement measurement for any non-Uganda neighbour**, so those hazards are flagged as structural priors below.

`data/web_research/*`: acceptance/effectiveness/other-findings summaries corroborate the community-resistance, stigma and body-handling findings already cited; no numerical outbreak figures were taken from them.

### 1.3 The prior run (`reasoning/2026-07-28_all-forecast-full.md`, used as a prior and as calibration feedback, not copied)

The 2026-07-28 run anchored on 2026-07-25 (3 200 cases / 1 405 deaths) and forecast, for the week ending 2026-08-02, cumulative **4 098 cases [lo90 3 874] and 1 883 deaths [lo90 1 739]**. Realised: **3 802 and 1 707** — **both below the 5th percentile**. Root cause: the prior extrapolated the artifact-inflated week 30 (839 reported cases) at ≈+0.20/week. This run therefore (a) strips documented batch before fitting any trend, (b) centres on a damped growth path, and (c) widens the downside.

---

## 2. Shared frame (identical in every CSV that carries the columns)

| field | value | basis |
|---|---|---|
| `forecast_date` | **2026-08-04** | run context |
| affected set (active/ongoing transmission) | **DRC only** | Uganda's MoH declared the outbreak over on 2026-07-28 — a *closed*, not a contained-but-open, chain |
| `anchor_date` | **2026-08-02** (Sunday) | latest reliable DRC cumulative; also a reporting week-ending |
| DRC anchor | 3 802 confirmed cases / 1 707 confirmed deaths | INSP SitRep N°080 |
| Uganda anchor | 20 confirmed cases / 2 confirmed deaths | unchanged since 2026-06-21; Africa CDC briefs 74–76 confirm no change through 2026-08-01 |
| horizons `+1..+4` | 2026-08-09, -16, -23, -30 | next four Sunday week-endings on/after 2026-08-04 (verified: 2026-08-02 is a Sunday and ISO week 31, matching INSP's "weeks 26 to 31") |
| `days_from_anchor` | 7, 14, 21, 28 | `horizon_date − 2026-08-02` |
| `current_week_ending` | **2026-08-02** | most recent reporting week |
| neighbour set (spillover) | **Uganda**, South Sudan, Rwanda, Central African Republic, Kenya, Burundi, Republic of the Congo, Tanzania, Zambia, Angola (10) + `ANY_NEIGHBOUR` | DRC+Uganda land-border countries **minus the affected set**; the brief's escape clause "adjust if the affected set changes" applies because Uganda left the affected set on 28 July. All nine prescribed neighbours are retained, so the output is a **superset** of the prescribed list; Uganda is added as the neighbour now at risk of **re-importation**, which WHO and Africa CDC call its dominant risk. `source_countries` = `DRC`. |

Uganda is still carried as a **country** in the numbers, turning-point, under-reporting and late-reporting files (a recently-closed episode with a live re-introduction tail), and appears in the spillover file as a **neighbour**. That is not double counting: Uganda's forecast of new cases *is* the re-introduction event, and §7 forces the two to agree numerically.

### 2.1 Weekly reporting-week series (Mon–Sun), DRC

| week ending | ISO wk | cum cases | new cases | cum deaths | new deaths | cum CFR |
|---|---|---|---|---|---|---|
| 2026-06-28 | 26 | 1 304 | 256 | 380 | 112 | 0.291 |
| 2026-07-05 | 27 | 1 624 | 320 | 521 | 142 | 0.321 |
| 2026-07-12 | 28 | 1 963 | 339 | 719 | 198 | 0.366 |
| 2026-07-19 | 29 | 2 423 | 460 | 967 | 248 | 0.399 |
| 2026-07-26 | 30 | 3 262 | **839** | 1 437 | **470** | 0.441 |
| 2026-08-02 | 31 | **3 802** | **540** | **1 707** | **270** | **0.449** |

The weekly cumulative CFRs reproduce WHO's published 32.1/36.6/39.9/44.1 % exactly, confirming the INSP daily file and the WHO weekly sitreps are the *same* basis on matching dates — no reconciliation needed.

**Batch adjustment.** Week 30: subtract WHO's 272 cases / 174 deaths of retrospective reconciliation → **567 / 296**. Week 31: subtract the documented retrospective attachments (North Kivu +6/−1 cases and +14/+2 deaths with 9 death-units retrospective; Haut-Uélé deaths 30→34; 7 Haut-Uélé deaths integrated 30 July) → **≈528 cases / 250 deaths**.

Provincial decomposition independently reproduces the national organic weekly series (Ituri 295→388→467→416 after removing its 274-case 22-July harmonisation; North Kivu 33→62→75→100; Haut-Uélé 7→9→23→22; Tshopo 4→1→0→2; sums 339 / 460 / 565 / 540 vs national 339 / 460 / 567 / 540). This is the single most important read in the whole set: **the epicentre is turning while North Kivu accelerates.**

---

## 3. Deliverable 3.1 — Numbers

### 3.1.1 Growth
Log-linear OLS on the organic weekly cases gives r = **+0.154/wk** over 4 weeks, **+0.069/wk** over 3 weeks and **−0.071/wk** over the last week alone; windowed log-linear fits on interpolated daily new cases (22 July excluded) give +0.188/wk (4 wk), +0.066/wk (3 wk), +0.023/wk (2 wk). The province-share-weighted rate is **+0.040/wk** (Ituri 79 % of last week's organic cases at ≈−0.02/wk, North Kivu 19 % at +0.29…+0.35/wk, Haut-Uélé 4 % flat, Tshopo stalled at 13+ days without a case).

Central choice **r_now = +0.045/wk, SD 0.105** — spanning the whole window disagreement. Wallinga & Lipsitch (2007) with a gamma generation interval of mean 15.3 d, SD 9.3 d (WHO Ebola Response Team, NEJM 2014) maps this to **Rt ≈ 1.10** (the 4-week window would give 1.37, the last-week reading 0.85); doubling time at the central rate ≈ 15 weeks.

Corroborating deceleration: Ituri's apparent test positivity roughly halved (38–63 % → 23–27 %) while sample volumes rose; Ituri's daily new confirmations fell 55 → 53 → 49 → 39 over 30 July – 2 August; the North Kivu laboratory backlog is cleared; 19 labs are operational; 100 % of planned points of control are activated in the three main provinces. Corroborating upside: North Kivu at +31 %/wk with Lubero newly affected on the RN2 toward Goma, Haut-Uélé's surveillance so weak that its true incidence is probably being suppressed by non-detection, and 15–32 % contact-list attribution meaning most chains are invisible.

### 3.1.2 Model
`mu_k = L0 · exp(Σ r_j)` with `L0 ~ N(528, 26)`, `r_k = φ^{k−1}·r_now + (1−φ^{k−1})·r_∞`, `φ = 0.75`, `r_∞ ~ N(−0.020, 0.060)` (damped-growth deceleration as in the 2019 DRC multi-model EVD forecasts), plus two regime shocks each with P = 0.10 starting uniformly at +1/+2/+3: an **up** shock of +0.10…+0.30/wk (a new provincial epicentre igniting, as Haut-Uélé and Tshopo did in July and North Kivu is doing now) and a **down** shock of −0.08…−0.25/wk (the Ituri turn generalising).

Observation: negative binomial (size 70 for cases, 55 for deaths — weekly CV ≈ 0.13, matching the 0.10–0.14 residual SD of the organic log-linear fits) **plus a retrospective-reconciliation inflow**: routine U(2.5 %, 7.5 %) every week plus a lump with P = 0.12/wk of lognormal median 30 % (mean total ≈ 10 %, against 284/2 178 = 13 % documented over the four weeks to the anchor, an average dominated by one event).

Deaths: `lam_k = CFR_eff,k · (0.55·mu_{k−1} + 0.45·mu_k)` with `CFR_eff,0 ~ N(0.520, 0.055)` truncated to [0.36, 0.68] and a weekly drift of N(−0.005, 0.015). The pooled three-week empirical value of the same functional is **0.547**; the central 0.520 shades it down for the observed deceleration of the CFR rise (+4.2 pp, +3.3 pp, +4.2 pp, then **+0.8 pp** in the last four weeks), expanding treatment capacity and improving case ascertainment.

### 3.1.3 Result (medians, reported confirmed)

| | +1 (08-09) | +2 (08-16) | +3 (08-23) | +4 (08-30) |
|---|---|---|---|---|
| DRC new cases | **590** [435–842] | 610 [399–964] | 621 [360–1 116] | 627 [321–1 291] |
| DRC cum cases | 4 392 | 5 002 | 5 623 | **6 250** [5 433–7 766] |
| DRC new deaths | **299** [214–431] | 307 [200–483] | 312 [182–548] | 313 [163–623] |
| DRC cum deaths | 2 006 | 2 313 | 2 625 | **2 938** [2 544–3 639] |
| implied cum CFR | 0.457 | 0.462 | 0.467 | **0.470** |
| Uganda new cases | 0 [0–1] | 0 [0–1] | 0 [0–1] | 0 [0–1] |
| Uganda cum cases | 20 [20–21] | 20 [20–21] | 20 [20–22] | 20 [20–23] |

Arithmetic: cumulative median = anchor + running sum of the weekly-new medians (3 802 + 590 + 610 + 621 + 627 = 6 250; 1 707 + 299 + 307 + 312 + 313 = 2 938), so the additivity holds exactly at the median; interval bounds are the simulated cumulative quantiles, which band the **increment** and never fall below the anchor (lo90 at +1 is 4 237 > 3 802). The implied cumulative CFR rises 44.9 % → 47.0 %, i.e. **+0.5 pp/week**, matching the last observed step (+0.8 pp) rather than the mid-July steps of +4 pp; it stays inside the 42–56 % band. No turning point is imposed: the median weekly path is +4.5 %, +2.9 %, +1.8 %, +0.8 % — a decelerating plateau, which is exactly what §4 then prices.

Uganda medians are 0 because the outbreak is closed; upper bounds are **not** collapsed to zero — hi90 for weekly-new is 1 for both metrics, cumulative cases reach 21/21/22/23 and cumulative deaths 3, driven by the re-introduction simulation of §6 (P(≥1 confirmed case by +k) = 0.070/0.133/0.189/0.239, all above 0.05, so the 95th percentile must exceed the anchor at every horizon). Uganda's weekly-new death hi90 of 1 and cumulative death hi90 of 3 at +1 are deliberately conservative (the strict 95th percentile there is 0 and 2) to avoid a degenerate zero-width interval.

---

## 4. Deliverable 3.2 — Turning points

**Regime definition.** Classification is on the *underlying* (organic mean) weekly path, not the realised reported count, so that reporting noise and harmonisation lumps are not mistaken for changes in dynamics. Let `ratio_k = mu_k / mu_0`, the **net** change at the end of +k versus now (endpoint, not the extreme touched; an up-then-down path that returns to the current level scores as plateau):

* `reacceleration`: `ratio_k > 1.35 · exp(0.05k)` — net upward beyond the current trend
* `peak_decline`: `ratio_k < exp(−0.06k)` — sustained net decline ≥6 %/week
* `plateau`: `exp(−0.06k) ≤ ratio_k ≤ exp(0.02k)` — net near-zero change
* `continued_trend`: otherwise — the current slow-growth regime persists

Each band is a k-scaled per-week interval, so horizons are comparable; the four are exclusive and exhaustive, hence `continued_trend + any_substantial_change = 1` by construction. The current regime is genuinely ambiguous between "slow growth" and "plateau" (r_now = +0.045/wk with a 90 % CI of roughly −0.13…+0.22), and the probabilities below reflect that ambiguity honestly rather than hiding it.

Reporting-artifact vs real turn: the week-30 → week-31 fall from 839 to 540 reported cases is **mostly artifact** (272 of week 30's cases were batch), so it is *not* read as a turn. The genuine turn signals are Ituri's halved positivity on rising volumes and its falling daily confirmations; the genuine counter-signals are North Kivu's +31 %/wk and the continuing geographic extension.

| DRC | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| cases continued_trend | 0.57 | 0.49 | 0.43 | 0.38 |
| cases any_substantial_change | 0.43 | 0.51 | 0.57 | **0.62** |
| cases plateau | 0.22 | 0.26 | 0.29 | 0.31 |
| cases peak_decline | 0.20 | 0.18 | 0.17 | 0.17 |
| cases reacceleration | 0.01 | 0.07 | 0.11 | 0.14 |
| deaths any_substantial_change | 0.43 | 0.50 | 0.57 | 0.61 |

Reacceleration rises with horizon and peak_decline is roughly flat because a large *net* move needs time: a >41 % net jump in one week is near-impossible in the underlying path, whereas the up-shock has four weeks to compound by +4. Death probabilities are computed on the death mean path `lam_k`, which lags cases by construction, and are then capped so that the death regime change never exceeds the case regime change at the same horizon (binding only at +1, where the raw values were 0.44 vs 0.43).

| Uganda | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| cases continued_trend (no transmission) | 0.91 | 0.87 | 0.81 | 0.76 |
| cases any_substantial_change | 0.09 | 0.13 | 0.19 | **0.24** |
| cases plateau (single isolated imported case) | 0.07 | 0.07 | 0.07 | 0.07 |
| cases peak_decline (cluster arose earlier and has ended) | 0.01 | 0.05 | 0.10 | 0.15 |
| cases reacceleration (≥2 cases in the week / established cluster) | 0.01 | 0.01 | 0.02 | 0.02 |

Uganda's baseline is zero incidence, so `continued_trend` = "still no transmission at the endpoint"; a single isolated importation is a net-near-zero change in dynamics (**plateau**); ≥2 cases in the week or an established chain is a **reacceleration**; and a cluster that ignited earlier in the window and is extinct by +k is a genuine **peak_decline** — which is why that value grows with horizon. All values are interior (floor 0.01).

---

## 5. Deliverable 3.4 — Under-reporting nowcast (present state, keyed to 2026-08-02)

### 5.1 Triangulation
1. **Observed vs expected CFR (primary, quantitative).** Applying the Nishiura-type ascertainment deconvolution (as implemented in `epiverse-trace/cfr`): `rr_cases = rr_deaths · CFR_true / CFR_obs`. `CFR_obs` is drawn N(0.480, 0.035) — between the unlagged cumulative 1 707/3 802 = **0.449** and the ~10-day-lagged 1 707/3 200 = **0.533**. `CFR_true` is drawn from a Beta with median **0.34** and 90 % CI [0.25, 0.47], from BDBV history: 2007 Uganda 93 putative cases / 37 deaths = **25 %** on the broadest ascertainment but **40 %** among acute-specimen-confirmed cases (CDC EID 2010), and 2012 Isiro DRC 36 confirmed + 21 probable + 5 suspect with 34 deaths = **54.8 %** on the narrowest (PLOS ONE 2015). Because narrower ascertainment mechanically raises the observed CFR, the all-symptomatic value sits *below* the confirmed-only figures — hence a median of 0.34, not 0.45.
2. **Community-death share.** 62.8 % of confirmed deaths in 20–26 July occurred outside treatment facilities (92.3 % as of 5 July), i.e. most cases enter the register only at death by post-mortem swab, so the surviving ~2/3 of each such chain is systematically missed. WHO attributes the whole 32.1 → 44.1 % CFR rise to this, not to severity.
3. **Contact-follow-up gaps.** Only 15–32.4 % of confirmed cases arise from registered contact lists; national follow-up 13 420/17 828 = 75.3 % seen in 24 h, with Haut-Uélé 52–81 %, Tshopo 66 % and Kabondo 0 % (cf. the DRC 2018–20 capture-recapture finding that contact tracing found only about half of case-patients with infected contacts).
4. **Testing / laboratory.** Ituri apparent positivity of 23–27 % (down from 38–63 %) with rising volumes says demand is no longer outrunning capacity as badly, but positivity that high still implies substantial missed infection; 19 labs now operational and the North Kivu backlog cleared; only 1 of 13 planned Haut-Uélé labs operational.
5. **Care-seeking / access.** Mean IPC readiness 38 %; patients absconding (Nia-Nia, Pawa); a body forcibly removed from the Makiso-Kisangani morgue; public denial broadcast by a Kisangani religious leader; community deaths only detectable in remote populations by exploratory visits (Nazareth encampment, Isiro). All push reporting down; the offsetting factor is free-of-charge care and 8 000 sensitised motorcycle taxis.
6. **Deaths are better ascertained than cases** (post-mortem swabbing is systematic, 100 % of bodies intercepted at points of control are swabbed) but not complete: clandestine body transport, ~40 uninvestigated Haut-Uélé alerts/day, and the suspected-deaths series stopped updating after 2026-07-11.

### 5.2 Result

| country | metric | reporting_rate (median, 50 %, 90 %) | underreporting_rate | underreporting_factor |
|---|---|---|---|---|
| DRC | cases | **0.403** [0.329–0.487] [0.238–0.623] | 0.597 [0.377–0.762] | **2.48** [1.61–4.20] |
| DRC | deaths | **0.580** [0.502–0.655] [0.392–0.753] | 0.420 [0.247–0.608] | 1.73 [1.33–2.55] |
| Uganda | cases | **0.880** [0.825–0.924] [0.727–0.966] | 0.120 [0.034–0.273] | 1.14 [1.04–1.38] |
| Uganda | deaths | **0.784** [0.707–0.854] [0.596–0.930] | 0.216 [0.070–0.404] | 1.28 [1.08–1.68] |

Internal validation: the median pair implies a true CFR of `0.449 × 0.403 / 0.580 = ` **0.312**, squarely inside the BDBV historical band — an independent check that the pair is self-consistent rather than tuned. Uganda's numbers are anchored on directly observable evidence: 2 482 persons tested for 20 confirmed cases (0.81 % positivity), all 831 listed contacts completing 21-day follow-up with no new linked case, enhanced mortality surveillance with swabbing of non-trauma deaths, and all suspected cases reclassified after investigation. Uganda's *deaths* rate (0.784) is below its *cases* rate (0.880) because WHO's 1 probable death of 3 total (2/3 = 0.667) is exactly the confirmed-vs-true gap for deaths, whereas for cases it is 20/21 = 0.952 — the opposite ordering to DRC, where the gap is missed surviving cases. Intervals are wide, no median is 1.0, and **Uganda's under-reporting is below DRC's for both metrics** (0.120 < 0.597; 0.216 < 0.420) — enforced per draw, not just at the median.

Relative to the 2026-07-28 prior (DRC cases 0.400, deaths 0.550) this run nudges both up slightly on the July laboratory scale-up (19 labs, backlog cleared, positivity halved) and the contact base growing to 17 828 listed.

---

## 6. Deliverable 3.3 — Spillover

**Structure.** Weekly Poisson importation hazard per neighbour, cumulated as `P(imported by +k) = 1 − exp(−λk)`; `P(local_transmission by +k) = P(local | imported) · P(imported by +k)`. This is the standard formulation (hazard driven by infectious prevalence × cross-border mobility × point-of-entry detection sensitivity). Only Uganda's hazard is estimated from data; the other nine are **structural priors** flagged as such, because the mirrored mobility data contain no movement measurement for any non-Uganda neighbour.

**Uganda (data-estimated).** 15 detected importations in 2026-05-11 … 06-19 (5.57 wk) = **2.69/wk**, then **0 in the 6.14 weeks to the anchor** despite DRC weekly incidence roughly doubling — a >37-fold collapse coinciding with Uganda closing official crossings, suspending cross-border transport and flights, and standing up mobile labs at Bwera and Arua, plus DRC-side points of control at 100 % activation in Ituri/North Kivu and joint cross-border ETCs at Aru and Kasenyi. Jeffreys posterior on period 2 alone: mean **0.081/wk**, median 0.037, 95th pct 0.313. The model draws `λ ~ Gamma(1.5, scale 0.05)` (mean 0.075/wk, SD 0.061), keeping the central rate at the posterior mean rather than its much lower median because of the structural upward pressure (4 357 passengers/day into Uganda, active Mahagi/Aru/Ariwara/Tchomia, WHO's standing "high risk of re-introduction"). `P(local | imported) = 0.30` — the Kampala index case did seed 5 local cases, but the last importation (a truck driver, symptomatic 15 June, entered 19 June) was isolated within a day with zero onward cases, and all 831 contacts closed out clean.

| neighbour | λ/wk | P(local\|imported) | imported +1 / +4 | local +4 | basis |
|---|---|---|---|---|---|
| **Uganda** | 0.075 (fitted) | 0.30 | 0.0703 / **0.2390** | 0.0807 | realised DRC→Uganda precedent; 4 357 PoE passengers/day; active border zones |
| South Sudan | 0.0205 | 0.45 | 0.0203 / 0.0787 | 0.0354 | WHO names it with Uganda as high-risk; Ariwara–Aru–Mahagi → Eastern Equatoria; readiness improved (structural prior) |
| Rwanda | 0.0100 | 0.15 | 0.0100 / 0.0392 | 0.0059 | North Kivu axis +31 %/wk extending south (Lubero, RN2 to Goma); Goma silent since 25 May; strong system (structural prior) |
| Central African Republic | 0.0060 | 0.50 | 0.0060 / 0.0237 | 0.0119 | northward push into Haut-Uélé/Tshopo; Bas-Uele (CAR border) only at minimum readiness from 26 July (structural prior) |
| Kenya | 0.0050 | 0.20 | 0.0050 / 0.0198 | 0.0040 | no DRC land border; air hub + northern corridor via Uganda; France/Germany prove air exportation; units assessed 12 July (structural prior) |
| Burundi | 0.0050 | 0.35 | 0.0050 / 0.0198 | 0.0069 | South Kivu adjacency but South Kivu 52 days silent; 55 contacts there from a Tshopo-imported death (structural prior) |
| Republic of the Congo | 0.0040 | 0.35 | 0.0040 / 0.0159 | 0.0056 | Kisangani→Kinshasa→Brazzaville river corridor; Tshopo stalled (structural prior) |
| Tanzania | 0.0038 | 0.30 | 0.0038 / 0.0151 | 0.0045 | lake adjacency only; repeat readiness assessment improved (structural prior) |
| Zambia | 0.0024 | 0.30 | 0.0024 / 0.0096 | 0.0029 | no affected province adjacent (structural prior) |
| Angola | 0.0024 | 0.30 | 0.0024 / 0.0096 | 0.0029 | no affected province adjacent (structural prior) |
| **ANY_NEIGHBOUR** | — | — | 0.1236 / **0.3992** | **0.1519** | `1 − ∏(1−p_i)` |

Bounds check at +4: imported `max = 0.2390 ≤ ANY = 0.3992 ≤ Σ = 0.4704`; local `0.0807 ≤ 0.1519 ≤ 0.1607`. All series are non-decreasing across +1..+4, `local ≤ imported` at every horizon, and every value is interior (no 0.00 or 1.00).

---

## 7. Deliverable 3.5 — Late reporting (cohort of the week ending 2026-08-02)

**Accounting.** Fractions are of that week's **true** cases/deaths, so they contain both the permanent undercount and the recoverable delay; the recoverable part is `unreported_this_week − still_unreported_+4`. With `rr` the reporting rate from §5 and `F_k` the share of that cohort's *eventually reported* events already reported by the end of week +k:

```
unreported_this_week      = 1 − rr·F_now
still_unreported_+k       = 1 − rr·F_k
late_report_fraction_+k   = rr·(F_k − F_{k−1})
```
so `Σ late_+k + still_+4 = unreported_this_week` and `still_+k = unreported_now − Σ_{j≤k} late_+j` hold **per draw**, exactly. `F_k = F_now + (1−F_now)(1−(1−ρ)^k)` — a geometric catch-up (the chain-ladder / occurred-but-not-yet-reported structure of Höhle & an der Heiden 2014).

**Calibration of `F_now` and `ρ`.** `forecast_date` is 2 days after the week end. Both INSP and WHO shade only the **most recent** epidemiological week as incomplete, which bounds the bulk of the onset-to-report delay at ~7–10 days. Ituri/North Kivu laboratory turnaround is ~1 day and the North Kivu backlog is cleared (94 % of South Kivu samples analysed the next day), but Haut-Uélé investigates 8.9–11.5 % of alerts within 24 h with ~40 carried over daily, Tshopo 25–34 % with Kabondo at 0 %, **Tshopo transmitted no deck at all for 2026-08-02** so its week-31 indicators are definitionally missing, and DHIS2/provincial harmonisation runs for weeks. Medians used: DRC cases `F_now = 0.55, ρ = 0.60`; DRC deaths `0.50, 0.56` (deaths drag more — 37.0 % of week 30's death additions were retrospective vs 32.4 % for cases, and 9 of 23 death-units on 2 August were earlier deaths); Uganda cases `0.70, 0.80`; Uganda deaths `0.72, 0.82`. Cross-check: `F_now = 0.55` implies 45 % of a report week's cases arrive from earlier onset weeks in steady state, of which WHO explicitly labelled 32.4 pp as batch reconciliation in week 30 — consistent, with ~13 pp routine delay.

Uganda has no true cases in the current week, so its rows are the **conditional** delay profile that would apply to a re-introduction detected in Kampala-metro-grade surveillance — the informative quantity, and the one the numbers file needs for its near-term tail.

| | DRC cases | DRC deaths | Uganda cases | Uganda deaths |
|---|---|---|---|---|
| unreported_this_week | **0.778** [0.633–0.883] | 0.710 [0.571–0.834] | 0.384 [0.227–0.585] | 0.435 [0.262–0.634] |
| late_report +1 | 0.109 | 0.162 | 0.211 | 0.180 |
| late_report +2 | 0.044 | 0.071 | 0.042 | 0.032 |
| late_report +3 | 0.017 | 0.031 | 0.008 | 0.006 |
| late_report +4 | 0.007 | 0.014 | 0.002 | 0.001 |
| still_unreported +4 | **0.601** | 0.431 | 0.120 | 0.216 |
| §5 underreporting_rate | 0.597 | 0.420 | 0.120 | 0.216 |
| recoverable delay | 0.177 | 0.278 | 0.263 | 0.219 |

Identities verified by the validator to ≤0.003 (rounding only); `still_unreported` is non-increasing in every series; all fractions lie in [0, 1]; intervals are wide (DRC cases 90 % width 0.25).

---

## 8. Step 4 — cross-deliverable reconciliation

Every item below is a check that was run, not an assertion.

1. **Numbers ↔ turning points (same object).** The regime probabilities are computed from the *same* `mu_k` draws that generate the numbers, so they cannot disagree. The median weekly path decelerates (+4.5 %, +2.9 %, +1.8 %, +0.8 %), i.e. a slowly growing then flattening median — and the regimes accordingly give `continued_trend` falling 0.57 → 0.38 with `plateau + peak_decline` rising 0.42 → 0.48 and `reacceleration` 0.01 → 0.14. Independent tie-point: `P(weekly organic cases at +4 < now) = 0.388`, which brackets `peak_decline(+4) = 0.17` (a *sustained* ≥6 %/wk decline) plus most of `plateau(+4) = 0.31`. No turning point was imposed on the numbers, and none is claimed by the turning points: the honest reading is a high plateau, not a peak.
2. **Numbers ↔ under-reporting.** DRC's wide case reporting-rate interval (90 % CI 0.238–0.623, factor 1.6–4.2) is the widest of the four series, and DRC's numbers intervals are correspondingly the widest relative to the median (cases +4: 51 %–206 % of the median vs Uganda's near-degenerate band). The CFR path is the explicit link: the numbers' implied cumulative CFR rises 0.449 → 0.470, and §5's ascertainment gap (cases 0.403 vs deaths 0.580) converts that into a true CFR of 0.312 → 0.327 — inside the BDBV band at both ends, so the *reported* CFR rise is priced as an ascertainment artifact, exactly as WHO reads it, and not as worsening severity. Had I let the CFR path run to 0.55 the implied true CFR would have exceeded the historical band, which is the constraint that pinned `CFR_eff` at 0.520 rather than the raw 0.547.
3. **Late reporting ↔ under-reporting.** `still_unreported_+4` converges onto §5's `underreporting_rate` from above in all four series: 0.601 ≥ 0.597, 0.431 ≥ 0.420, 0.120 ≥ 0.120, 0.216 ≥ 0.216. Same order of magnitude by construction, and no double counting: the recoverable delay (0.177 for DRC cases) is the *difference* between what is unreported now and what stays unreported permanently, and it is driven by `F_now`/`ρ`, never by `rr`. Both deliverables draw `rr` from the **same** arrays, so a draw with severe permanent undercount also carries a high `still_unreported`.
4. **Late reporting ↔ numbers.** `unreported_this_week = 0.778` for DRC cases is large, and that is why (a) the near-term numbers intervals are not narrow (+1 spans 435–842 on a median of 590, a ±40 % band one week out) and (b) the week-31 fall from 839 to 540 reported cases is **not** read as a turn — 272 of week 30's cases were batch, and week 31 still has ~18 % of its own cohort to arrive. The batch-inflow term in the numbers model (routine 2.5–7.5 %/wk plus a 12 % chance of a ~30 % lump) is the mirror image of the late-reporting backfill: what §7 says will arrive late is what the numbers model expects to be reported in later weeks.
5. **Spillover ↔ everything else.** Same affected set (DRC), same anchors, same anchor date, same hotspot read. Uganda's spillover `imported_case` probabilities (0.070/0.133/0.189/0.239) come from the *identical* draws that produce Uganda's numbers rows, so `P(imported by +4) = 0.239` is what forces Uganda's cumulative-cases hi90 above the anchor at every horizon, and it equals Uganda's `any_substantial_change(+4) = 0.24` in the turning-point file to two decimal places. The rising-numbers/border link is applied per neighbour: North Kivu's +31 %/wk with Lubero newly affected on the Goma road lifts Rwanda above Burundi and Tanzania despite Goma itself being silent; Haut-Uélé's growth from 0 to 61 cases lifts CAR above Republic of the Congo; Ituri's flattening keeps the Uganda hazard at the posterior mean instead of scaling it up with national incidence.
6. **Residual tensions, stated not hidden.** (a) `reacceleration(+1) = 0.01` for DRC sits on the interior floor — a >41 % net one-week jump in the *underlying* path is genuinely near-impossible; the reported series could still jump that much on a harmonisation lump, which the numbers file prices but the turning-point file deliberately does not. (b) The current regime is ambiguous between plateau and slow growth, so `continued_trend` and `plateau` split mass that a sharper current signal would concentrate; the band definitions in §4 make that split explicit rather than arbitrary. (c) Uganda's `plateau` is flat at 0.07 across horizons because it is a per-week single-importation probability, and point-in-time regimes need not be monotone.

---

## 9. Sources

**In-repo data** (all outbreak figures): `data/processed/DRC_numerical_data_daily.csv`, `data/processed/DRC_numerical_data_daily_metadata.json`, `data/processed/uganda/{numerical_data_uganda_cases.csv, numerical_data_uganda_numerical_values.csv, numerical_data_uganda_metadata.json}`, `data/context-summaries/context_summary.json`, `data/spread-summaries/spread_summary.json`, `data/npi-summaries/npi_summary.json`, `data/pharma-summaries/pharma_summary.json`, `data/web_research/{acceptance,effectiveness,other_findings,flexible}_summary.json`, `data/raw/bdbv2026_mobility_data/{README_bdbv2026_mobility_data.md, manifest.json, data/cross-border-movements/*}`.

Primary reports behind those summaries, as recorded in their `report_history`: INSP SitReps N°073–080 (reporting days 26 July – 2 August 2026; N°080 at `https://insp.cd/sitrep-n080-mve-b_02-08-2026/`), WHO AFRO weekly external situation report 11 (data as of 26 July 2026), and Africa CDC executive situation briefs N°69, 71, 74, 75, 76 (reporting days 25, 27, 30, 31 July and 1 August 2026).

**Methods and epidemiological parameters from the web** (no outbreak figures taken from these), retrieved 2026-08-04:

* WHO Ebola Response Team, *Ebola Virus Disease in West Africa — The First 9 Months*, NEJM 2014 — mean serial interval / generation time **15.3 ± 9.3 days**: https://www.nejm.org/doi/full/10.1056/NEJMoa1411100
* Wallinga J & Lipsitch M, *How generation intervals shape the relationship between growth rates and reproductive numbers*, Proc R Soc B 274:599–604, 2007 — the gamma moment-closure `R = (1 + r·b)^a` used for the r → Rt conversion: https://royalsocietypublishing.org/doi/10.1098/rspb.2006.3754
* *Multi-model forecasts of the ongoing Ebola epidemic in the DRC, March–October 2019* — damped/sub-exponential growth and ensemble spread for short-horizon EVD forecasts: https://pmc.ncbi.nlm.nih.gov/articles/PMC7482568/
* MacNeil A et al., *Proportion of Deaths and Clinical Features in Bundibugyo Ebola Virus Infection, Uganda*, Emerg Infect Dis 16(12), 2010 — 2007 Uganda BDBV: 93 putative cases, 56 lab-confirmed, 37 deaths (25 % overall, 40 % among acute-specimen-confirmed): https://wwwnc.cdc.gov/eid/article/16/12/10-0627_article
* Kratz T et al., *Ebola Virus Disease Outbreak in Isiro, DRC, 2012*, PLOS ONE 2015 — 36 confirmed + 21 probable + 5 suspect cases, 34 deaths, CFR **54.8 %**: https://journals.plos.org/plosone/article?id=10.1371%2Fjournal.pone.0129333
* CEPI, *Ebola Bundibugyo* — BDBV CFR historically 30–50 %: https://cepi.net/ebola-bundibugyo
* epiverse-trace `cfr` — case-ascertainment estimation from an observed CFR against a literature baseline severity, implementing Nishiura et al. (2009) with a gamma onset-to-death delay: https://epiverse-trace.github.io/cfr/
* Bulterys P et al., *Novel Use of Capture-Recapture Methods to Estimate Completeness of Contact Tracing during an Ebola Outbreak, DRC 2018–2020*, Emerg Infect Dis 27(12) — contact tracing found only about half of case-patients with infected contacts: https://wwwnc.cdc.gov/eid/article/27/12/20-4958_article
* Höhle M & an der Heiden M, *Bayesian nowcasting during the STEC O104:H4 outbreak in Germany, 2011* — occurred-but-not-yet-reported estimation under right truncation: https://pubmed.ncbi.nlm.nih.gov/24930473/
* van de Kassteele J et al., *Nowcasting the Number of New Symptomatic Cases During Infectious Disease Outbreaks Using Constrained P-spline Smoothing*: https://pmc.ncbi.nlm.nih.gov/articles/PMC6684223/
* Epinowcast, *Baseline nowcasting methods for handling delays in epidemiological data* — chain-ladder baseline: https://www.epinowcast.org/posts/2025-08-17-baselinenowcast/
* *Importation risk and preparedness priorities across Africa in the 2026 Bundibugyo Ebola outbreak* — the daily-Poisson-hazard importation structure (infectious prevalence × cross-border mobility × point-of-entry detection sensitivity): https://www.evmodelers.org/publication/26fanimp/
* Mboera LEG et al., *Estimating Risk of Introduction of Ebola Virus Disease from the DRC to Tanzania: A Qualitative Assessment* — proximity / cross-border volume / shared-route prioritisation used for the structural-prior ordering: https://www.ncbi.nlm.nih.gov/pmc/articles/PMC9620938/
