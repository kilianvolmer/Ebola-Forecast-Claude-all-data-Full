# Underreporting (ascertainment) nowcast — 2026 Bundibugyo virus disease outbreak

**forecast_date:** 2026-09-08 (run context)
**Output CSV:** `forecasts/underreporting/2026-09-08_full.csv` (12 rows = 2 countries × 2 metrics × 3 quantities)
**Scripts:**
`reasoning/2026-09-08_underreporting-full_cfr-deconvolution.py`,
`reasoning/2026-09-08_underreporting-full_model.py`,
`reasoning/2026-09-08_underreporting-full_selfcheck.py`
(intermediate: `reasoning/2026-09-08_underreporting-full_cfr.json`)
**Prior run consulted as a prior, not copied:** `reasoning/2026-09-01_underreporting-full.md`.
Changes against it are flagged **[CHANGE vs 9-01]**.

**Estimand.** `reporting_rate` (ρ) = reported **laboratory-confirmed** count at `anchor_date`
divided by the **true** cumulative number of symptomatic BDBV cases (cases) / deaths among BDBV
cases (deaths) occurring on or before that date. This is a **present-state nowcast of the
permanent undercount** — events never captured by any channel — and is distinct from
late-reporting backfill. It is **not** a +1..+4-week forecast of counts, regime or spillover;
there is no `horizon` column.

**Case definition of the target.** "Cases" = symptomatic disease meeting the national case
definition; asymptomatic/paucisymptomatic infection is **excluded** from the denominator.
"Reported" = the confirmed count only, which is what the repo series carries; epi-linked unswabbed
**probable** cases and deaths are therefore part of the *true* total but not of the *reported*
total, and that is a quantified part of the gap in both countries.

**Headline result**

| Country | Metric | ρ (median) | 50% | 90% | underreporting factor |
|---|---|---|---|---|---|
| DRC | cases | 0.413 | 0.369–0.460 | 0.313–0.537 | **2.42** (90% 1.86–3.19) |
| DRC | deaths | 0.624 | 0.580–0.670 | 0.516–0.737 | **1.60** (90% 1.36–1.94) |
| Uganda | cases | 0.874 | 0.823–0.924 | 0.721–0.956 | **1.14** (90% 1.05–1.39) |
| Uganda | deaths | 0.665 | 0.606–0.717 | 0.486–0.803 | **1.50** (90% 1.25–2.06) |

Movement against 9-01: DRC cases 2.38 → **2.42** (worse), DRC deaths 1.55 → **1.60** (worse),
Uganda cases 1.15 → **1.14**, Uganda deaths 1.51 → **1.50**. This week is the **mirror image of
last week**. Last week every internal signal improved and was cancelled by a worse external
estimate. This week the external anchor is essentially unchanged (WHO's 3–4× now corroborated by a
fresh Africa CDC 3×, 2 Sep) while **the internal death channel deteriorated sharply**: the Ituri
post-mortem swab rate per death alert fell 71.4% → **58.6%**, safe-and-dignified-burial completion
84.4% → **71.4%**, the weekly community share of confirmed deaths rose 63.3% → **76.0%**, and North
Kivu's laboratory positivity **doubled** (9.1% → 18.1%). Unweighted mechanistic ρ_C fell
0.484 → **0.471** and ρ_D 0.668 → **0.646**. §6 sets this out.

---

## 1. Countries in and out

| Country | Status in repo | In estimate? | Why |
|---|---|---|---|
| **DR Congo** | `status: active`, last confirmed case **2026-09-05**, six provinces (Ituri, North Kivu, Haut-Uélé, Tshopo, South Kivu, Bas-Uélé), **61 of 151 health zones (40.4%)** after **Kayna (North Kivu, 4 Sep)** | **Yes** | Sustained, still-expanding community transmission; 82 new confirmations on the anchor day alone. The second IHR (2005) Emergency Committee (meeting 18 Aug, report 28 Aug 2026) calls the continuing rapid growth and geographic expansion "of grave concern"; the DG determined on 24 Aug that it continues to meet the PHEIC criteria |
| **Uganda** | `status: ended` — MoH declared the outbreak **over on 28 July 2026**; WHO declared it over on **25 August 2026** after 42 clear days (ECDC CDTR week 35); 20 confirmed (15 imported + 5 local), last confirmed case **2026-06-21**, 0 active contacts, 0 admissions | **Yes, with a status caveat** | Not a single imported case: a documented **local secondary chain** of 5 cases including health workers and the index case's driver. Transmission is no longer ongoing, so this is a **terminal (final) cumulative** ascertainment estimate for a closed chain, not a live one. Retained because the brief names cross-border Uganda and because the final undercount is a well-defined quantity. **79 days have now elapsed since the last confirmed case, 54 since the last discharge, 42 since the MoH declaration and 14 since WHO's**, with no re-introduction detected |
| France | `status: ended` — 1 imported case (an ALIMA intensivist), recovered and discharged 4 Jul; WHO SR 15 (data to 23 Aug) records 50 consecutive clear days and treats the episode as over | **No** | Single imported/recovered case — excluded per the brief |
| Germany | 1 **medevac** (US humanitarian worker, Frankfurt high-isolation unit); no first- or last-case date recorded, and the country does not appear in WHO's country summary table | **No** | Single medevac-only case — excluded per the brief |

Sources: `data/spread-summaries/spread_summary.json` rows 0, 5, 41, 58;
`data/web_research/flexible_summary.json` idx 149, 164;
`data/processed/uganda/numerical_data_uganda_metadata.json`.

## 2. Anchors and reported counts (all in-repo)

| Country | `anchor_date` | Confirmed cases | Confirmed deaths | Recovered | Source |
|---|---|---|---|---|---|
| DRC | **2026-09-05** | **6,604** | **3,175** | **1,548** | `data/processed/DRC_numerical_data_daily.csv` last row + `..._metadata.json` `insp_fallback` recording **INSP SitRep N°114** (`insp.cd/sitrep-n114-mvebdb-06-09-2026/`, PDF `SitRep_MVEBDB_114_05_09_2026.pdf`), narrated in `spread_summary.json` row 0 |
| Uganda | **2026-07-28** | **20** | **2** | 18 | `data/processed/uganda/numerical_data_uganda_numerical_values.csv`; metadata `dashboard_as_of_date: 2026-07-28`, "Updated 42 days ago" — also the MoH end-of-outbreak declaration date. `total_persons_tested` **3,525** |

Per-country anchors, because the two national reporting streams have different as-of dates (DRC
3 days behind `forecast_date`; the Ugandan MoH dashboard has published nothing since the
declaration). Nothing in the Uganda estimate depends on this choice; the counts are identical in
every later Africa CDC brief and in WHO SR 15, which retain them as historical cumulative totals
only, explicitly excluded from DRC operational indicators.

Derived at the DRC anchor: crude confirmed CFR = 3175/6604 = **0.4808**; resolved-case CFR =
3175/(3175+1548) = **0.6722**; share of confirmed cases with a known outcome = 4723/6604 =
**0.7152** (1,881 cases, 28.5%, still have no recorded outcome).

### 2a. Data quality of the refreshed DRC series — **no repairs needed this week**

**[CHANGE vs 9-01]** For the first time in three runs the processed CSV required **no column
repairs**. `2026-09-08_underreporting-full_cfr-deconvolution.py` reads
`data/processed/DRC_numerical_data_daily.csv` directly and asserts monotonicity of both cumulative
curves and deaths ≤ cases; 106 anchor rows pass. The single dropped row is **2026-08-05**, whose
case and death cells are blank. Every August row that last week had to be repaired from the INSP
sitrep narration (8, 12–14, 16, 18, 21–23, 25, 27, 29, 30 Aug) now carries the same values the
sitreps give, in the correct columns — the upstream parser has been fixed.

**Anchor-week validation (six independent arithmetic closures).** INSP's narration in
`spread_summary.json` row 0 gives, for each reporting day, the community swab-confirmed and
intra-CTE deaths. Each day's cumulative death total closes exactly:

