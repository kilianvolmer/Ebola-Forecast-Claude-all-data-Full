# Underreporting (ascertainment) nowcast — 2026 Bundibugyo virus disease outbreak

**forecast_date:** 2026-09-15 (run context)
**Output CSV:** `forecasts/underreporting/2026-09-15_full.csv` (12 rows = 2 countries × 2 metrics × 3 quantities)
**Scripts:**
`reasoning/2026-09-15_underreporting-full_cfr-deconvolution.py`,
`reasoning/2026-09-15_underreporting-full_model.py`,
`reasoning/2026-09-15_underreporting-full_selfcheck.py`
(intermediate: `reasoning/2026-09-15_underreporting-full_cfr.json`)
**Prior run consulted as a prior, not copied:** `reasoning/2026-09-08_underreporting-full.md`.
Changes against it are flagged **[CHANGE vs 9-08]**.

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
| DRC | cases | 0.420 | 0.374–0.469 | 0.316–0.550 | **2.38** (90% 1.82–3.16) |
| DRC | deaths | 0.631 | 0.587–0.677 | 0.523–0.743 | **1.58** (90% 1.35–1.91) |
| Uganda | cases | 0.877 | 0.828–0.927 | 0.727–0.957 | **1.14** (90% 1.04–1.38) |
| Uganda | deaths | 0.657 | 0.592–0.711 | 0.467–0.798 | **1.52** (90% 1.25–2.14) |

Movement against 9-08: DRC cases 2.42 → **2.38** (better), DRC deaths 1.60 → **1.58** (better),
Uganda cases 1.14 → **1.14**, Uganda deaths 1.50 → **1.52** (marginally worse). The DRC death
channel **partly recovered last week's sharp loss**: Ituri's post-mortem swab rate per death
alert rose 58.6% → **66.9%**, safe-and-dignified-burial completion 71.4% → **80.6%**, explicit
refusal-driven unswabbed bodies fell from 108 in six days to about 23, and North Kivu's own
burial pillar — reported daily for the first full week — swabbed **287 of 296 bodies (97.0%)**.
Against that: national alert verification fell to a pooled **81.7%** (from ~89%), the outbreak
reached a **seventh province, Sud Ubangi, ~1,200 km down the Congo River**, which transmits no
surveillance data at all, and the US CDC published the first explicit benchmark scoring of this
response. §6 sets this out.

---

## 1. Countries in and out

| Country | Status in repo | In estimate? | Why |
|---|---|---|---|
| **DR Congo** | `status: active`, last confirmed case **2026-09-12**, **seven** provinces (Ituri, North Kivu, Haut-Uélé, Tshopo, South Kivu, Bas-Uélé and, from 10 Sep, **Sud Ubangi**), **62 of 167 health zones (37.1%)** after **Bulu (Sud Ubangi, 10 Sep)** | **Yes** | Sustained, still-expanding community transmission; 87 new confirmations on the anchor day alone, with transmission described by INSP as sustained in Ituri, North Kivu and Haut-Uélé. WHO (AP/Al Jazeera, 11 Sep) says the outbreak "remains out of control and is on track to surpass the 2014-2016 West Africa epidemic"; the Congolese government, after a technical evaluation on 10 Sep, says the peak was passed in the third week of August. Both are in repo and both are recorded; §4b explains how the disagreement is handled |
| **Uganda** | `status: ended` — MoH declared the outbreak **over on 28 July 2026**; WHO declared it over on **25 August 2026** after 42 clear days. **WHO external situation report 17, data as of 6 Sep 2026, lists the status as ended** with no new confirmed case or death in the last seven days; 20 confirmed (15 imported + 5 local), last confirmed case **2026-06-21**, 0 active contacts, 0 admissions | **Yes, with a status caveat** | Not a single imported case: a documented **local secondary chain** of 5 cases including health workers and the index case's driver. Transmission is no longer ongoing, so this is a **terminal (final) cumulative** ascertainment estimate for a closed chain, not a live one. Retained because the brief names cross-border Uganda and because the final undercount is a well-defined quantity. **83 days have now elapsed since the last confirmed case, 58 since the last discharge, 49 since the MoH declaration and 22 since WHO's**, with no re-introduction detected |
| France | `status: ended` — 1 imported case (an ALIMA intensivist), recovered and discharged 4 Jul; treated as over since mid-August | **No** | Single imported/recovered case — excluded per the brief |
| Germany | 1 **medevac** (US humanitarian worker, Frankfurt high-isolation unit); no first- or last-case date recorded, and the country does not appear in WHO's country summary table | **No** | Single medevac-only case — excluded per the brief |
| Rwanda | Named only as a **transit country** in the reconstructed itinerary of the Sud Ubangi index case (South Kivu → Rwanda → Uganda → Ituri → Kisangani → Lisala → Sud Ubangi) | **No** | No case ever reported in Rwanda; transit only |

Sources: `data/spread-summaries/spread_summary.json` rows 0, 5, 41, 58, 77, 78;
`data/web_research/flexible_summary.json` idx 149, 164;
`data/web_research/effectiveness_summary.json` idx 57;
`data/processed/uganda/numerical_data_uganda_metadata.json`.

## 2. Anchors and reported counts (all in-repo)

| Country | `anchor_date` | Confirmed cases | Confirmed deaths | Recovered | Source |
|---|---|---|---|---|---|
| DRC | **2026-09-12** | **7,200** | **3,475** | 1,671 (as of 10 Sep) | `data/processed/DRC_numerical_data_daily.csv` last row + `..._metadata.json` `insp_fallback` recording **INSP SitRep N°121** (`insp.cd/sitrep-n121-mvebdb-12-09-2026/`, PDF `SitRep_MVEBDB_121_12_09_2026.pdf`), narrated in `spread_summary.json` row 0 |
| Uganda | **2026-09-06** | **20** | **2** | 18 | **WHO external situation report 17, data as of 6 Sep 2026** (`spread_summary.json` row 5): status *ended*, 20 confirmed + 1 probable case, 2 confirmed + 1 probable death (21 cases, 3 deaths, CFR 14.3%) |