| Day | SitRep | community + intra-CTE | = day's deaths | cumulative |
|---|---|---|---|---|
| 31 Aug | N°109 | 43 + 14 | 57 | 2,950 + 57 = **3,007** ✔ |
| 1 Sep | N°110 | 25 + 7 | 32 | 3,007 + 32 = **3,039** ✔ |
| 2 Sep | N°111 | 24 + 9 | 33 | 3,039 + 33 = **3,072** ✔ |
| 3 Sep | N°112 | 17 + 6 | 23 | 3,072 + 23 = **3,095** ✔ |
| 4 Sep | N°113 | 30 + 9 | 39 | 3,095 + 39 = **3,134** ✔ |
| 5 Sep | N°114 | 32 + 9 | 41 | 3,134 + 41 = **3,175** ✔ |

Cases close the same way (e.g. 6,522 + 82 = 6,604 on the anchor day; the day's new confirmations
were Ituri 49, North Kivu 31, Haut-Uélé 2). A **second, independent** closure comes from the
laboratory pillar (`npi_summary.json` idx 5): deceased-positive results over the same six days are
Ituri 87 + North Kivu 82 + Haut-Uélé 2 = **171**, exactly the 171 community swab-confirmed deaths
counted from the epidemiological pillar. The anchor sits **45 days clear** of the 22 July
harmonisation batch, and no comparable batch has appeared since.

**Reconciliation on matching dates (WHO / INSP over aggregators).**
* North Kivu contact follow-up: Radio Okapi (3 Sep) relays the provincial coordination claiming
  **90%** on data to 2 Sep (>7,400 of 8,300); INSP/Actualité.cd give **84.9%** (7,674 of 9,034) on
  the same date. The **INSP figure is used**.
* Contact-tracing coverage: AP (21 Aug) put tracing at 16% of expected and Al Jazeera (31 Aug) said
  it is "failing", while Al Jazeera (24 Aug) reported it had "improved from 30% in June to more than
  85%". These are two different denominators. The estimate uses **INSP's own listed totals** and
  **WHO's own institutional 13-listed-contacts-per-case**, not the wire figures.
* Community-death share: `effectiveness_summary.json` idx 12 records an AP claim (21 Aug) of **97%**
  of deaths on 17 August outside treatment centres, against INSP's own 29/42 = 69.0% for that day.
  The AP figure remains **rejected** in favour of INSP. RFI's Telegram ">7 in 10 in the preceding
  week" (1 and 4 Sep) matches INSP's 76.0% and is used only as corroboration.
* Untested bodies: RFI/Telegram, Actualité.cd and Congo Quotidien (all reporting 30 Aug–4 Sep) give
  42 bodies unsampled on 1 Sep, then ~11, 9, 7. These match INSP's own daily counts exactly and
  ultimately derive from the same response bulletins, so they are treated as **one** source.

## 3. Method

**(a) CFR deconvolution / severity-based ascertainment**, as implemented in the Epiverse-TRACE
`cfr` R package (`cfr::cfr_static`, `cfr::estimate_ascertainment`). Re-verified this run
(<https://cran.r-project.org/web/packages/cfr/vignettes/estimate_ascertainment.html>, which states
the ascertainment ratio is the ratio of a baseline (literature) CFR to the delay-adjusted CFR),
using the delay correction of **Nishiura H, Klinkenberg D, Roberts M, Heesterbeek JAP, "Early
Epidemiological Assessment of the Virulence of Emerging Infectious Diseases: A Case Study of an
Influenza Pandemic", PLoS ONE 2009;4(8):e6852**:

  `u_T = Σ_i c_i F(T−i) / Σ_i c_i`,  `CFR_adj = D_T /(C_T · u_T)`, F = CDF of the report-to-death delay.

That standard inversion implicitly assumes deaths are perfectly ascertained; here it is generalised
through the coherence identity, which keeps the two metrics tied together instead of set
independently:
`c_true = D_true/C_true = CFR_adj · ρ_C/ρ_D`  ⇒  **`ρ_C = (c_true / CFR_adj) · ρ_D`**.

**(b) Capture–recapture and burial-swab benchmarks** (external, cited; used as plausibility checks
and as priors on mechanism, never as inputs). All re-verified against source this run:
- **Gignoux E, Idowu R, Bawo L, Hurum L, Sprecher A, Bastard M, et al. "Use of capture–recapture to
  estimate underreporting of Ebola virus disease." Emerg Infect Dis 2015;21(12):2265–7.
  doi:10.3201/eid2112.150756** (Montserrado County, Liberia, 1 Jun–14 Aug 2014): two-source Chapman
  CRC on **227 MoHSW records + 99 ETU records with 25 in both = 301 unique → 876 (95% CI
  608–1,143)**, a **2.91× undercount on the merged lists** (the paper's own phrasing: "at least
  3-fold higher than reported"). <https://pmc.ncbi.nlm.nih.gov/articles/PMC4672419/>
- **Rothstein JD, et al. Emerg Infect Dis 2021;27(12)** (unilist CRC, Beni Health Zone, DRC,
  2018–2020): contact-tracing sensitivity **99%** for case-patients with *any* contacts but **49%
  (0.43–0.55)** for case-patients with *infected* contacts.
  <https://wwwnc.cdc.gov/eid/article/27/12/20-4958_article>
- **Dalziel BD, Lau MSY, Tiffany A, McClelland A, Zelner J, Bliss JR, Grenfell BT. "Unreported cases
  in the 2014-2016 Ebola epidemic: Spatiotemporal variation, and implications for estimating
  transmission." PLoS Negl Trop Dis 2018;12(1):e0006161** — the closest published analogue to the
  DRC death channel because it uses **exactly the same measurement**: **6,491 Safe and Dignified
  Burial records** over 25 weeks, Sierra Leone, with laboratory results for 4,020 (61.9%) and 386
  positive (9.6%). Estimated reporting rates on 20 Oct 2014 were **0.68 (CrI 0.45–0.73) Western Area
  Urban, 0.55 Western Area Rural, 0.33 Bo, 0.27 Bombali**, rising to ≈**0.83 or higher in every
  district by 30 Mar 2015** (the capital reached 0.96 by 5 Jan while Bo and Bombali stayed near
  their initial values much longer). This fixes both the **level** of a functioning SDB-swab channel
  and its **trajectory**, and warns that transmission estimates corrected for dynamic underreporting
  diverge materially from uncorrected ones. DRC is ~3.7 months in.
  <https://journals.plos.org/plosntds/article?id=10.1371/journal.pntd.0006161>
- The outbreak's **own** in-repo record review (Mongbwalu, §4a).

**(c) Delay distribution.** Gamma, means 3–10 d (sd scaled), because the DRC series is dated by
**confirmation/report**, not symptom onset, so confirmation-to-death is shorter than onset-to-death.
In-repo anchor: WHO (data to 2 Aug) reports a **median eight days from symptom onset to death, with
almost half of deaths within the first week of illness** (`context_summary.json` idx 141). A 5-day
central confirmation-to-death mean is well supported.

**(d) True-CFR benchmark (labelled).** **BDBV historical CFR 25%–51%** — Boatemaa, Osei & Forkuo,
PRISMA-ScR scoping review of 100 studies (4,379 records screened), *BMC Infect Dis*, 9 Jul 2026,
recorded in `data/web_research/flexible_summary.json` idx 24; independently corroborated there by
**US CDC MMWR, 11 Jun 2026 (25%–50% in the 2007 and 2012 BDBV outbreaks)**.

**(e) Confirmed-versus-total benchmark (context only, labelled).** **ECDC CDTR week 33
(14 Aug 2026)** records the 2018–2020 North Kivu/Ituri outbreak as **3,470 cases = 3,317 confirmed
+ 153 probable**, i.e. confirmed/total = **0.956** in a far better-ascertained Ebola response
(`flexible_summary.json` idx 103). Not added as a separate term — epi-linked unswabbed deaths are
already inside `ρ_out` — but it fixes the scale.

**(f) Monte Carlo.** 800,000 joint draws over all inputs (seed 20260908). The external
stated-detection estimates enter as an **importance-weighting likelihood** on the case factor
1/ρ_C so that ρ_C and ρ_D stay jointly coherent through the identity (effective sample size
552,240 of 800,000). Uganda uses a component-accounting route instead (§5) because the CFR route is
uninformative at n = 20 (2 deaths in 20 cases gives an exact binomial 95% CI of 1.2%–31.7%,
spanning the whole benchmark).

**(g) Prior elicitation.** Priors are elicited as (median, 5th, 95th) with **asymmetric** intervals,
sampled as a **two-piece ("split") normal** on the logit/log scale so the median and *both* stated
bounds are reproduced exactly.

Not used as inputs, recorded only as context: the WHO stochastic SEIRD study (Chamla et al.,
*Lancet Infect Dis*, 25 Jun 2026), the US CDC branching-process MMWR scenarios (11 Jun 2026), and
the live epiforecasts `BVDOutbreakSize` Bayesian ascertainment nowcast (`flexible_summary.json`
idx 29) — methodological comparators only; no figure was taken from them, per the "no web figures
for the current outbreak" rule.

---

## 4. DRC — signal by signal

### 4a. Deaths (ρ_D)

Mechanistic decomposition `ρ_D = [(1−f)·ρ_etc + f·ρ_out] · resid · pre_D`, where `f` is the true
share of deaths occurring **outside** the designated ETC/transit network.

| Signal | Value at/near the anchor | Source | Direction / magnitude |
|---|---|---|---|
| **Outside-network death share `f`** | INSP national community/intra-CTE split of confirmed deaths, day by day for the anchor week: 43/14 (31 Aug), 25/7 (1 Sep), 24/9 (2), 17/6 (3), 30/9 (4), 32/9 (5) — **pooled 171/225 = 76.0%**, against 171/270 = 63.3% (24–30 Aug) and 171/302 = 56.6% (17–23 Aug, which is also WHO's own 7-day figure to 23 Aug). Carrying the observed cumulative share forward on the published daily splits gives **`g` = (0.581 × 2,950 + 171)/3,175 = 0.5937**. WHO's six-week average to 16 Aug was ~162 community and 98 facility deaths per week = 62.3%. WHO's definition matters: a "community death" is any death **outside a designated Ebola treatment facility, including in another non-Ebola health facility** | `context_summary.json` idx 141; `spread_summary.json` row 0; `effectiveness_summary.json` idx 12 | **0.665**, 90% [0.578, 0.752] **[CHANGE vs 9-01: 0.645 → 0.665]**. The observed share is a *lower* bound on the true `f` (because ρ_out < ρ_etc, missed deaths are disproportionately outside), so the median sits above `g`. The cumulative estimand moves far less than the weekly share: the anchor week is only 225/3,175 = **7.1%** of cumulative deaths, so a +12.7-point weekly move buys +2.0 points on `f` |
| **In-network death capture `ρ_etc`** | Deaths inside the network are counted patient by patient and bed occupancy, admissions and exits are reconciled daily in every province. 5 Sep: Ituri 510/978 beds (52.1%), **North Kivu 253/220 = 115.0% — still over capacity**, Haut-Uélé 65/128 (50.8%), Tshopo 6/25, South Kivu 17/25; 851 patients in isolation nationally; 136 of the day's 286 investigated suspected cases transferred to a CT/CTE | `pharma_summary.json` idx 3; `context_summary.json` idx 17 | **0.955**, 90% [0.895, 0.990] (unchanged). Ituri occupancy improved materially (53.6% → 52.1% on a rising census). North Kivu has now exceeded capacity every day since 26 Aug (118.6% on 2 Sep, 102.7%, 107.7%, 115.0%), with INSP recording "some patients still cared for in **non-standardised structures**"; Nizi, Mambasa and Mandima saturated for suspected cases with 39 patients in critical condition; Bas-Uélé still has neither a standards-compliant CTE nor an ambulance. Note the mechanism: spill-over out of the CTE network **raises `f`**, it does not lower `ρ_etc` |
| **`ρ_out`** — direct route **[KEY CHANGE]** | Ituri **post-mortem swabs per death alert**: 61/93 (31 Aug), 65/126 (1 Sep), 56/91 (2), 48/83 (3), 52/80 (4), 56/104 (5) — **pooled 338/577 = 58.6%**, against 312/437 = 71.4% pooled 23–30 Aug. **SDB completion over the same days 412/577 = 71.4%**, down from 84.4%. **108 bodies could not be swabbed for community resistance in six days** (9, 42, 11, 9, 7, 30) | `npi_summary.json` idx 4 | **A 12.8-point fall on a larger, six-day denominator.** This is the single largest internal mover of the week and reverses the whole of last fortnight's gain. Alert volume also rose (96/day vs 87/day), so the fall is a capture failure, not a denominator artefact |
| **`ρ_out`** — cumulative weighting | The estimand is **cumulative**. **999 of the 3,175 deaths (31.5%)** accrued on or before 20 Jul under a worse regime (~0.54), 1,326 (41.8%) 21 Jul–15 Aug (~0.63), 625 (19.7%) 16–30 Aug (~0.67) and 225 (7.1%) in the anchor week (0.586 measured) ⇒ `0.315×0.54 + 0.418×0.63 + 0.197×0.67 + 0.071×0.586 = 0.606` | repo series; `npi_summary.json` idx 4 | Flat (0.608 → 0.606): the rising better-regime weight is exactly offset by the new bad week |
| **`ρ_out`** — cumulative internal-consistency route | Inverting `g = f·ρ_out /[f·ρ_out+(1−f)·ρ_etc]` on the **cumulative** observed share `g = 0.5937` at f = 0.665: `ρ_out/ρ_etc = [g/(1−g)]·[(1−f)/f] = 1.4611 × 0.5038 = 0.7361`, so with ρ_etc = 0.955, **ρ_out ≈ 0.703** | `context_summary.json` idx 141 + repo series | Independent of the swab ratios; still the highest of the three routes |
| **`ρ_out`** — floor, coverage gaps and the external benchmark | Mongbwalu retrospective review, 1 Apr–14 May 2026: 256 records, **57 hospital deaths**; five health-area nurses surfaced **45 further community deaths never notified** ⇒ notification rate 57/102 = **0.559** at outbreak onset. Against the anchor week: **42 bodies unswabbed on 1 September alone** and 30 on the anchor day itself, with resistance named at Nyankunde, Rwampara, Nia-Nia, Tchomia, Mangala, Mandima, Fataki, Bambu, Lita, Kilo and Bunia; in **Haut-Uélé a body was forcibly removed from the Pawa treatment centre on 30 Aug, intercepted by police and then released at a checkpoint without any sample being taken**, and **10 of that province's 24 health areas are mapped as resistance zones**; 17–21 refusals of isolation per day in Ituri alone over 30 Aug–4 Sep; a confirmed patient absconded at Katwa on 4 Sep and another refused admission at Lubero. **External benchmark:** Dalziel 2018 puts the same SDB-swab channel at 0.27–0.68 early and ≥0.83 by ~6 months | `context_summary.json` idx 13; `npi_summary.json` idx 4; `acceptance_summary.json` idx 58, 63, 64; `effectiveness_summary.json` idx 12 | **Median 0.605, 90% [0.450, 0.770]** **[CHANGE vs 9-01: 0.630 → 0.605]**. The alert denominators are **all-cause death alerts**, so these ratios bound capture *given an alert*; the never-alerted clandestine-burial fraction is outside the measure entirely, which is what the lower tail carries. Median sits between the measured direct route (0.586) and the cumulative-weighted route (0.606), below the inversion (0.703), above the Mongbwalu floor (0.559) |
| **Residual national reporting loss `resid`** | Pillar reporting remains incomplete and uneven and **INSP says so itself**: **South Kivu transmitted no alert data at all on 1, 3 and 5 September** (so the national verification rates cover five provinces only); **Bas-Uélé transmitted no point-of-entry report at all on 4 Sep** and no completeness indicator on 5 Sep; **Haut-Uélé appears in none of the infection-prevention, risk-communication or logistics sections on 1–5 Sep**; **North Kivu's IPC reporting covered only 7 of its 15 health zones (46%) on 5 Sep**; national alert verification ran 95.7%, 99.0%, **84.4%**, 91.2%, **84.1%** over 1–5 Sep; point-of-entry completeness fell 86.3% → 78.9% on 4 Sep, with South Kivu at 55.5% all week. **New this week:** the daily alert volume swung 1,628 → 2,445 → 1,705 → 2,610 → 1,792 → 2,144 → 1,628 and **INSP itself states that the 31 Aug +50.2% spike "requires a verification of the completeness and of the temporal scope of the reporting"**, a caution Africa CDC repeats. Tshopo is notifying confirmed cases **without a usable address**, so no ring could be opened around its 20th, 21st and 22nd cases. INSP's standing footnote since 25 May: **"deaths among confirmed cases are underestimated because diagnostic confirmation is late"** | `context_summary.json` idx 194, 209, 210, 213, 17, 18 | **0.918**, 90% [0.840, 0.980] **[CHANGE vs 9-01: 0.920 → 0.918]** — a whisker worse. South Kivu's alert stream dropped out on half the anchor week (against two days last week) and INSP has for the first time put a formal completeness warning on its own daily picture |
| **`pre_D` — pre-declaration block** | Two in-repo-cited analyses disagree. (i) WHO (10 Aug) dates the start to **February 2026** on genomic sequencing, early cases misattributed to malaria and typhoid; INRB BEAST **tMRCA 8 Mar 2026 (95% HPD 1 Feb – 5 Apr)**, doubling time 11.7 d; US CDC back-inferred a spillover date of 19 Feb. (ii) A medRxiv back-calculation (Verheyden & Mudogo, 12 Aug 2026) places transmission onset at **19 April 2026 (95% HDI 9–27 Apr)** with only **4–13 circulating cases at the 5 May alert and ~20–38 by the 15 May declaration** | `other_findings_summary.json` idx 22; `flexible_summary.json` idx 0, 1, 4, 87 | **0.975**, 90% [0.942, 0.994] **[CHANGE vs 9-01: 0.974 → 0.975]** — mechanically a little smaller each week, because exponential growth back-loads cumulative incidence |

**Sizing `pre_D` / `pre_C` honestly.** From tMRCA 8 Mar to the 15 May declaration is 68 days = 5.81
doublings at 11.7 d; from tMRCA to the 5 Sep anchor is 181 days = 15.47 doublings, so pure
phylodynamic back-extrapolation puts the pre-declaration block at `2^5.81 / 2^15.47 ≈ 0.12%` of the
total (0.2% a week ago). In-repo evidence pushes it up (Mongbwalu's 45 unnotified community deaths
for 1 Apr–14 May, against 4 confirmed deaths *nationally* on 14 May) and the back-calculation pushes
it down. Net: a **few per cent**, larger for deaths than for cases ⇒ `pre_D` 0.975, `pre_C` 0.980.
Removing the block entirely moves the death factor 1.55 → 1.51 and the case factor 2.09 → 2.05
(§7), so it remains a real but second-order lever.

**Arithmetic at the medians:** `(1−0.665)·0.955 + 0.665·0.605 = 0.3199 + 0.4023 = 0.7223`;
`× 0.918 = 0.6630`; `× 0.975 = 0.6464`. Monte Carlo median (unweighted) **0.6463**; after the joint
external weighting (which correlates ρ_D with ρ_C through the identity) the posterior median is
**ρ_D = 0.624** (factor 1.60).

### 4b. Cases (ρ_C)

Delay-adjusted CFR from `2026-09-08_underreporting-full_cfr-deconvolution.py`
(106 sitrep anchor rows, 2026-05-14 → 2026-09-05, interpolated to a daily grid and differenced):

| delay mean (sd) | u_T | CFR_adj as-reported | CFR_adj de-harmonised |
|---|---|---|---|
| 3 (2.5) | 0.9553 | 0.5033 | 0.5033 |
| 4 (3.0) | 0.9431 | 0.5098 | 0.5098 |
| **5 (4.0)** | **0.9313** | **0.5162** | **0.5162** |
| 6 (4.5) | 0.9194 | 0.5229 | 0.5229 |
| 8 (6.0) | 0.8957 | 0.5367 | 0.5367 |
| 10 (7.0) | 0.8719 | 0.5514 | 0.5514 |

Central **CFR_adj = 0.5162**, full range 0.5033–0.5514; carried as split-lognormal (median 0.5162,
5–95% 0.498–0.562). Sanity: it sits between the crude 0.4808 and the resolved-case upper bound
0.6722. ✔ **[CHANGE vs 9-01: 0.5189 → 0.5162]** — a fourth consecutive small *fall*, this time
because the **crude CFR itself fell** (0.4836 → 0.4808) while `u_T` was flat (0.9320 → 0.9313).
Confirmations *re*-accelerated slightly (~74/day over 24–30 Aug to **~80/day over 30 Aug–5 Sep**)
but deaths decelerated more.

| Signal | Value at/near the anchor | Source | Direction / magnitude |
|---|---|---|---|
| **Elevated delay-adjusted CFR vs benchmark** (primary) | `CFR_adj = 0.5162` (0.498–0.562) against a BDBV benchmark of **25%–51%** | benchmark: `flexible_summary.json` idx 24 | Still **at or above the top** of the benchmark ⇒ missed milder cases. Marginally less extreme than a week ago |
| **`c_true` internal anchor** — best-ascertained subgroup | **Africa CDC continental indicators, 26–28 Aug 2026: 174 cumulative health-care-worker infections (170 DRC, 4 Uganda) with 49 deaths, all in DRC ⇒ DRC crude CFR 49/170 = 28.8%**, against a national crude of 48.1% on the same days. WHO's consolidated data as of 16 and 23 Aug give 155 HCW infections with 45 deaths = 29.0%. The Ituri frontline register's last full breakdown (5 Aug) was 141 confirmed, 43 deaths, 71 recovered, 24 hospitalised ⇒ crude 30.5%, **resolved-case 43/114 = 37.7%** | `context_summary.json` idx 1 | Health workers are the subgroup with near-complete case ascertainment (occupational monitoring, testing on symptom onset, earliest care) and their **29–38%** CFR sits ~19 points below the national confirmed 48.1%. `c_true` median **0.38**, 90% [0.28, 0.50] (unchanged). **No newer HCW figure exists in the repo** — the 26–28 Aug reading is now 8–10 days stale, which is a precision cost, not a level change |
| **External stated-detection estimate** (likelihood) | Three statements now cluster: (i) **WHO Secretariat, second IHR (2005) Emergency Committee report (meeting 18 Aug, transmitted 28 Aug, indicators to 12 Aug): "Triangulation across multiple methods and data sources further estimated that the true size of the epidemic is 3 to 4 times larger than reflected by surveillance data"**, with case-based Rt 1.24 "likely to understate true transmission because of low case ascertainment" and deaths treated as the more reliable indicator "given higher relative ascertainment of fatal outcomes" (mortality-based Rt 1.55); (ii) **[NEW] AP copy carried by ABC News, 2 September 2026 — three days before the anchor — reporting Africa CDC estimating the true number of cases "may be three times the recorded figure"**; (iii) Africa CDC's Yap Boum (AP via The Canadian Press, 21 Aug): **30–40% of cases detected** (2.5–3.3×) | `flexible_summary.json` idx 150; `other_findings_summary.json` idx 1 | **[CHANGE vs 9-01]** The freshest statement is a clean **3×** and corroborates the *lower* half of WHO's 3–4×. Carried as a split-lognormal on the factor, median **3.05**, 90% **[2.05, 4.50]** — a whisker lower and narrower than last week's 3.10 [2.05, 4.60]. The band stays deliberately wider than the union of the statements (2.5–4.0) because none publishes a method, denominator or credible interval, the WHO figure rests on data to 12 Aug, and "size of the epidemic" may target *infections* rather than the symptomatic-case estimand used here |
| **Contact identification — the binding gap** | INSP's own listed total at the anchor: **23,880 contacts to follow for the 1,659 cases of the previous three weeks (6,604 − 4,945) = 14.39 per case ⇒ 24.0–36.0% of Africa CDC's 40–60-per-case expectation**, against 14.15 per case (23.6–35.4%) a week ago. WHO's IHR EC report (data to 12 Aug) gives an institutional **13 listed contacts per case, "far lower than observed in previous viral haemorrhagic fever outbreaks"**, with only **~20% of cases identified through follow-up of listed contacts and only ~40% eventually linked to a chain of transmission**. **[NEW] Al Jazeera (2 Sep), citing US CDC: "up to 80% of new cases are occurring outside known contacts"** — the same number WHO AFRO gave on 17 July, i.e. **flat at a bad level for seven weeks** | `flexible_summary.json` idx 151, 36; `context_summary.json` idx 18, 180; `effectiveness_summary.json` idx 0 | Marginally better on the repo-derived measure (14.15 → 14.39) but still an order of magnitude short of the Rothstein benchmark (99% CRC sensitivity for case-patients with any contacts). **Downward, and the single clearest read on how much is being missed** |
| **Contact follow-up on its own denominator** | 89.0% (1 Sep), 86.5% (2), 88.5% (3), 86.0% (4), **85.7% (5 Sep: 20,459 of 23,880)**. Provincial spread at the anchor: Ituri 90.9%, North Kivu 83.5%, Bas-Uélé 70.4%, Haut-Uélé 70.1%, Tshopo 69.6% — **four of the five reporting provinces below the 85% threshold**, the national figure carried by Ituri's weight | `context_summary.json` idx 18; `effectiveness_summary.json` idx 0 | Used **directionally only**: Africa CDC heads its own briefs "read the contact follow-up rate with caution", and WHO's EC report says the same. Above 85% on every day of the anchor week (against twice in the preceding fortnight) — the one clearly improved surveillance indicator |
| **Testing — the widening of the net has stalled, and reversed in North Kivu** | Ituri samples analysed / positives, 31 Aug–5 Sep: 49/255, 39/347, 60/267, 60/287, 53/341, 49/292 — **pooled 310/1,789 = 17.3%**, against 266/1,455 = 18.3% over 26–30 Aug. North Kivu: 32/224, 20/110, 25/110, 25/176, 31/189, 31/96 — **pooled 164/905 = 18.1%**, against 83/911 = **9.1%**. Two-province pooled **474/2,694 = 17.6%** on 449 samples/day, against 349/2,366 = **14.8%** on 473/day. WHO (23 Aug) records **22 laboratories, 42 RadiOne point-of-care PCR and 9 RT-PCR platforms with capacity above 3,036 samples/day**, 3,435 specimens tested 15–21 Aug (21.2% positive) and 28,094 cumulatively | `npi_summary.json` idx 5; `flexible_summary.json` idx 36 | **Negative, and the reversal of last fortnight's key countervailing signal.** Ituri continued to improve slightly; **North Kivu's positivity doubled on flat-to-falling volumes**, which is the signature of a net that has stopped keeping up with a growing epidemic. Note also that actual throughput (~450–500 samples/day) is **~15% of installed laboratory capacity** — the binding constraint is sample collection and case finding, not the laboratory |
| **Provincial CFR heterogeneity and the shift of the epidemic's centre of gravity** | WHO (16 Aug): crude CFR **70.5% in North Kivu** against 44.1% Ituri and 45.3% Haut-Uélé; health-zone ratios 85.6% Butembo, 75.8% Beni, 68.1% Katwa against 29.8% Bunia. WHO SR 15 (data to 23 Aug): Ituri's share of cases in the most recent 21 days fell 84.0% → **75.1%**, North Kivu rose to 17.6%, Haut-Uélé 6.7%. **[NEW]** RFI (4 and 8 Sep) reports North Kivu confirmed cases up ~16% over 30 Aug–4 Sep and roughly one third of the country's new cases in the previous week, "a sharp increase" and "a shift in the epidemic's centre of gravity away from Ituri"; on the anchor days North Kivu supplied 31 of 86 (4 Sep) and 31 of 82 (5 Sep) new confirmations | `context_summary.json` idx 95; `spread_summary.json` row 0; `effectiveness_summary.json` idx 47 | A medRxiv beta-binomial analysis (30 Jul) concludes health-zone CFRs "index surveillance heterogeneity, ascertainment and administrative reporting rather than biological severity" — which is how this signal is used. **The growth front is moving into the province with the worst CFR, over-saturated treatment capacity, doubled test positivity and documented burial and isolation resistance. Downward for both metrics** |
| **Geographic expansion into worse-ascertained ground** | One newly affected health zone in the anchor week — **Kayna (North Kivu, 4 Sep)** ⇒ 61 of 151 zones (40.4%), 246 of 3,104 health areas (7.9%). **Kayna had previously been considered cleared** (Telegram, 6 Sep), i.e. a zone declared free of transmission was re-seeded. Bas-Uélé still has no standards-compliant CTE and no ambulance; South Kivu's Kavimvira, Kalundu Port SNCC and Baraka crossings have **no isolation facility at all**, so a detected suspected case cannot be held | `spread_summary.json` row 0; `context_summary.json` idx 210; `effectiveness_summary.json` idx 47 | **Downward.** Slower zone-level expansion than the preceding fortnight (one zone vs three), but a re-seeded "cleared" zone is worse evidence about ring containment than a virgin one |
| **Care-seeking and access barriers** | **17–21 refusals of isolation per day in Ituri alone** across Bunia, Rwampara, Tchomia, Lolwa, Bambu, Fataki and Mandima (30 Aug–4 Sep); 20 on 31 Aug alone; a household turned away a decontamination team at Butembo and a health team was assaulted at Kalunguta (3 Sep); a confirmed patient absconded at Katwa and another refused a transit centre at Lubero (4 Sep); Tshopo could not open the ring around its 20th case for community resistance and around its 21st and 22nd for want of an address; CENCO (Radio Okapi, 4 Sep) states that beliefs attributing the disease to sorcery or a curse **discourage people from seeking medical care**; persistent denial named at Nizi, Lopa, Iga, Miala, Soleniama and Mungamba. Counter-signals: **Rwampara, an early epicentre, has shifted from resistance to actively supporting the response with no new cases in the preceding weeks** (Radio Okapi, 5 Sep); recovered patients discharged at Beni used to encourage early care-seeking; customary-leader engagement in North Kivu | `acceptance_summary.json` idx 63, 65, 66, 67, 69; `context_summary.json` idx 213 | All push ρ_C down and widen the case–death gap: a death is a visible event attached to an alert/burial pipeline; a surviving mild case leaves no trace. The Rwampara turnaround is the clearest positive acceptance signal of the outbreak so far, but it is one former epicentre described qualitatively |
| **Mobility corroboration** | Flowminder/Vodacom short-trip outflow from the Mongbwalu epicentre concentrates on **Lita (21.55% of the cohort at D+31), Nizi (16.33), Bambu (11.98), Nyankunde (6.80), Tchomia (6.55), Komanda (3.64), Damas (3.32), Fataki (1.35)** — and Nyankunde, Tchomia, Mangala, Mandima, Fataki, Bambu, Lita and Nia-Nia are precisely the zones appearing in the 31 Aug–5 Sep swab-refusal and burial-resistance lists. The North Kivu cohort's follow-up presence concentrates on **Musienene (1.644 avg subscriber-days), Kalunguta (0.523), Oicha (0.443), Kyondo (0.332), Mabalako (0.306), Mutwanga (0.165)** — Kalunguta, Katwa, Butembo and Lubero all appear in this week's resistance and abscondment reports. Cross-border: 7 points of entry carry **4,357 passengers/day** into Uganda (Kamango/Busunga 1,308, **Mutwanga/Mpondwe 1,047**, Mahagi/Goli 593, Aru/Vurra 566, Ariwara/Odramacaku 448, Boga/Ntoroko 264, Binza/Busanza 131) — and on the anchor day a living alert validated at **PoC Foner Kasindi (Mutwanga HZ)** was referred for care | `data/raw/bdbv2026_mobility_data/data/flowminder_short_trips/processed/flowminder_short_trips__outflow_20260524__static.csv` and `..._nk_subscriber_days_followup_20260608__static.csv` (Flowminder/Vodacom, cohort 3–23 Apr, snapshots 24 May and 8 Jun 2026); `.../cross-border-movements/processed/cross_border__poe_passengers__static.csv` (Imperial MRC GIDA, 18 May 2026); `pharma_summary.json` idx 3 | Context: exposure flows and ascertainment weakness coincide in the same named zones, now on both sides of the Ituri–North Kivu axis. Not an input |
| **Counter-signal: incident death-to-case ratio** | 7-day windows: 0.561 (8→15 Aug), 0.557 (15→22), 0.510 (22→29), **0.469 (29 Aug→5 Sep)**: +563 cases and +264 deaths in the anchor week | repo series | **A fourth consecutive fall, and the largest.** Either case ascertainment is genuinely improving relative to death ascertainment, or the true CFR is falling (Ervebo vaccination, MEURI/experimental treatment and >1,300 beds are all now in place). This is the strongest single argument against a *worsening* case factor and is why ρ_C moved only −0.011 despite the death channel's deterioration |
| **Count harmonisation / classification** | The 22 Jul integration raised cases 2,536 → 2,905 (+14.5%). No comparable batch has appeared in **45 days**, and the anchor closes arithmetically on both metrics on all six days of the week (§2a) | `context_summary.json` idx 17 | Backfill/classification channel, deliberately anchored well clear of the harmonisation |

**Arithmetic:** CFR-route `ρ_C = (0.38 / 0.5162) · 0.6464 · (0.980/0.975) = 0.7361 · 0.6464 · 1.0051
= 0.4783` at the medians (MC median 0.4709). Pooling the external 3–4× / 3× / 30–40%-detected
likelihood pulls it to a posterior median **ρ_C = 0.413** (factor 2.42).

**Coherence check.** Implied eventual true CFR `= CFR_adj · ρ_C/ρ_D = 0.5162 · 0.413/0.624 = 0.341`
— comfortably inside the 25–51% BDBV benchmark, between the Africa CDC health-worker crude (0.288)
and the Ituri register resolved-case CFR (0.377). ✔ The ratio of the *implied totals to date*
(5,086/16,007 = 0.318) is lower, as it must be: **1,881 of the 6,604 confirmed cases have no
recorded outcome yet** (outcome-known share 0.715), so deaths-to-date ÷ cases-to-date is
right-censored below the eventual CFR. ✔

**Death-mechanism closure.** At the posterior medians, `ρ_D = 0.624` with `resid·pre_D = 0.895`
requires `(1−f)·ρ_etc + f·ρ_out = 0.697`; at f = 0.665 and ρ_etc = 0.955 that implies
**`ρ_out ≈ 0.568`** — inside its 90% prior [0.450, 0.770], just above the Mongbwalu floor (0.559)
and just below the **measured** anchor-week swab-per-alert ratio (0.586). **[CHANGE vs 9-01]** last
week the closure implied 0.591 against a measured 0.714, a 12-point tension; this week the closure
sits within 2 points of the measured value, so the external likelihood and the internal mechanism
are far better reconciled than they were. ✔

### 4c. Implied corrected totals (context only — not the deliverable)

- Cases: 6,604 / 0.413 ≈ **16,010** (90% ≈ 12,290 – 21,100)
- Deaths: 3,175 / 0.624 ≈ **5,090** (90% ≈ 4,310 – 6,150)

For scale only, these sit above the WHO stochastic SEIRD central scenario (~8,210 cases by
September 2026; Chamla et al., *Lancet Infect Dis* 2026) and below the US CDC branching-process
20%-isolation scenario (65% of simulations ≥20,000 cases by 22 Aug; *MMWR* 2026;75(22)) — both
recorded in `flexible_summary.json` idx 4, 5. Neither was used as an input. WHO's own IHR EC
triangulation of 3–4× applied to 6,604 confirmed cases would give **19,800–26,400**, above the top
of my 90% interval; §8.1 explains why the posterior does not simply adopt it.

---

## 5. Uganda — signal by signal

**Status.** Uganda's MoH declared the outbreak **over on 28 July 2026** and WHO declared it over on
**25 August 2026** after 42 days without a new confirmed case (ECDC CDTR week 35). The repo carries
`status: ended` with the last confirmed case on **21 June 2026** and 0 active contacts. WHO's weekly
external situation report 15 (data to 23 Aug 2026 — the newest Uganda record in repo) reports 38
consecutive days without a case since the last patient's discharge on 16 July, all identified
contacts completed follow-up, and outbreak status "controlled", retaining **20 confirmed + 1
probable case and 2 confirmed + 1 probable death (21 cases, 3 deaths, CFR 14.3%)** as historical
totals; it notes that continued high transmission in eastern DRC means the risk of cross-border
reintroduction remains. Africa CDC briefs repeat 20/2/18 as **historical** continental totals only,
explicitly excluded from DRC operational indicators. The estimate is therefore the **final**
cumulative ascertainment of a closed 20-case chain, not a live nowcast.
`flexible_summary.json` idx 164 records the institutional date discrepancy (WHO's IHR EC report of
28 Aug says "no new cases detected since 16 July 2026" while ECDC and the repo series give 21 June;
16 July is the last patient's *discharge* date). It is carried in the lower tail of ρ_C, not in the
median. `effectiveness_summary.json` idx 9 records containment as `working`.

Component accounting is used because the CFR route is uninformative at n = 20:

`T_C = 20 + p_prob + U_C`, `T_D = 2 + p_prob + U_C·cfr_u`, `ρ_C = 20/T_C`, `ρ_D = 2/T_D`.

| Component | Value | Evidence | Source |
|---|---|---|---|
| **`p_prob`** — expected number of true BDBV case-and-death events among WHO's **1 probable case / 1 probable death** | **0.70**, 90% [0.30, 0.96] (unchanged) | WHO has carried Uganda at 20 confirmed + 1 probable case and 2 confirmed + 1 probable death (21 cases, 3 deaths, CFR 14.3%) in every weekly report from 30 May **through SR 15 (data to 23 Aug 2026)**, while the MoH dashboard and Africa CDC report only the confirmed 20/2. The repo records that **"all suspected cases in Uganda were reclassified following investigation, so only confirmed and probable cases are reported"** — which argues the probable survived investigation. Because the same person is one case *and* one death, one probable event is 1/21 of the case total but **1/3 of the death total** | `spread_summary.json` rows 5, 6; `context_summary.json` idx 17 |
| **`U_C`** — symptomatic BDBV infections never captured by any channel (undetected importations) | split-lognormal, median **2.25**, 90% [0.27, 7.05] **[CHANGE vs 9-01: 2.30 → 2.25]** | *For a small U_C:* all **831/836** contacts identified since outbreak start completed 21-day follow-up, 0 remaining; **594/604 alerts verified (98.3%)**; the dashboard's newest row (28 Jul) gives **3,525 persons tested** for a **cumulative positivity of 20/3,525 = 0.57%**, against Ituri's 17–18% at this anchor; 4 operational labs including mobile labs at Bwera and Arua with <24 h turnaround; >3,028 village health team members trained across 19 high-risk districts; Kaseya (7 Aug): Uganda averaged **>40 contacts listed per patient against ~14 in DRC**. The outbreak has now been closed **twice** — MoH 28 Jul and WHO 25 Aug after a full 42 clear days — with **79 days since the last confirmed case, 54 since the last discharge, 42 since the national declaration and 14 since WHO's**, and no re-introduction detected anywhere in Uganda. *For a non-zero U_C:* 7 points of entry carried **4,357 passengers/day into Uganda** pre-closure against only **2,105 inbound travellers** logged cumulatively; reported non-compliance with the border-market closure; case 2 was **treated for suspected malaria** before recognition; modelled syndromic screening lets **~73%** of infected travellers through; the last case was a **truck driver** on the DRC–Uganda corridor; minor count inconsistencies (831 vs 836 contacts; 5 vs 6 local cases) | `numerical_data_uganda_numerical_values.csv`; `effectiveness_summary.json` idx 9; `npi_summary.json` idx 14, 16, 54, 60; `spread_summary.json` rows 5, 72; `flexible_summary.json` idx 164; `.../cross_border__poe_passengers__static.csv`; `acceptance_summary.json` idx 10; `flexible_summary.json` idx 15, 21 |
| **`cfr_u`** — CFR among the never-captured pool | **0.15**, 90% [0.04, 0.35] (unchanged) | Enriched in survivors by construction: nationwide **enhanced mortality surveillance with swabbing of non-trauma deaths** ran throughout (184 non-trauma deaths / 40 samples by 27–29 May; **456 / 212 (46%)** by 7 Jun; continuing nationwide through 26 Jul), so a death in an otherwise-undetected case had roughly a coin-flip chance of being swabbed and would then have become confirmed | `npi_summary.json` idx 54 |

**Treatment of `p_prob`.** It enters as the *expected* number of true BDBV case-and-death events
among the single probable, i.e. classification uncertainty is averaged into the count. The strict
Bernoulli alternative is bimodal and gives ρ_D median 0.637 with 90% [0.473, **0.966**]; that upper
tail over-states how sharply a 2-death total can be pinned down, so the continuous treatment is
used and the Bernoulli variant is reported as a sensitivity (§7).

**Results:** **ρ_C = 0.874** (factor 1.14, 90% 1.05–1.39), **ρ_D = 0.665** (factor 1.50, 90%
1.25–2.06). Implied true totals ≈ **22.9 cases** and ≈ **3.0 deaths**; implied true CFR
**13.1%**, against the reported 10.0% and WHO's own including-probable **14.3%** — a tight
consistency check. ✔ With only 2 reported deaths the death estimand is coarse and must be read as
a rate, not a count.

`reporting_rate = 1.0` is **not** reported for Uganda despite excellent surveillance metrics,
because the porous informal border, the malaria-misdiagnosis channel, the weakness of syndromic
screening and the unresolved probable case all leave real residual undercount. The 90% upper bound
on ρ_C is 0.956, not 1.0. **No new Ugandan data of any kind entered the repo this week** — the MoH
dashboard is now 42 days stale — so the only movement is the slow accumulation of clean elapsed
time, which shrinks `U_C` marginally.

---

## 6. Why cases and deaths differ, and why the two countries differ

- **Within DRC**, deaths (factor **1.60**) remain better ascertained than cases (factor **2.42**)
  because a death is a discrete, visible event attached to an operating alert/SDB/post-mortem-swab
  pipeline, whereas a surviving mild or moderate case leaves no trace when **only 24–36% of the
  contacts that should exist are ever listed, only ~20% of cases are found through contact
  follow-up, only ~40% are ever linked to a transmission chain, and US CDC puts up to 80% of new
  cases outside known contacts**. That asymmetry is exactly why the delay-adjusted CFR (0.516) sits
  at the top of the 25–51% benchmark while the best-ascertained subgroup in the outbreak —
  health-care workers — runs at **28.8%**. **WHO states the ordering itself**: its Secretariat
  treats deaths as the more reliable growth indicator "given higher relative ascertainment of fatal
  outcomes". **The gap narrowed slightly this fortnight (2.38/1.55 → 2.42/1.60), because the
  deterioration this week was concentrated in the death channel, not the case channel.**
- **Within Uganda the ordering reverses**: cases (factor **1.14**) are better ascertained than
  deaths (factor **1.50**). This is not a broken death-surveillance system — it is small-number
  arithmetic on a documented classification gap. WHO's own count carries one probable death that
  the confirmed series excludes, and one event is **1/3 of a 3-death total but only 1/21 of a
  21-case total**. The undetected-importation channel loads almost entirely onto cases, because
  those importations skew towards recovery and any death among them faced a ~50% chance of being
  caught by nationwide non-trauma-death swabbing.
- **Between countries**, DRC's gap comes from loss of surveillance control in an insecure,
  displacement-affected epidemic that is now shifting its centre of gravity into North Kivu;
  Uganda's much smaller *case* gap comes only from undetected *importations* across a porous
  border, since everything that entered Ugandan surveillance was tracked to completion at >40
  contacts per patient. The near-equality of the two death factors (1.60 vs 1.50) is a coincidence
  of very different mechanisms.
- **[CHANGE vs 9-01] Net movement: the mirror image of last week.** Last week every internal signal
  improved and was cancelled by a worse and more authoritative external estimate. This week the
  external anchor is essentially unchanged (3.10 → **3.05**, with WHO's 3–4× now corroborated by a
  fresh Africa CDC **3×** three days before the anchor) while the internal picture deteriorated:
  * *Worsening:* Ituri swab-per-death-alert **71.4% → 58.6%**; SDB completion **84.4% → 71.4%**;
    **108 bodies unswabbed for community resistance in six days**, 42 of them on 1 September;
    the weekly community share of confirmed deaths **63.3% → 76.0%**; North Kivu laboratory
    positivity **9.1% → 18.1%**, doubling the two-province pooled rate from 14.8% to **17.6%** on
    flat volumes; a **re-seeded "cleared" health zone (Kayna)** and the epidemic's centre of
    gravity shifting into North Kivu, the province with the worst CFR (70.5%), over-saturated beds
    (115.0%) and documented burial and isolation resistance; **17–21 isolation refusals a day in
    Ituri**; South Kivu's alert stream absent on **three of six days**; and INSP's own new warning
    that its daily alert volume "requires a verification of the completeness and of the temporal
    scope of the reporting".
  * *Improving:* the incident death-to-case ratio fell for a fourth week to **0.469**; `CFR_adj`
    eased to **0.5162** on a *falling* crude CFR; contact follow-up stayed above 85% on every day
    of the week; contacts listed per case rose 14.15 → **14.39**; Ituri positivity **18.3% →
    17.3%** and Ituri bed occupancy 53.6% → **52.1%**; the processed series needed **no repairs**
    for the first time in three runs and closes arithmetically on all six days by two independent
    routes; Rwampara, an early epicentre, has publicly shifted from resistance to supporting the
    response.
  Unweighted mechanistic ρ_C 0.484 → **0.471**, ρ_D 0.668 → **0.646**; posterior ρ_C 0.420 →
  **0.413**, ρ_D 0.645 → **0.624**. **The case channel is roughly where it was; the death channel
  gave back last fortnight's gain and more.**

## 7. Sensitivity (from `2026-09-08_underreporting-full_model.py`)

One-at-a-time swings on the deterministic median arithmetic:

| Scenario | ρ_C | factor_C | ρ_D | factor_D |
|---|---|---|---|---|
| **BASE** | 0.478 | **2.09** | 0.646 | **1.55** |
| `c_true` 0.28 (benchmark floor) | 0.352 | 2.84 | 0.646 | 1.55 |
| `c_true` 0.50 (benchmark ceiling) | 0.629 | 1.59 | 0.646 | 1.55 |
| `CFR_adj` 0.5033 (3-day delay) | 0.491 | 2.04 | 0.646 | 1.55 |
| `CFR_adj` 0.5514 (10-day delay) | 0.448 | 2.23 | 0.646 | 1.55 |
| `f` 0.578 (outside-network share, low) | 0.498 | 2.01 | 0.674 | 1.48 |
| `f` 0.752 (outside-network share, high) | 0.458 | 2.18 | 0.619 | 1.61 |
| `ρ_out` 0.450 (swab floor) | 0.410 | 2.44 | 0.554 | 1.80 |
| `ρ_out` 0.770 (near-full alert swabbing) | 0.551 | 1.81 | 0.745 | 1.34 |
| `ρ_out` 0.586 (measured anchor-week swab/alert) | 0.470 | 2.13 | 0.635 | 1.57 |
| No pre-declaration block (`pre` = 1) | 0.488 | 2.05 | 0.663 | 1.51 |
| `resid` = 1 (no residual reporting loss) | 0.521 | 1.92 | 0.704 | 1.42 |
| **External likelihood dropped entirely (MC medians)** | **0.471** | **2.12** | **0.646** | **1.55** |

Uganda, on its dominant lever (deterministic, `U_C` = 2.25, `cfr_u` = 0.15):

| `p_prob` | ρ_C | factor_C | ρ_D | factor_D |
|---|---|---|---|---|
| 0.30 | 0.887 | 1.13 | 0.758 | 1.32 |
| 0.70 (base) | 0.871 | 1.15 | 0.658 | 1.52 |
| 0.96 | 0.862 | 1.16 | 0.607 | 1.65 |
| *Bernoulli variant (MC)* | *0.876* | *1.14* | *0.637 (90% 0.473–0.966)* | *1.57* |

(The base rows are median-arithmetic values; the CSV carries the MC posterior medians, which differ
slightly because the median of a product is not the product of medians.)

## 8. Main uncertainties

1. **The external 3–4× estimate remains the dominant lever on ρ_C, and the posterior still does not
   fully adopt it.** Dropping the external likelihood entirely puts ρ_C at ~0.471 (factor **2.12**)
   instead of 0.413 (factor **2.42**) — the largest single-input swing in the run. Taken at face
   value, WHO's 3–4× would imply 19,800–26,400 true cases, above the top of my 90% interval. The
   posterior sits between the internal route and the external statement for three stated reasons:
   (i) the WHO figure rests on indicators to **12 August**, 24 days before the anchor; (ii) "the
   true size of the epidemic" is not defined and may include asymptomatic/paucisymptomatic
   infection, which this estimand excludes — on typical ebolavirus subclinical fractions a 3–4×
   *infection* factor maps to roughly 2.5–3.4× on symptomatic cases; (iii) no method, denominator or
   credible interval is published with any of the three statements. Reaching the external median
   through the internal identity would require a true CFR of ~26–27%, below the health-worker
   anchor (28.8%) and at the bottom of the 25–51% BDBV benchmark. The new AP/ABC statement of 2
   September (Africa CDC, 3×) is the freshest and sits at the *bottom* of WHO's range, which is why
   the external prior moved down very slightly rather than up.
2. **`c_true` for BDBV in 2026 DRC** remains the biggest *internal* lever on ρ_C: moving it from
   0.38 to 0.28 or 0.50 moves the case factor from 2.09 to **2.84** or **1.59**. The 25–51%
   benchmark is a CFR *among ascertained cases* in earlier, better-ascertained outbreaks, so using
   it as the true CFR biases ρ_C upward; this outbreak's far worse care access biases the true CFR
   upward, which cuts the other way. The health-worker anchor has **not been refreshed since 26–28
   August** and its resolved-case breakdown has been stale since 5 August; health workers get the
   earliest and best care, so it is a **lower bound** on the population true CFR.
3. **The falling incident death-to-case ratio is ambiguous and is now a four-week trend.** 0.561 →
   0.557 → 0.510 → **0.469**. If it reflects better case ascertainment, ρ_C should be rising and my
   case factor is too pessimistic. If it reflects a genuinely falling true CFR (Ervebo vaccination
   launched, MEURI/EBO-PEP/PARTNERS trials running, >1,300 beds, free-of-charge care), then
   `c_true` is too high and ρ_C is too *optimistic*. The two readings pull in opposite directions
   and the data cannot separate them; the ambiguity is carried in `c_true`'s width, not in a shifted
   median.
4. **`ρ_out` for DRC deaths** is still the weakest-evidenced input and the dominant lever on ρ_D
   (0.450 → 0.770 moves the death factor 1.80 → 1.34). The routes disagree by ~12 points — direct
   swab ratio 0.586, cumulative-weighted 0.606, consistency inversion 0.703, Mongbwalu floor 0.559 —
   and the swab ratios have *all-cause* death alerts in the denominator, so they bound rather than
   measure the quantity. Escape without any alert — clandestine burial, a body removed by the family
   before the team arrives, the Pawa body released at a checkpoint — is repeatedly described and
   never quantified. Dalziel 2018 puts the plateau of this channel at 0.6–0.85 for a maturing
   response; DRC's has moved *away* from that plateau this week.
5. **The community-death share and the swab rate moved together in the wrong direction.** Both
   deteriorated in the same week (76.0% community, 58.6% swabbed), which is internally coherent —
   more deaths outside care and fewer of them sampled — but it is only one week of data on a
   cumulative estimand, and the daily series is extremely noisy (43/14 on 31 Aug against 17/6 on
   3 Sep). If the week proves to be an excursion rather than a level shift, ρ_D is understated here
   by roughly a point. Held in `f`'s and `ρ_out`'s intervals rather than in a larger median move.
6. **Community resistance to post-mortem sampling has become countable, and it is large.** 42
   bodies unswabbed on 1 September and 30 on the anchor day, 108 over six days in Ituri alone,
   against 577 death alerts — i.e. **19% of all Ituri death alerts in the week were refused
   sampling outright**, before any consideration of deaths that never generated an alert. This is
   the first week the repo carries an explicit count. If it persists, ρ_out falls further and the
   death factor rises above 1.7.
7. **The epidemic's centre of gravity is moving into worse-ascertained ground.** North Kivu now
   supplies roughly a third of new cases, has crude CFR ~70%, laboratory positivity that doubled in
   a week, bed occupancy above 100% every day since 26 August with patients in non-standardised
   structures, and a re-seeded "cleared" health zone. Ascertainment estimates fitted to a
   Ituri-dominated epidemic will understate the undercount if that shift continues.
8. **The outbreak's start date is contested in two directions.** WHO's February 2026 framing
   (genomic; US CDC back-inferred 19 February) and the medRxiv 19 April back-calculation cannot both
   be right, and neither gives a pre-declaration case count. My few-per-cent sizing rests on
   phylodynamic back-extrapolation from in-repo tMRCA and doubling-time estimates. If a substantial
   ancestral pre-declaration epidemic is later confirmed, both DRC rates fall further.
9. **The two contact-tracing denominators remain only partly reconciled.** WHO's institutional
   13-listed-contacts-per-case matches the repo-derived 14.39, and US CDC's "up to 80% of new cases
   outside known contacts" (2 Sep) matches WHO's ~20%-found-through-contacts. But AP still says 16%
   of expected and Al Jazeera still says >85%, on the other denominator, and Africa CDC's
   40–60-per-case expectation is an operational target rather than a measured exposure
   distribution. The stream is used directionally only.
10. **Pillar reporting is deteriorating on the streams that matter most, and INSP now says so.**
    South Kivu's alert stream was absent on three of the six anchor days; Bas-Uélé's point-of-entry
    reporting vanished entirely on 4 September; North Kivu's IPC reporting covered 46% of its health
    zones; the daily alert volume swings ±50% and INSP itself has flagged the completeness and
    temporal scope of its own reporting as needing verification. `resid` = 0.918 is a judgement
    about how much of the true national total those gaps hide, not a measurement.
11. **Uganda is a closed chain assessed from an aging record.** The MoH dashboard has not been
    updated in 42 days, WHO SR 15 (23 Aug) is the newest Uganda evidence in repo, and the
    institutional disagreement over the last-case date (21 June vs 16 July) is unresolved. The
    estimate rests almost entirely on `p_prob` and `U_C`, neither of which can be checked against
    any new observation; with only 2 reported deaths the death row is a rate, not a count.