Per-country anchors, because the two national reporting streams have different as-of dates (DRC
3 days behind `forecast_date`; Uganda's stream is closed).

**[CHANGE vs 9-08] Uganda's anchor moves 2026-07-28 → 2026-09-06.** The counts are *identical*
(20 / 2) in the MoH dashboard's 28 July snapshot, in every Africa CDC brief since, and in WHO SR
15 and SR 17, so nothing in the estimate depends on the choice. But for a *present-state* nowcast
the correct reference is the as-of date of the latest reliable reporting, and that is now WHO SR
17's 6 September, which explicitly re-states the totals as current and unchanged. The MoH
dashboard (`numerical_data_uganda_metadata.json`, `dashboard_as_of_date: 2026-07-28`, "Updated 49
days ago") remains the source of the process indicators used in §5 — 3,525 persons tested, 831 of
836 contacts completed, 594 of 604 alerts verified — which are observations made on 28 July, not
counts at the anchor.

Derived at the DRC anchor: crude confirmed CFR = 3475/7200 = **0.4826**; resolved-case CFR =
3475/(3475+1671) = **0.6753**; share of confirmed cases with a known outcome = 5146/7200 =
**0.7147** (2,054 cases, 28.5%, still have no recorded outcome).

### 2a. Data quality of the refreshed DRC series

The processed CSV required **no column repairs** for a second run. The deconvolution script reads
`data/processed/DRC_numerical_data_daily.csv` directly and asserts monotonicity of both cumulative
curves and deaths ≤ cases; **113 anchor rows pass**. The single dropped row is **2026-08-05**,
whose case and death cells are blank. One new parser artefact: the SitRep N°121 grid value for
`national_cumulative_recovered_cases` was captured as the truncated **"7"** in
`insp_fallback.values`, which the upstream parser correctly rejected, so recovered is blank on
2026-09-11 and 2026-09-12 and the newest usable figure is **1,671 at 2026-09-10**. The
resolved-case CFR above therefore lags the anchor by two days and is used only as an upper sanity
bound on `CFR_adj`, never as an input.

**Anchor-week validation (six independent arithmetic closures).** INSP's narration in
`spread_summary.json` row 0 gives, for each reporting day, the community swab-confirmed and
intra-CTE deaths. Each day's cumulative death total closes exactly:

| Day | SitRep | community + intra-CTE | = day's deaths | cumulative |
|---|---|---|---|---|
| 7 Sep | N°116 | 31 + 10 | 41 | 3,226 + 41 = **3,267** ✔ |
| 8 Sep | N°117 | 19 + 24 | 43 | 3,267 + 43 = **3,310** ✔ |
| 9 Sep | N°118 | 29 + 10 | 39 | 3,310 + 39 = **3,349** ✔ |
| 10 Sep | N°119 | 31 + 18 | 49 | 3,349 + 49 = **3,398** ✔ |
| 11 Sep | N°120 | 32 + 7 | 39 | 3,398 + 39 = **3,437** ✔ |
| 12 Sep | N°121 | 28 + 10 | 38 | 3,437 + 38 = **3,475** ✔ |

Cases close the same way (e.g. 7,113 + 87 = 7,200 on the anchor day; the day's new confirmations
were Ituri 44, North Kivu 37, Haut-Uélé 3, Tshopo 3). The anchor sits **52 days clear** of the 22
July harmonisation batch, and no comparable batch has appeared since. The one day of the anchor
week with **no** published community/intra-CTE split is **6 September** (51 deaths, known only
from WHO SR 17's cumulative 3,226); §4a assigns it the week's own pooled share.

**Reconciliation on matching dates (WHO / INSP over aggregators).**
* **Cumulative totals.** `other_findings_summary.json` idx 47 records a three-way spread for the
  same week: the Congolese government's 7,022/3,398 as of 10 Sep, WHO's 6,757/3,267 as of 7 Sep,
  and a European-agency 7,200/3,475 as of 12 Sep, with wire copy routinely presenting older
  figures as current. The figures are **not contradictory once their as-of dates are respected** —
  they are the same INSP series read at different lags. The estimate uses **INSP's own
  as-of-12-September figures**, which is also what the processed series carries.
* **Contact follow-up on 12 Sep.** INSP's own report is internally inconsistent: the cover page
  and key messages give **88.0%**, the surveillance section **91.3% (24,476 of 26,816)**. The
  **denominator-bearing surveillance-section figure is used**, and the inconsistency is carried in
  `resid`.
* **Community-death share.** WHO SR 17 gives **75.0%** for 31 Aug–6 Sep (up from 63.3% for 24–30
  Aug and 56.6% for 17–23 Aug), the highest weekly proportion of the outbreak; INSP's daily splits
  give **68.3%** for 7–12 Sep. Both are used, WHO for the preceding week and INSP for the anchor
  week, and they agree in level and direction where they overlap.
* **Trajectory.** `other_findings_summary.json` idx 51 records the government's "under control,
  peak passed" assessment (10–13 Sep) directly against WHO's "out of control" (11 Sep). Neither is
  an ascertainment statement; both are recorded and **neither is used as an input** (§4b).

## 3. Method

**(a) CFR deconvolution / severity-based ascertainment**, as implemented in the Epiverse-TRACE
`cfr` R package (`cfr::cfr_static`, `cfr::estimate_ascertainment`). **Re-verified this run**
(<https://epiverse-trace.github.io/cfr/reference/estimate_ascertainment.html>, whose Details
section states: *"The resulting ascertainment estimate is calculated as the ratio of the baseline
severity estimate, which is assumed to be the 'true' disease severity, and the delay-adjusted
severity estimate"* — i.e. ascertainment = CFR_baseline / CFR_adj), using the delay correction of
**Nishiura H, Klinkenberg D, Roberts M, Heesterbeek JAP, "Early Epidemiological Assessment of the
Virulence of Emerging Infectious Diseases: A Case Study of an Influenza Pandemic", PLoS ONE
2009;4(8):e6852**:

  `u_T = Σ_i c_i F(T−i) / Σ_i c_i`,  `CFR_adj = D_T /(C_T · u_T)`, F = CDF of the report-to-death delay.

That standard inversion implicitly assumes deaths are perfectly ascertained; here it is generalised
through the coherence identity, which keeps the two metrics tied together instead of set
independently:
`c_true = D_true/C_true = CFR_adj · ρ_C/ρ_D`  ⇒  **`ρ_C = (c_true / CFR_adj) · ρ_D`**.

**(b) Capture–recapture and burial-swab benchmarks** (external, cited; used as plausibility checks
and as priors on mechanism, never as inputs). **All three re-verified against source this run:**
- **Gignoux E, Idowu R, Bawo L, Hurum L, Sprecher A, Bastard M, et al. "Use of capture–recapture to
  estimate underreporting of Ebola virus disease." Emerg Infect Dis 2015;21(12):2265–7.
  doi:10.3201/eid2112.150756** (Montserrado County, Liberia, 1 Jun–14 Aug 2014): two-source Chapman
  CRC on **227 MoHSW records + 99 ETU records with 25 in both → 876 (95% CI 608–1,143)**, a
  **~2.9× undercount on the merged lists** ("at least 3-fold higher than reported"); matching-error
  sensitivity 734–1,085. <https://pmc.ncbi.nlm.nih.gov/articles/PMC4672419/>
- **Rothstein JD, et al. Emerg Infect Dis 2021;27(12)** (unilist CRC with zero-truncated geometric
  distributions, Beni Health Zone, DRC, 31 Jul 2018 – 26 Apr 2020): contact-tracing sensitivity
  **99% (95% CI 99–99%)** for case-patients with *any* contacts but **49% (43–55%)** for
  case-patients with *infected* contacts (227 undetected, 95% CI 171–241); wave 1 only 24%.
  The investigation phase works; the follow-up phase is where cases are lost.
  <https://wwwnc.cdc.gov/eid/article/27/12/20-4958_article>
- **Dalziel BD, Lau MSY, Tiffany A, McClelland A, Zelner J, Bliss JR, Grenfell BT. "Unreported cases
  in the 2014-2016 Ebola epidemic: Spatiotemporal variation, and implications for estimating
  transmission." PLoS Negl Trop Dis 2018;12(1):e0006161** — the closest published analogue to the
  DRC death channel because it uses **exactly the same measurement**: **6,491 Safe and Dignified
  Burial records** over 25 weeks (17 Oct 2014 – 3 Apr 2015), Sierra Leone, with laboratory results
  for 4,020 (61.9%) and 386 positive (9.6%). Estimated reporting rates on 20 Oct 2014 were
  **0.68 (CrI 0.45–0.73) Western Area Urban, 0.55 Western Area Rural, 0.33 Bo, 0.27 Bombali**,
  rising to **≥0.83 in every district by 30 Mar 2015**, with districts outside the capital staying
  low much longer. This fixes both the **level** of a functioning SDB-swab channel and its
  **trajectory**. DRC is ~4 months in.
  <https://journals.plos.org/plosntds/article?id=10.1371/journal.pntd.0006161>
- The outbreak's **own** in-repo record review (Mongbwalu, §4a).

**(c) Delay distribution.** Gamma, means 3–10 d (sd scaled), because the DRC series is dated by
**confirmation/report**, not symptom onset, so confirmation-to-death is shorter than onset-to-death.
In-repo anchor: WHO reports a **median eight days from symptom onset to death, with almost half of
deaths within the first week of illness** (`context_summary.json` idx 141). A 5-day central
confirmation-to-death mean is well supported.

**(d) True-CFR benchmark (labelled).** **BDBV historical CFR 25%–51%** — Boatemaa, Osei & Forkuo,
PRISMA-ScR scoping review of 100 studies (4,379 records screened), *BMC Infect Dis*, 9 Jul 2026,
recorded in `data/web_research/flexible_summary.json` idx 24; corroborated there by
**US CDC MMWR, 11 Jun 2026 (25%–50% in the 2007 and 2012 BDBV outbreaks)** and, **[NEW this run]**,
by **US CDC MMWR, 10 Sep 2026, which quotes 32%–55% for previous BDBV outbreaks**
(`flexible_summary.json` idx 191). The three ranges bracket 25–55%; the 25–51% range is carried as
the primary labelled benchmark and the CDC 32–55% is the reason the upper tail of `c_true` is not
trimmed.

**(e) Confirmed-versus-total benchmark (context only, labelled).** **ECDC CDTR week 33
(14 Aug 2026)** records the 2018–2020 North Kivu/Ituri outbreak as **3,470 cases = 3,317 confirmed
+ 153 probable**, i.e. confirmed/total = **0.956** in a far better-ascertained Ebola response
(`flexible_summary.json` idx 103). Not added as a separate term — epi-linked unswabbed deaths are
already inside `ρ_out` — but it fixes the scale.

**(f) Monte Carlo.** 800,000 joint draws over all inputs (seed 20260915). The external
stated-detection estimates enter as an **importance-weighting likelihood** on the case factor
1/ρ_C so that ρ_C and ρ_D stay jointly coherent through the identity (effective sample size
578,367 of 800,000). Uganda uses a component-accounting route instead (§5) because the CFR route is
uninformative at n = 20 (2 deaths in 20 cases gives an exact binomial 95% CI of 1.2%–31.7%,
spanning the whole benchmark).

**(g) Prior elicitation.** Priors are elicited as (median, 5th, 95th) with **asymmetric** intervals,
sampled as a **two-piece ("split") normal** on the logit/log scale so the median and *both* stated
bounds are reproduced exactly.

Not used as inputs, recorded only as context: the WHO stochastic SEIRD study (Chamla et al.,
*Lancet Infect Dis*, 25 Jun 2026), the US CDC branching-process MMWR scenarios (11 Jun 2026), the
live epiforecasts `BVDOutbreakSize` Bayesian ascertainment nowcast (`flexible_summary.json` idx 29)
and the Nyman open-source nowcasting preprint (idx 195–196) — methodological comparators only; no
figure was taken from them, per the "no web figures for the current outbreak" rule.

---

## 4. DRC — signal by signal

### 4a. Deaths (ρ_D)

Mechanistic decomposition `ρ_D = [(1−f)·ρ_etc + f·ρ_out] · resid · pre_D`, where `f` is the true
share of deaths occurring **outside** the designated ETC/transit network.

| Signal | Value at/near the anchor | Source | Direction / magnitude |
|---|---|---|---|
| **Outside-network death share `f`** | INSP national community/intra-CTE split of confirmed deaths, day by day for the anchor week: 31/10 (7 Sep), 19/24 (8), 29/10 (9), 31/18 (10), 32/7 (11), 28/10 (12) — **pooled 170/249 = 68.3%**, against 76.0% (31 Aug–5 Sep), 63.3% (24–30 Aug) and 56.6% (17–23 Aug). **WHO SR 17 corroborates the preceding week at 75.0%** and notes weekly deaths rose 2.2% driven **entirely** by community deaths (+21.1%) while treatment-facility deaths fell 30.3%. Carrying the cumulative share forward — last run's g = 0.5937 at 3,175 deaths, plus 170 community deaths of 7–12 Sep, plus the 51 unsplit deaths of 6 Sep at the week's own 68.3% — gives **`g` = 2,089.8/3,475 = 0.6014**. WHO's own six-week average to 16 Aug was ~162 community and 98 facility deaths per week ≈ **60%**, which matches `g` almost exactly. WHO's definition matters: a "community death" is any death **outside a designated Ebola treatment facility, including in another non-Ebola health facility** | `context_summary.json` idx 141; `spread_summary.json` row 0; `effectiveness_summary.json` idx 12 | **0.670**, 90% [0.585, 0.755] **[CHANGE vs 9-08: 0.665 → 0.670]**. The observed share is a *lower* bound on the true `f` (because ρ_out < ρ_etc, missed deaths are disproportionately outside), so the median sits above `g`. **Counter-mechanism, new and material:** INSP reports that **49% of North Kivu's hospitalised patients were cared for outside Ebola treatment centres on both 11 and 12 September** (occupancy 139.0% and 150.0%; 40% on 7 Sep at 115.5%). Under WHO's definition their deaths score as "community" deaths — but they are deaths of **known, admitted patients**, counted, not missed. Part of the rise in the observed share is therefore a care-location artefact, which is why `f` moves only +0.005 |
| **In-network death capture `ρ_etc`** | Deaths inside the network are counted patient by patient and bed occupancy, admissions and exits are reconciled daily. 12 Sep: 923 patients nationally; Ituri 476/1,015 beds (46.9%), **North Kivu 342/220 = 150.0% with no bed at all at Butembo or Katwa**, Haut-Uélé 69/134 (51.5%), Tshopo 12/31, South Kivu 17/25, Bas-Uélé 7 (one confirmed case nursed at Ganga general referral hospital). Residual loss: a confirmed case absconded at Masereka (8–9 Sep), a Tshopo escapee **remained at home** on 10–11 Sep, one of two Bas-Uélé exits on 12 Sep was an abscondment | `npi_summary.json` idx 11; `context_summary.json` idx 157, 177, 230; `acceptance_summary.json` idx 74 | **0.955**, 90% [0.893, 0.990] (median unchanged; lower tail a whisker wider for the abscondments). Ituri occupancy improved further (52.1% → 46.9%) on a larger bed base (978 → 1,015). Note the mechanism: spill-over out of the CTE network **raises `f`**, it does not lower `ρ_etc`; only abscondment does |
| **`ρ_out`** — direct route, Ituri **[KEY CHANGE]** | Ituri **post-mortem swabs per death alert**, 7–12 Sep: 67/92, 51/75, 65/96, 54/95, 56/82, 63/92 — **pooled 356/532 = 66.9%**, against 338/577 = 58.6% the week before. **SDB completion 429/532 = 80.6%**, up from 71.4%. Explicit refusal- or stockout-driven unswabbed bodies fell from **108 in six days to about 23** (14 at Fataki/Mandima on 10 Sep "for lack of inputs and of teams", 9 swab failures on 12 Sep) | `npi_summary.json` idx 4 | **An 8.3-point recovery on a comparable six-day denominator**, reversing most of last week's 12.8-point fall. Alert volume was flat (89/day vs 96/day), so this is a genuine capture gain. Note the **change of failure mode**: the binding constraint at Fataki and Mandima is now missing burial kits and teams, not community refusal |
| **`ρ_out`** — direct route, North Kivu **[NEW]** | North Kivu's burial pillar is reported with alert denominators for the **first full week**: 51/51, 42/42, 40/40, 51/54, 44/48, 59/61 — **pooled 287/296 = 97.0% swabbed**, 283/296 = 95.6% buried safely, the only failures at Kalunguta and Vuhovi. Haut-Uélé, Bas-Uélé and Tshopo each report 100% swabbing of the handful of alerts they record | `npi_summary.json` idx 70, 112, 119, 143 | **Upward, but with a large caveat.** The denominators include 19–24 carried-over files per day and on some days swabs exceed the day's alerts, so they are not strictly comparable to Ituri's. More importantly this measures capture **given an alert** in the province where the alert stage is weakest (next row) |
| **`ρ_out`** — the never-alerted stage **[NEW, and the reason the median moves only +0.02]** | Three in-repo measurements now bound the stage that no swab-per-alert ratio can see. (i) **US CDC MMWR, 10 Sep 2026** (indicators as of 21 Aug): only **49% of affected health zones had at least one safe burial team**, and **laboratory testing was completed for 72% of validated alerts against a target of >90%**. (ii) INSP records North Kivu notifying only **1,217 of 2,250 expected community alerts over 8–12 September (54.1%)** — 44.0%, 46.6%, 87.5%, 53.5%, **38.6%** — with the province's community-engagement actors **unpaid for more than three months** and "refusals, resistance and sometimes violent community incidents multiplying". (iii) Radio Okapi and Congo Quotidien (14 Sep) report **several community deaths every day in Bule health zone (Djugu, Ituri)** where teams "struggle to secure the bodies, take the required samples and organise dignified and safe burials" and have been **attacked** | `flexible_summary.json` idx 190; `npi_summary.json` idx 74; `context_summary.json` idx 100, 134, 226; `acceptance_summary.json` idx 71 | **Strongly downward, and it is the counterweight to the swab-rate recovery.** A death-alert ratio of 97% in a province notifying 54% of its expected community alerts is capture of the *reported* half. The CDC's 49%-of-zones-with-a-burial-team figure says the swab ratios are measured on the best-covered part of the geography, which now spans seven provinces |
| **`ρ_out`** — cumulative weighting | The estimand is **cumulative**. **999 of the 3,475 deaths (28.8%)** accrued on or before 20 Jul under a worse regime (~0.54), 1,326 (38.2%) 21 Jul–15 Aug (~0.63), 625 (18.0%) 16–30 Aug (~0.67), 225 (6.5%) 31 Aug–5 Sep (0.586 measured) and 300 (8.6%) in the anchor week (~0.72) ⇒ `0.2875×0.54 + 0.3816×0.63 + 0.1799×0.67 + 0.0647×0.586 + 0.0863×0.72 = 0.616` | repo series; `npi_summary.json` idx 4, 70 | Up 1.0 point (0.606 → 0.616): the good new week is only 8.6% of cumulative deaths |
| **`ρ_out`** — cumulative internal-consistency route | Inverting `g = f·ρ_out /[f·ρ_out+(1−f)·ρ_etc]` on the **cumulative** observed share `g = 0.6014` at f = 0.670: `ρ_out/ρ_etc = [g/(1−g)]·[(1−f)/f] = 1.5088 × 0.4925 = 0.7431`, so with ρ_etc = 0.955, **ρ_out ≈ 0.710** | `context_summary.json` idx 141 + repo series | Independent of the swab ratios; still the highest of the routes |
| **`ρ_out`** — floor | Mongbwalu retrospective review, 1 Apr–14 May 2026: 256 records, **57 hospital deaths**; five health-area nurses surfaced **45 further community deaths never notified** ⇒ notification rate 57/102 = **0.559** at outbreak onset. **External benchmark:** Dalziel 2018 puts the same SDB-swab channel at 0.27–0.68 early and ≥0.83 by ~6 months | `context_summary.json` idx 13 | **Median 0.625, 90% [0.470, 0.785]** **[CHANGE vs 9-08: 0.605 → 0.625]**. The median sits just above the cumulative-weighted route (0.616), below the inversion (0.710), well below the two-province pooled swab ratio (0.777) and above the Mongbwalu floor (0.559). The move is **+0.020 against a +0.083 move in the headline Ituri ratio**, because the estimand is cumulative, because the newly quantified never-alerted stage pulls hard the other way, and because one week is noisy |
| **Residual national reporting loss `resid`** | National alert verification, 7–12 Sep: 1,240/1,508 (82.2%), **1,389/2,140 (64.9%)**, 1,666/1,941 (85.8%), 1,846/2,254 (81.9%), 1,658/1,923 (86.2%), 1,801/1,978 (91.1%) — **pooled 9,600/11,744 = 81.7%**, against roughly 89% the week before; 8 September is the **worst single verification day of the outbreak**. The newly affected **seventh province, Sud Ubangi, transmits no alert indicators at all** on 10, 11 and 12 September; **South Kivu** is absent from the alert table on 10 Sep and from the contact breakdown on 7–10 Sep; Buta's health-facility closure has interrupted priority activities in **Bas-Uélé**; **Haut-Uélé's** contact follow-up fell to 70.7% on 12 Sep explicitly "caused by low completeness", its providers unpaid for more than two months and its risk-communication stocks exhausted; INSP's own 12 Sep report gives two different contact-follow-up rates on its cover page and in its surveillance section; INSP's standing footnote since 25 May: **"deaths among confirmed cases are underestimated because diagnostic confirmation is late"** | `npi_summary.json` idx 0; `context_summary.json` idx 18, 194, 219, 220, 221, 225, 227, 228 | **0.910**, 90% [0.830, 0.976] **[CHANGE vs 9-08: 0.918 → 0.910]** — the clearest deterioration of the week. A whole new province is invisible to the alert stream, and national verification fell ~7 points |
| **`pre_D` — pre-declaration block** | Two in-repo-cited analyses disagree. (i) WHO (10 Aug) dates the start to **February 2026** on genomic sequencing, early cases misattributed to malaria and typhoid; INRB BEAST **tMRCA 8 Mar 2026 (95% HPD 1 Feb – 5 Apr)**, doubling time 11.7 d; US CDC back-inferred a spillover date of 19 Feb. (ii) A medRxiv back-calculation (Verheyden & Mudogo, 12 Aug 2026) places transmission onset at **19 April 2026 (95% HDI 9–27 Apr)** with only **4–13 circulating cases at the 5 May alert and ~20–38 by the 15 May declaration** | `other_findings_summary.json` idx 22; `flexible_summary.json` idx 0, 1, 4, 87 | **0.976**, 90% [0.944, 0.994] **[CHANGE vs 9-08: 0.975 → 0.976]** — mechanically a little smaller each week, because exponential growth back-loads cumulative incidence |

**Sizing `pre_D` / `pre_C` honestly.** From tMRCA 8 Mar to the 15 May declaration is 68 days = 5.81
doublings at 11.7 d; from tMRCA to the 12 Sep anchor is 188 days = 16.07 doublings, so pure
phylodynamic back-extrapolation puts the pre-declaration block at `2^5.81 / 2^16.07 ≈ 0.08%` of the
total (0.12% a week ago). In-repo evidence pushes it up (Mongbwalu's 45 unnotified community deaths
for 1 Apr–14 May, against 4 confirmed deaths *nationally* on 14 May) and the back-calculation pushes
it down. Net: a **few per cent**, larger for deaths than for cases ⇒ `pre_D` 0.976, `pre_C` 0.981.
Removing the block entirely moves the death factor 1.53 → 1.50 and the case factor 2.07 → 2.04
(§7), so it remains a real but second-order lever.

**Arithmetic at the medians:** `(1−0.670)·0.955 + 0.670·0.625 = 0.3152 + 0.4188 = 0.7339`;
`× 0.910 = 0.6678`; `× 0.976 = 0.6518`. Monte Carlo median (unweighted) **0.6516**; after the joint
external weighting (which correlates ρ_D with ρ_C through the identity) the posterior median is
**ρ_D = 0.631** (factor 1.58).

### 4b. Cases (ρ_C)

Delay-adjusted CFR from `2026-09-15_underreporting-full_cfr-deconvolution.py`
(113 sitrep anchor rows, 2026-05-14 → 2026-09-12, interpolated to a daily grid and differenced):

| delay mean (sd) | u_T | CFR_adj as-reported | CFR_adj de-harmonised |
|---|---|---|---|
| 3 (2.5) | 0.9576 | 0.5040 | 0.5040 |
| 4 (3.0) | 0.9459 | 0.5102 | 0.5102 |
| **5 (4.0)** | **0.9345** | **0.5165** | **0.5165** |
| 6 (4.5) | 0.9229 | 0.5229 | 0.5229 |
| 8 (6.0) | 0.9004 | 0.5360 | 0.5360 |
| 10 (7.0) | 0.8779 | 0.5498 | 0.5498 |

Central **CFR_adj = 0.5165**, full range 0.5040–0.5498; carried as split-lognormal (median 0.5165,
5–95% 0.498–0.562). Sanity: it sits between the crude 0.4826 and the resolved-case upper bound
0.6753. ✔ **[CHANGE vs 9-08: 0.5162 → 0.5165]** — flat. The crude CFR rose slightly (0.4808 →
0.4826) and `u_T` rose slightly too (0.9313 → 0.9345); the two cancel.

| Signal | Value at/near the anchor | Source | Direction / magnitude |
|---|---|---|---|
| **Elevated delay-adjusted CFR vs benchmark** (primary) | `CFR_adj = 0.5165` (0.498–0.562) against a BDBV benchmark of **25%–51%** (and the US CDC's 32%–55%) | benchmark: `flexible_summary.json` idx 24, 191 | Still **at or above the top** of the primary benchmark ⇒ missed milder cases |
| **`c_true` internal anchor** — best-ascertained subgroup **[REFRESHED]** | **WHO's consolidated data as of 6 September 2026: 167 confirmed infections and 47 deaths among health-care workers ⇒ crude CFR 47/167 = 28.1%**, against a national crude of 48.3% on the same date. Africa CDC's 26–28 Aug indicators gave 49/170 = 28.8%; the Ituri frontline register's last full breakdown (5 Aug) was 141 confirmed, 43 deaths, 71 recovered, 24 hospitalised ⇒ crude 30.5%, **resolved-case 43/114 = 37.7%**. A medRxiv preprint (Verheyden & Mudogo, 8 Sep) puts the health-worker/other risk ratio at **0.65 (95% CI 0.51–0.84)** nationally on 30 Jul and **0.72 (0.56–0.92)** in Ituri on 4 Aug, and stresses that the lower mortality "likely reflects earlier recognition or care access rather than lower severity" | `context_summary.json` idx 1; `flexible_summary.json` idx 197 | Health workers are the subgroup with near-complete case ascertainment and their **28–38%** CFR sits ~20 points below the national confirmed 48.3%. `c_true` median **0.38**, 90% [0.28, 0.50] (unchanged) — but the anchor is now **6 September, not 26–28 August**, so the staleness cost of the last two runs is removed. The preprint confirms the HCW figure is a **lower bound** on the population true CFR |
| **External stated-detection estimate** (likelihood) | Three statements, **none newer than 2 September**: (i) **WHO Secretariat, second IHR (2005) Emergency Committee report (meeting 18 Aug, transmitted 28 Aug, indicators to 12 Aug): "Triangulation across multiple methods and data sources further estimated that the true size of the epidemic is 3 to 4 times larger than reflected by surveillance data"**, with case-based Rt 1.24 "likely to understate true transmission because of low case ascertainment" and deaths treated as the more reliable indicator "given higher relative ascertainment of fatal outcomes" (mortality-based Rt 1.55); (ii) AP via ABC News, 2 Sep: Africa CDC estimates the true number of cases "may be three times the recorded figure"; (iii) Africa CDC's Yap Boum (AP via The Canadian Press, 21 Aug): **30–40% of cases detected** (2.5–3.3×) | `flexible_summary.json` idx 150; `other_findings_summary.json` idx 1 | Carried as a split-lognormal on the factor, median **3.05**, 90% **[2.00, 4.60]** — median unchanged, band **widened** from [2.05, 4.50] purely because WHO's figure now rests on indicators **31 days** before the anchor and no institution has refreshed a multiplier in 13 days. The band stays wider than the union of the statements (2.5–4.0) because none publishes a method, denominator or credible interval, and "size of the epidemic" may target *infections* rather than the symptomatic-case estimand used here |
| **Contact identification — the binding gap** | INSP's own listed total at the anchor: **26,816 contacts to follow for the 1,686 cases of the previous three weeks (7,200 − 5,514) = 15.91 per case ⇒ 26.5–39.8% of Africa CDC's 40–60-per-case expectation**, against 14.39 a week ago and 14.15 a fortnight ago. **[NEW] US CDC MMWR (10 Sep, as of 21 Aug) scores the same pillar on its own benchmark: contact tracing averaged 10.6 contacts identified per case against a target of at least 20, and only 15–20% of new cases were persons previously identified as contacts.** WHO's IHR EC report (data to 12 Aug) gives an institutional **13 listed contacts per case, "far lower than observed in previous viral haemorrhagic fever outbreaks"**, with only ~20% of cases found through follow-up of listed contacts and only ~40% eventually linked to a chain of transmission; Al Jazeera (2 Sep), citing US CDC, gives "up to 80% of new cases occurring outside known contacts" | `flexible_summary.json` idx 151, 36, 190; `context_summary.json` idx 18, 180; `effectiveness_summary.json` idx 0 | Improving on the repo-derived measure for a **third consecutive week** (14.15 → 14.39 → **15.91**), but still roughly half the CDC target and an order of magnitude short of the Rothstein benchmark (99% CRC sensitivity for case-patients with *any* contacts — and only 49% for those with *infected* contacts, which is exactly the failure mode described here). **Downward, and the single clearest read on how much is being missed** |
| **Contact follow-up on its own denominator** | 88.3% (7 Sep), 86.5% (8), **84.4% (9)**, 87.6% (10), 87.5% (11), 91.3% (12; cover page 88.0%) — **pooled 136,036/155,708 = 87.4%**, against WHO's 86.9% for 31 Aug–6 Sep and 84.6% for 25–30 Aug. Provincial floors at the anchor: Ituri 88.7%, North Kivu 87.6%, Bas-Uélé 83.4%, Tshopo 82.0%, **Haut-Uélé 70.7% ("caused by low completeness")** | `npi_summary.json` idx 3; `context_summary.json` idx 18 | Used **directionally only**: Africa CDC heads its own briefs "read the contact follow-up rate with caution", and WHO's EC report says the same. The national rate is above 85% on five of six days and above last week's — **the most clearly improved surveillance indicator**, but still below WHO's 95% operational target on every single day of the outbreak |
| **Testing — Ituri improving, North Kivu deteriorating sharply** | Ituri samples analysed / positives, 7–10 Sep: 41/279, 55/338, 47/312, 30/294 — **pooled 173/1,223 = 14.1%**, against 310/1,789 = 17.3% the week before. North Kivu: 27/174, 27/137, 46/139, 43/136 — **pooled 143/586 = 24.4%**, against 164/905 = 18.1% and 83/911 = 9.1% in the two preceding weeks. Two-province pooled **316/1,809 = 17.5%** on 452 samples/day, against 17.6% on 449/day. Haut-Uélé ran **236 samples on 10 Sep alone** (6 positive, 2.5%) against ~20/day before. WHO (6 Sep) records **25 active laboratories** (9 open RT-PCR, 16 RadiOne near-point-of-care) with capacity above 3,180 samples/day. US CDC's benchmark scoring: **test positivity 24% against a target of 0%** (as of 21 Aug). *No laboratory data for 11 or 12 September is in the repo* | `npi_summary.json` idx 5; `flexible_summary.json` idx 36, 190 | **Mixed, and diverging.** The national pooled rate is flat, but the composition has flipped: Ituri's net is genuinely widening (17.3% → 14.1%) while **North Kivu's positivity has gone 9.1% → 18.1% → 24.4% in three weeks on falling volumes** — the signature of a net that has stopped keeping up. Throughput (~450–500/day) is still **~15% of installed laboratory capacity**: the binding constraint is sample collection and case finding, not the laboratory |
| **The epidemic's centre of gravity has finished moving into North Kivu** | Ituri's share of cumulative confirmed cases fell 79.3% (9 Sep) → 78.9% (10) → 78.3% (11) → **78.0% (12)**. North Kivu supplied **53.8% of the day's confirmations on 10 Sep, 54.9% on 11 Sep and 42.5% on 12 Sep**. WHO SR 17 (21 days to 6 Sep): Ituri 1,356 → 1,108 cases, North Kivu 293 → **432**, Haut-Uélé 100 → 114, a national −5.3% masking the redistribution. North Kivu's crude CFR was 70.5% on WHO's 16 Aug data (against 44.1% Ituri), its bed occupancy is 150.0% with 49% of patients outside ETCs, its test positivity 24.4%, its community-alert notification 54%, its IPC scorecard mean 32.3%, its household decontamination 10 of 66 identified (15.2%) on 12 Sep, its community-engagement actors unpaid for three months, and 16 care providers were infected in Katwa alone (Radio Moto, 14 Sep) | `spread_summary.json` row 0; `context_summary.json` idx 89, 95, 100; `npi_summary.json` idx 17, 73, 74; `effectiveness_summary.json` idx 62, 66 | A medRxiv beta-binomial analysis (30 Jul) concludes health-zone CFRs "index surveillance heterogeneity, ascertainment and administrative reporting rather than biological severity" — which is how this signal is used. **Half the epidemic's new cases are now being generated in its worst-ascertained large province. Downward for both metrics** |
| **Geographic expansion — a seventh province, 1,200 km away** | INSP SitRep N°119 (10 Sep) records **Sud Ubangi** newly affected through **Bulu health zone** (death at Gwaka), the seventh province; the health-zone denominator grows from 151 to **167** and the count to **62 (37.1%)**. The index case's reconstructed itinerary: left Kamanyola (South Kivu) **10 July**, travelled through **Rwanda and Uganda**, re-entered DRC through Ituri, passed **Bunia, Kisangani and Lisala**, arrived in Sud Ubangi **3 September** and died at a health centre on **5 September**, symptoms appearing on the boat from Lisala; confirmation came only from INRB Kinshasa. Al Jazeera reports 38 contacts quarantined. INSP's key messages now call preparedness in the not-yet-affected **river-corridor provinces** insufficient, and Sud Ubangi transmits no surveillance indicators | `spread_summary.json` rows 77, 78; `effectiveness_summary.json` idx 57, 58; `other_findings_summary.json` idx 52; `context_summary.json` idx 224, 225 | **Strongly downward for ρ_C.** A symptomatic BDBV case crossed **two international borders, several provinces and a 1,000 km river route without being intercepted at any screening point**. This is the single most concrete piece of evidence in the repo on what the detection system misses, and it is direct — not an inference from a ratio |
| **Care-seeking and access barriers** | Ebola reached the **Plaine de Savo displacement site (70,000 people, Djugu, Ituri)** with three confirmed cases (13 Sep), where Radio Okapi reports barrier measures limited by a lack of water and soap; four confirmed cases among pupils of two Bunia schools (11 Sep); screening checkpoints on the Iga-Barrière–Nizi axis **left unstaffed** (11 Sep); responders in **Damas health zone on full strike** over unpaid allowances (13–14 Sep); a **single daytime-only ambulance** for Bule health zone, where several community deaths occur daily and teams have been attacked (14 Sep); a confirmed Tshopo escapee still at home (10–11 Sep); Mambasa teachers petitioning to suspend classes (7 Sep). Carried forward from the preceding week: 17–21 refusals of isolation per day in Ituri (30 Aug–4 Sep). Counter-signals: Rwampara's shift from resistance to active support; ten of the affected health zones with no new case for 21 days | `effectiveness_summary.json` idx 54, 55, 56, 59, 60, 65; `acceptance_summary.json` idx 68, 71, 74, 75; `context_summary.json` idx 213 | All push ρ_C down and widen the case–death gap: a death is a visible event attached to an alert/burial pipeline; a surviving mild case leaves no trace |
| **Mobility corroboration** | Flowminder/Vodacom short-trip outflow from the Mongbwalu epicentre concentrates on **Lita (21.55% of the cohort at D+31), Nizi (16.33), Bambu (11.98), Nyankunde (6.80), Tchomia (6.55), Komanda (3.64), Damas (3.32), Fataki (1.35)** — and Nizi, Bambu, Fataki, Mandima, Nyankunde, Nia-Nia, Rwampara and Mambasa are precisely the zones in this week's swab-failure, burial-resistance and stockout lists. The same cohort shows small but **non-zero flow down the river corridor the Sud Ubangi case took**: Kabondo (Kisangani) 0.22%, Mangobo 0.09%, **Lisala 0.01%**. The North Kivu cohort's follow-up presence concentrates on **Musienene (1.644 avg subscriber-days), Kalunguta (0.523), Oicha (0.443), Kyondo (0.332), Mabalako (0.306), Mutwanga (0.165)** — Musienene, Kalunguta, Vuhovi, Katwa, Butembo, Beni and Lubero all appear in this week's resistance, swab-failure or saturation reports. Cross-border: 7 points of entry carry **4,357 passengers/day** into Uganda (Kamango/Busunga 1,308, Mutwanga/Mpondwe 1,047, Mahagi/Goli 593, Aru/Vurra 566, Ariwara/Odramacaku 448, Boga/Ntoroko 264, Binza/Busanza 131) | `data/raw/bdbv2026_mobility_data/data/flowminder_short_trips/processed/flowminder_short_trips__outflow_20260524__static.csv` and `..._nk_subscriber_days_followup_20260608__static.csv` (Flowminder/Vodacom, cohort 3–23 Apr, snapshots 24 May and 8 Jun 2026); `.../cross-border-movements/processed/cross_border__poe_passengers__static.csv` (Imperial MRC GIDA, 18 May 2026) | Context, not an input. The mobility files are static (retrieved to July) and unchanged this run. Their value this week is that the **Kisangani–Lisala river channel was already visible in the April cohort**, months before it produced the Sud Ubangi case |
| **Counter-signal reversed: incident death-to-case ratio** | 7-day windows: 0.561 (8→15 Aug), 0.557 (15→22), 0.510 (22→29), 0.469 (29 Aug→5 Sep), **0.503 (5→12 Sep)**: +596 cases and +300 deaths in the anchor week | repo series | **The four-week fall has reversed.** Last run this was the strongest single argument against a worsening case factor; its reversal removes that support and argues the earlier fall was partly noise or ascertainment timing rather than a genuinely falling true CFR. It is why ρ_C improves only +0.007 despite the death channel improving +0.006 and `resid` falling |
| **Count harmonisation / classification** | The 22 Jul integration raised cases 2,536 → 2,905 (+14.5%). No comparable batch has appeared in **52 days**, and the anchor closes arithmetically on both metrics on all six days of the week (§2a). The health-zone **denominator** changed (151 → 167) when Sud Ubangi was added, which changes the affected-zone percentage but no case or death count | `context_summary.json` idx 17; `spread_summary.json` rows 0, 77 | Backfill/classification channel, deliberately anchored well clear of the harmonisation |

**On the "under control" / "out of control" disagreement.** Neither claim enters the model.
The government's 10 September assessment concerns the *direction of the curve*; WHO's 11 September
statement concerns whether transmission is *contained*. As a matter of ascertainment they point the
same way in one respect: if the recent flattening of confirmations is partly a detection ceiling
rather than a fall in incidence — which the reversal of the death-to-case ratio, the doubling of
North Kivu positivity and the arrival of a seventh province all suggest — then a falling case curve
is itself weak evidence about ρ_C. The estimate therefore does not let the recent slowdown in
confirmations pull the case reporting rate up.

**Arithmetic:** CFR-route `ρ_C = (0.38 / 0.5165) · 0.6518 · (0.981/0.976) = 0.7357 · 0.6518 · 1.0051
= 0.4820` at the medians (MC median 0.4745). Pooling the external 3–4× / 3× / 30–40%-detected
likelihood pulls it to a posterior median **ρ_C = 0.420** (factor 2.38).

**Coherence check.** Implied eventual true CFR `= CFR_adj · ρ_C/ρ_D = 0.5165 · 0.420/0.631 = 0.343`
— comfortably inside the 25–51% BDBV benchmark, between the WHO health-worker crude (0.281) and the
Ituri register resolved-case CFR (0.377). ✔ The ratio of the *implied totals to date*
(5,507/17,143 = 0.321) is lower, as it must be: **2,054 of the 7,200 confirmed cases have no
recorded outcome yet** (outcome-known share 0.715), so deaths-to-date ÷ cases-to-date is
right-censored below the eventual CFR. ✔

**Death-mechanism closure.** At the posterior medians, `ρ_D = 0.631` with `resid·pre_D = 0.888`
requires `(1−f)·ρ_etc + f·ρ_out = 0.711`; at f = 0.670 and ρ_etc = 0.955 that implies
**`ρ_out ≈ 0.591`** — inside its 90% prior [0.470, 0.785], above the Mongbwalu floor (0.559), 2.5
points below the cumulative death-weighted route (0.616) and 7.8 points below the **measured**
anchor-week Ituri swab-per-alert ratio (0.669). **[CHANGE vs 9-08]** last week the closure implied
0.568 against a measured 0.586; this week the closure sits further below the measured value because
the measured value improved faster than the external likelihood allows the posterior to move. That
residual tension is the honest cost of not adopting WHO's 3–4× in full (§8.1). ✔

### 4c. Implied corrected totals (context only — not the deliverable)

- Cases: 7,200 / 0.420 ≈ **17,140** (90% ≈ 13,090 – 22,790)
- Deaths: 3,475 / 0.631 ≈ **5,510** (90% ≈ 4,680 – 6,640)

For scale only, these sit above the WHO stochastic SEIRD central scenario (~8,210 cases by
September 2026; Chamla et al., *Lancet Infect Dis* 2026) and below the US CDC branching-process
20%-isolation scenario (65% of simulations ≥20,000 cases by 22 Aug; *MMWR* 2026;75(22)) — both
recorded in `flexible_summary.json` idx 4, 5. Neither was used as an input. WHO's own IHR EC
triangulation of 3–4× applied to 7,200 confirmed cases would give **21,600–28,800**, above the top
of my 90% interval; §8.1 explains why the posterior does not simply adopt it.

---

## 5. Uganda — signal by signal

**Status.** Uganda's MoH declared the outbreak **over on 28 July 2026** and WHO declared it over on
**25 August 2026** after 42 days without a new confirmed case. The newest Uganda record in repo,
**WHO external situation report 17 with data as of 6 September 2026**, lists the outbreak status as
**ended**, with no new confirmed case and no new confirmed death in the last seven days and
cumulative totals unchanged at **20 confirmed + 1 probable case and 2 confirmed + 1 probable death
(21 cases, 3 deaths, CFR 14.3%)**; WHO continues to assess the risk of spread to countries sharing
land borders with DRC as high. Africa CDC repeats 20/2/18 as **historical** continental totals only,
explicitly excluded from DRC operational indicators. The estimate is therefore the **final**
cumulative ascertainment of a closed 20-case chain, not a live nowcast.
`flexible_summary.json` idx 164 records the institutional date discrepancy (WHO's IHR EC report of
28 Aug says "no new cases detected since 16 July 2026" while ECDC and the repo series give 21 June;
16 July is the last patient's *discharge* date). It is carried in the lower tail of ρ_C, not in the
median.

**[NEW this run] US CDC MMWR, 10 September 2026, "Notes from the Field: Clinical Characteristics of
Patients with Ebola Disease Caused by Bundibugyo Virus — Uganda, 2026"** (`flexible_summary.json`
idx 191) independently describes the Ugandan series as **21 cases (20 confirmed, one probable)**,
median age 34, 75% Congolese nationals, and reports that **18 of the 20 confirmed patients (90%)
survived, with the two deaths occurring among patients with delayed recognition**. CDC contrasts
Uganda's 10% confirmed CFR with **32%–55% in previous BDBV outbreaks** and flags the low frequency
of bleeding (17%) and the hepatic/electrolyte presentation as recognition hazards. Two consequences
for this estimate: it **corroborates `p_prob`** (the probable survives an independent clinical
review), and it **raises `cfr_u`**, because it establishes that Uganda's very low observed CFR is an
artefact of early recognition and Mulago ETU care that an undetected community case would not have
received.

Component accounting is used because the CFR route is uninformative at n = 20:

`T_C = 20 + p_prob + U_C`, `T_D = 2 + p_prob + U_C·cfr_u`, `ρ_C = 20/T_C`, `ρ_D = 2/T_D`.

| Component | Value | Evidence | Source |
|---|---|---|---|
| **`p_prob`** — expected number of true BDBV case-and-death events among WHO's **1 probable case / 1 probable death** | **0.70**, 90% [0.30, 0.96] (unchanged) | WHO has carried Uganda at 20 confirmed + 1 probable case and 2 confirmed + 1 probable death in every weekly report from 30 May **through SR 17 (data as of 6 Sep 2026)**, while the MoH dashboard and Africa CDC report only the confirmed 20/2. The repo records that **"all suspected cases in Uganda were reclassified following investigation, so only confirmed and probable cases are reported"** — which argues the probable survived investigation, as does the US CDC's independent 21-case series. Because the same person is one case *and* one death, one probable event is 1/21 of the case total but **1/3 of the death total** | `spread_summary.json` rows 5, 6; `context_summary.json` idx 17; `flexible_summary.json` idx 191 |
| **`U_C`** — symptomatic BDBV infections never captured by any channel (undetected importations) | split-lognormal, median **2.15**, 90% [0.25, 6.80] **[CHANGE vs 9-08: 2.25 → 2.15]** | *For a small U_C:* all **831/836** contacts identified since outbreak start completed 21-day follow-up, 0 remaining; **594/604 alerts verified (98.3%)**; the dashboard's newest row (28 Jul) gives **3,525 persons tested** for a **cumulative positivity of 20/3,525 = 0.57%**, against Ituri's 14.1% and North Kivu's 24.4% at this anchor; 4 operational labs including mobile labs at Bwera and Arua with <24 h turnaround; >3,028 village health team members trained across 19 high-risk districts; Kaseya (7 Aug): Uganda averaged **>40 contacts listed per patient against ~16 in DRC**. The outbreak has been closed **twice** — MoH 28 Jul and WHO 25 Aug after a full 42 clear days — and WHO SR 17 restates the status as **ended** as of 6 September, with **83 days since the last confirmed case, 58 since the last discharge, 49 since the national declaration and 22 since WHO's**, and no re-introduction detected anywhere in Uganda. *For a non-zero U_C:* 7 points of entry carried **4,357 passengers/day into Uganda** pre-closure against only **2,105 inbound travellers** logged cumulatively; reported non-compliance with the border-market closure; case 2 was **treated for suspected malaria** before recognition; the US CDC series records bleeding in only 17% of patients, i.e. a presentation easily mistaken for malaria or typhoid; modelled syndromic screening lets **~73%** of infected travellers through; the last case was a **truck driver** on the DRC–Uganda corridor; minor count inconsistencies (831 vs 836 contacts; 5 vs 6 local cases); and **[NEW] the traveller whose infection opened DRC's seventh province transited Rwanda and Uganda in July–August without being intercepted at any screening point** | `numerical_data_uganda_numerical_values.csv`; `effectiveness_summary.json` idx 9, 57; `npi_summary.json` idx 14, 16, 54, 60; `spread_summary.json` rows 5, 72; `flexible_summary.json` idx 164, 191; `.../cross_border__poe_passengers__static.csv`; `acceptance_summary.json` idx 10 |
| **`cfr_u`** — CFR among the never-captured pool | **0.18**, 90% [0.05, 0.40] **[CHANGE vs 9-08: 0.15 → 0.18]** | Enriched in survivors by construction: nationwide **enhanced mortality surveillance with swabbing of non-trauma deaths** ran throughout (184 non-trauma deaths / 40 samples by 27–29 May; **456 / 212 (46%)** by 7 Jun; continuing nationwide through 26 Jul), so a death in an otherwise-undetected case had roughly a coin-flip chance of being swabbed and would then have become confirmed. The **raise** follows US CDC's 10 Sep finding that 90% of Uganda's confirmed patients survived and that both deaths involved **delayed recognition**, set against 32–55% in previous BDBV outbreaks: an undetected case, by definition never recognised and never admitted to Mulago, faces something much closer to the historical BDBV CFR than to Uganda's observed 10%. The median stays far below 0.32 because the mortality-surveillance screen removes roughly half of any such deaths from the "never-captured" pool | `npi_summary.json` idx 54; `flexible_summary.json` idx 191 |

**Treatment of `p_prob`.** It enters as the *expected* number of true BDBV case-and-death events
among the single probable, i.e. classification uncertainty is averaged into the count. The strict
Bernoulli alternative is bimodal and gives ρ_D median 0.632 with 90% [0.455, **0.961**]; that upper
tail over-states how sharply a 2-death total can be pinned down, so the continuous treatment is
used and the Bernoulli variant is reported as a sensitivity (§7).

**Results:** **ρ_C = 0.877** (factor 1.14, 90% 1.04–1.38), **ρ_D = 0.657** (factor 1.52, 90%
1.25–2.14). Implied true totals ≈ **22.8 cases** and ≈ **3.0 deaths**; implied true CFR
**13.3%**, against the reported 10.0% and WHO's own including-probable **14.3%** — a tight
consistency check. ✔ With only 2 reported deaths the death estimand is coarse and must be read as
a rate, not a count.

`reporting_rate = 1.0` is **not** reported for Uganda despite excellent surveillance metrics,
because the porous informal border, the malaria-misdiagnosis channel (17% bleeding), the weakness
of syndromic screening and the unresolved probable case all leave real residual undercount. The 90%
upper bound on ρ_C is 0.957, not 1.0. **No new Ugandan case data of any kind entered the repo this
week** — the MoH dashboard is now 49 days stale and WHO SR 17 restates the same totals — so the
only movements are the slow accumulation of clean elapsed time (which shrinks `U_C`) and the new
US CDC clinical series (which raises `cfr_u`).

---

## 6. Why cases and deaths differ, and why the two countries differ

- **Within DRC**, deaths (factor **1.58**) remain better ascertained than cases (factor **2.38**)
  because a death is a discrete, visible event attached to an operating alert/SDB/post-mortem-swab
  pipeline, whereas a surviving mild or moderate case leaves no trace when **only 10.6 contacts are
  identified per case against a CDC target of 20, only 15–20% of new cases are persons previously
  listed as contacts, only ~40% are ever linked to a transmission chain, and up to 80% of new cases
  occur outside known contacts**. That asymmetry is exactly why the delay-adjusted CFR (0.517) sits
  at the top of the 25–51% benchmark while the best-ascertained subgroup in the outbreak —
  health-care workers — runs at **28.1%**. **WHO states the ordering itself**: its Secretariat
  treats deaths as the more reliable growth indicator "given higher relative ascertainment of fatal
  outcomes". The gap is essentially unchanged this week (2.42/1.60 → 2.38/1.58).
- **Within Uganda the ordering reverses**: cases (factor **1.14**) are better ascertained than
  deaths (factor **1.52**). This is not a broken death-surveillance system — it is small-number
  arithmetic on a documented classification gap. WHO's own count carries one probable death that
  the confirmed series excludes, and one event is **1/3 of a 3-death total but only 1/21 of a
  21-case total**. The undetected-importation channel loads almost entirely onto cases, because
  those importations skew towards recovery and any death among them faced a ~50% chance of being
  caught by nationwide non-trauma-death swabbing. Uganda's death factor **worsened slightly**
  (1.50 → 1.52) this week for one reason only: the US CDC's finding that Uganda's 10% CFR was
  bought by early recognition raises the CFR expected in the undetected pool.
- **Between countries**, DRC's gap comes from loss of surveillance control in an insecure,
  displacement-affected epidemic whose centre of gravity has now finished moving into North Kivu
  and which has just jumped 1,200 km down the Congo River; Uganda's much smaller *case* gap comes
  only from undetected *importations* across a porous border, since everything that entered Ugandan
  surveillance was tracked to completion at >40 contacts per patient. The near-equality of the two
  death factors (1.58 vs 1.52) is a coincidence of very different mechanisms.
- **[CHANGE vs 9-08] Net movement: a partial recovery in the death channel, offset by reporting
  completeness.**
  * *Improving:* Ituri swab-per-death-alert **58.6% → 66.9%**; Ituri SDB completion **71.4% →
    80.6%**; explicit refusal-driven unswabbed bodies **108 in six days → ~23**; North Kivu's burial
    pillar reported for a full week at **97.0% swabbed / 95.6% buried**; the weekly community share
    of confirmed deaths **76.0% → 68.3%**; contacts listed per case **14.39 → 15.91** (third
    consecutive rise); contact follow-up pooled **87.4%**, above 85% on five of six days; Ituri
    laboratory positivity **17.3% → 14.1%** and Ituri bed occupancy **52.1% → 46.9%** on a larger
    bed base; Haut-Uélé's testing volume up an order of magnitude; the health-worker `c_true`
    anchor refreshed from 26–28 Aug to **6 Sep**; ten affected health zones with no case for 21 days.
  * *Worsening:* national alert verification pooled **~89% → 81.7%**, with 8 September the worst
    verification day of the outbreak; a **seventh province (Sud Ubangi)** reached by a case that
    crossed two international borders and a third of the country undetected, and which **transmits
    no surveillance data at all**; North Kivu laboratory positivity **18.1% → 24.4%** on falling
    volumes, bed occupancy **150.0%** with **49% of patients outside ETCs** and community-alert
    notification at **54% of expected**; the incident death-to-case ratio **reversed its four-week
    fall (0.469 → 0.503)**; US CDC's first explicit benchmark scoring shows a shortfall against
    **every** stated target, including **49% of affected health zones with at least one safe burial
    team** and **72% of validated alerts laboratory-tested against a >90% target**; INSP's own
    12 September report internally inconsistent; responder strikes (Damas) and months of unpaid
    community actors (North Kivu, Haut-Uélé, Bas-Uélé).
  Unweighted mechanistic ρ_C 0.471 → **0.475**, ρ_D 0.646 → **0.652**; posterior ρ_C 0.413 →
  **0.420**, ρ_D 0.624 → **0.631**. **Both channels improved slightly; neither improved as much as
  the headline swab rate, because the newly quantified never-alerted stage and the falling
  verification rate absorb most of the gain.**

## 7. Sensitivity (from `2026-09-15_underreporting-full_model.py`)

One-at-a-time swings on the deterministic median arithmetic:

| Scenario | ρ_C | factor_C | ρ_D | factor_D |
|---|---|---|---|---|
| **BASE** | 0.482 | **2.07** | 0.652 | **1.53** |
| `c_true` 0.28 (benchmark floor / WHO HCW crude) | 0.355 | 2.82 | 0.652 | 1.53 |
| `c_true` 0.50 (benchmark ceiling) | 0.634 | 1.58 | 0.652 | 1.53 |
| `CFR_adj` 0.5040 (3-day delay) | 0.494 | 2.02 | 0.652 | 1.53 |
| `CFR_adj` 0.5498 (10-day delay) | 0.453 | 2.21 | 0.652 | 1.53 |
| `f` 0.585 (outside-network share, low) | 0.500 | 2.00 | 0.677 | 1.48 |
| `f` 0.755 (outside-network share, high) | 0.464 | 2.16 | 0.627 | 1.60 |
| `ρ_out` 0.470 (swab floor) | 0.414 | 2.42 | 0.560 | 1.79 |
| `ρ_out` 0.785 (two-province pooled swab/alert) | 0.552 | 1.81 | 0.747 | 1.34 |
| `ρ_out` 0.669 (measured Ituri swab/alert) | 0.501 | 1.99 | 0.678 | 1.47 |
| `ρ_out` 0.616 (cumulative death-weighted) | 0.478 | 2.09 | 0.646 | 1.55 |
| No pre-declaration block (`pre` = 1) | 0.491 | 2.04 | 0.668 | 1.50 |
| `resid` = 1 (no residual reporting loss) | 0.530 | 1.89 | 0.716 | 1.40 |
| **External likelihood dropped entirely (MC medians)** | **0.475** | **2.11** | **0.652** | **1.53** |

Uganda, on its two dominant levers (deterministic, base `p_prob` = 0.70, `U_C` = 2.15,
`cfr_u` = 0.18):

| Lever | ρ_C | factor_C | ρ_D | factor_D |
|---|---|---|---|---|
| `p_prob` 0.30 | 0.891 | 1.12 | 0.744 | 1.34 |
| `p_prob` 0.70 (base) | 0.875 | 1.14 | 0.648 | 1.54 |
| `p_prob` 0.96 | 0.865 | 1.16 | 0.598 | 1.67 |
| `U_C` 0.25 (5th pct) | 0.955 | 1.05 | 0.729 | 1.37 |
| `U_C` 6.80 (95th pct) | 0.727 | 1.38 | 0.510 | 1.96 |
| *Bernoulli `p_prob` variant (MC)* | *0.879* | *1.14* | *0.632 (90% 0.455–0.961)* | *1.58* |

(The base rows are median-arithmetic values; the CSV carries the MC posterior medians, which differ
slightly because the median of a product is not the product of medians.)

## 8. Main uncertainties

1. **The external 3–4× estimate remains the dominant lever on ρ_C, and the posterior still does not
   fully adopt it.** Dropping the external likelihood entirely puts ρ_C at ~0.475 (factor **2.11**)
   instead of 0.420 (factor **2.38**) — the largest single-input swing in the run. Taken at face
   value, WHO's 3–4× would imply 21,600–28,800 true cases, above the top of my 90% interval. The
   posterior sits between the internal route and the external statement for three stated reasons:
   (i) the WHO figure rests on indicators to **12 August**, now **31 days** before the anchor, and
   nothing newer has been published; (ii) "the true size of the epidemic" is not defined and may
   include asymptomatic/paucisymptomatic infection, which this estimand excludes — on typical
   ebolavirus subclinical fractions a 3–4× *infection* factor maps to roughly 2.5–3.4× on
   symptomatic cases; (iii) no method, denominator or credible interval is published with any of the
   three statements. Reaching the external median through the internal identity would require a true
   CFR of ~26–27%, below the WHO health-worker anchor (28.1%) and at the bottom of the 25–51% BDBV
   benchmark. The band was widened this run ([2.05, 4.50] → [2.00, 4.60]) to price the ageing.
2. **`c_true` for BDBV in 2026 DRC** remains the biggest *internal* lever on ρ_C: moving it from
   0.38 to 0.28 or 0.50 moves the case factor from 2.07 to **2.82** or **1.58**. The 25–51%
   benchmark is a CFR *among ascertained cases* in earlier, better-ascertained outbreaks, so using
   it as the true CFR biases ρ_C upward; this outbreak's far worse care access biases the true CFR
   upward, which cuts the other way. The health-worker anchor is now current to **6 September**
   (a real improvement on the last two runs) but health workers get the earliest and best care, so
   it remains a **lower bound** on the population true CFR — a point the 8 September medRxiv
   preprint makes explicitly. The US CDC's 32–55% range for previous BDBV outbreaks argues against
   trimming the upper tail.
3. **The incident death-to-case ratio has reversed, and the reason is unresolved.** 0.561 → 0.557 →
   0.510 → 0.469 → **0.503**. Last run the four-week fall was read as either improving case
   ascertainment or a genuinely falling true CFR (Ervebo, MEURI/EBO-PEP, >1,300 beds). The reversal
   is consistent with the fall having been noise or a timing artefact of the community-death spike
   in late August. The ambiguity is carried in `c_true`'s width, not in a shifted median.
4. **`ρ_out` for DRC deaths** is still the weakest-evidenced input and the dominant lever on ρ_D
   (0.470 → 0.785 moves the death factor 1.79 → 1.34). The routes now disagree by up to 16 points —
   direct Ituri 0.669, direct two-province pooled 0.777, cumulative-weighted 0.616, consistency
   inversion 0.710, Mongbwalu floor 0.559 — and all the direct ratios have *all-cause death alerts*
   in the denominator, so they bound rather than measure the quantity. **This week the repo finally
   quantifies the stage they cannot see**: 49% of affected health zones with a safe burial team, 72%
   of validated alerts laboratory-tested, and North Kivu notifying 54% of its expected community
   alerts. Those three numbers are why the median moved only +0.02 against a +0.08 move in the
   headline ratio, and they are the single biggest reason ρ_D is not higher.
5. **North Kivu's near-100% swab-per-alert rate is the most flattering and most fragile number in
   the run.** 287 of 296 bodies swabbed is either a genuinely excellent burial pillar or an artefact
   of a denominator that counts only the alerts that reach the pillar — in a province where
   community-alert notification runs at 38.6–87.5% of expectation, 49% of hospitalised patients are
   outside treatment centres, community actors have been unpaid for three months and incidents are
   described as "multiplying". If the second reading is right, ρ_D is overstated here by roughly
   two points.
6. **The seventh province is a detection-system failure that no ratio captures.** A symptomatic
   case crossed Rwanda, Uganda, Ituri, Tshopo and Mongala and died 1,200 km from the epicentre
   before being confirmed, and the outlets that reconstructed the journey disagree about the date of
   death by three days and about the point of symptom onset by ~700 km. The event is priced into
   ρ_C's lower tail and into `resid`, not into the median, because a single detected importation
   cannot be converted into a rate. If similar undetected chains exist along the river corridor —
   INSP itself now calls preparedness in those provinces insufficient — the case rate is too high.
7. **Pillar reporting deteriorated on the streams that matter most.** National alert verification
   fell to a pooled 81.7% with a 64.9% day; Sud Ubangi transmits nothing; South Kivu is intermittent;
   Bas-Uélé lost a key facility; Haut-Uélé's follow-up collapse is explicitly attributed to
   completeness; and INSP's own anchor-day report contradicts itself on contact follow-up.
   `resid` = 0.910 is a judgement about how much of the true national total those gaps hide, not a
   measurement.
8. **The outbreak's start date is contested in two directions.** WHO's February 2026 framing
   (genomic; US CDC back-inferred 19 February) and the medRxiv 19 April back-calculation cannot both
   be right, and neither gives a pre-declaration case count. My few-per-cent sizing rests on
   phylodynamic back-extrapolation from in-repo tMRCA and doubling-time estimates. If a substantial
   ancestral pre-declaration epidemic is later confirmed, both DRC rates fall further.
9. **The contact-tracing denominators remain only partly reconciled.** US CDC's 10.6 contacts
   identified per case (target ≥20) and the repo-derived 15.91 contacts under follow-up per recent
   case are different measures on different denominators, as are AP's "16% of expected" and Al
   Jazeera's ">85%". WHO's institutional 13-per-case and US CDC's 15–20%-of-cases-previously-listed
   agree with each other. The stream is used directionally only.
10. **Uganda is a closed chain assessed from an ageing record.** The MoH dashboard has not been
    updated in 49 days; WHO SR 17 (data to 6 Sep) restates the same totals rather than adding
    information; and the institutional disagreement over the last-case date (21 June vs 16 July) is
    unresolved. The estimate rests almost entirely on `p_prob`, `U_C` and `cfr_u`, none of which can
    be checked against a new observation, and with only 2 reported deaths the death row is a rate,
    not a count. The `cfr_u` raise from 0.15 to 0.18 is the one input change and it rests on a
    single new source (US CDC MMWR, 10 Sep).
11. **The government's "peak passed" claim, if correct, would not by itself raise ρ_C.** A falling
    confirmed-case curve is compatible with both improving control and a detection ceiling. The
    estimate deliberately does not let the recent flattening of confirmations pull the case
    reporting rate up, and notes that WHO simultaneously described the outbreak as out of control.

## 9. Self-check

`reasoning/2026-09-15_underreporting-full_selfcheck.py` re-reads the written CSV and verifies:
header exactly `forecast_date,anchor_date,country,metric,quantity,median,lo50,hi50,lo90,hi90`;
12 rows, 6 per country; `reporting_rate ∈ (0,1]`, `underreporting_rate ∈ [0,1)`,
`underreporting_factor ≥ 1` on every cell; `lo90 ≤ lo50 ≤ median ≤ hi50 ≤ hi90` on every row;
cross-quantity coherence `underreporting_rate = 1 − reporting_rate` and
`underreporting_factor = 1/reporting_rate` for the median and **both** bounds with the tails
correctly flipped; rates at 3 dp and factors at 2 dp; cases ≠ deaths within each country and
countries differentiated; `forecast_date = 2026-09-15`; anchors 2026-09-12 (DRC) and 2026-09-06
(Uganda); no `horizon` or `days_from_anchor` column. **ALL CHECKS PASSED.**
