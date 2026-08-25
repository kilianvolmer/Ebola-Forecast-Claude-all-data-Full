# Underreporting (ascertainment) nowcast — 2026 Bundibugyo virus disease outbreak

**forecast_date:** 2026-08-25 (run context)
**Output CSV:** `forecasts/underreporting/2026-08-25_full.csv` (12 rows = 2 countries × 2 metrics × 3 quantities)
**Scripts:**
`reasoning/2026-08-25_underreporting-full_cfr-deconvolution.py`,
`reasoning/2026-08-25_underreporting-full_model.py`,
`reasoning/2026-08-25_underreporting-full_selfcheck.py`
(intermediate: `reasoning/2026-08-25_underreporting-full_cfr.json`)
**Prior run consulted as a prior, not copied:** `reasoning/2026-08-18_underreporting-full.md`.
Changes against it are flagged **[CHANGE vs 8-18]**.

**Estimand.** `reporting_rate` (ρ) = reported **laboratory-confirmed** count at `anchor_date`
divided by the **true** cumulative number of symptomatic BDBV cases (cases) / deaths in BDBV cases
(deaths) occurring on or before that date. This is a **present-state nowcast of the permanent
undercount** — events never captured by any channel — and is distinct from late-reporting backfill.
It is **not** a +1..+4-week forecast of counts, regime or spillover; there is no `horizon` column.

**Case definition of the target.** "Cases" = symptomatic disease meeting the national case
definition; asymptomatic/paucisymptomatic infection is **excluded** from the denominator.
"Reported" = the confirmed count only, which is what the repo series carries; epi-linked unswabbed
**probable** cases and deaths are therefore part of the *true* total but not of the *reported*
total, and that is a quantified part of the gap in both countries.

**Headline result**

| Country | Metric | ρ (median) | 50% | 90% | underreporting factor |
|---|---|---|---|---|---|
| DRC | cases | 0.420 | 0.374–0.471 | 0.315–0.553 | **2.38** (90% 1.81–3.17) |
| DRC | deaths | 0.639 | 0.593–0.685 | 0.529–0.752 | **1.56** (90% 1.33–1.89) |
| Uganda | cases | 0.868 | 0.816–0.921 | 0.709–0.955 | **1.15** (90% 1.05–1.41) |
| Uganda | deaths | 0.661 | 0.599–0.714 | 0.476–0.801 | **1.51** (90% 1.25–2.10) |

Movement against 8-18: DRC cases 2.28 → **2.38** (worse), DRC deaths 1.56 → **1.56** (flat),
Uganda cases 1.16 → **1.15**, Uganda deaths 1.52 → **1.51**. The single reason the two DRC metrics
diverge this week is §6.

---

## 1. Countries in and out

| Country | Status in repo | In estimate? | Why |
|---|---|---|---|
| **DR Congo** | `status: active`, last confirmed case **2026-08-22**, six provinces (Ituri, North Kivu, Haut-Uélé, Tshopo, South Kivu, Bas-Uélé), **57 of 151 health zones (37.7%)** after Viadana (Bas-Uélé, 18 Aug) and **Mutwanga (North Kivu, 21 Aug)** | **Yes** | Sustained, still-expanding community transmission. WHO (SR 14, data to 16 Aug) states transmission "has not entered a clear declining phase", that this is now the **largest BDBV outbreak ever recorded and the second-largest Ebola outbreak on record**, and that 47 of 55 health zones (85.5%) had a confirmed case in the last 21 days |
| **Uganda** | `status: ended` — MoH declared the outbreak **over on 28 July 2026**; 20 confirmed (15 imported + 5 local), last confirmed case **2026-06-21**, 0 active contacts, 0 admissions | **Yes, with a status caveat** | Not a single imported case: a documented **local secondary chain** of 5 cases including health workers and the index case's driver. Transmission is no longer ongoing, so this is a **terminal (final) cumulative** ascertainment estimate for a closed chain, not a live one. Retained because the brief names cross-border Uganda and because the final undercount is a well-defined quantity. **65 days have now elapsed since the last confirmed case and 28 since the declaration**, with no re-introduction detected |
| France | `status: ended` as of WHO SR 14 — 1 imported case (an ALIMA intensivist), recovered and discharged 4 Jul, 43 consecutive days clear, no secondary transmission among the five traced flight contacts | **No** | Single imported/recovered case — excluded per the brief |
| Germany | 1 **medevac** (US humanitarian worker, Frankfurt high-isolation unit); does not appear in WHO's country summary table | **No** | Single medevac-only case — excluded per the brief |

Sources: `data/spread-summaries/spread_summary.json` rows 0, 5, 41, 44, 46, 58, 67, 69, 71, 72;
`data/processed/uganda/numerical_data_uganda_metadata.json`.

## 2. Anchors and reported counts (all in-repo)

| Country | `anchor_date` | Confirmed cases | Confirmed deaths | Recovered | Source |
|---|---|---|---|---|---|
| DRC | **2026-08-22** | **5,514** | **2,642** | **1,200** | `data/processed/DRC_numerical_data_daily.csv` last row (deaths 2,642 / recovered 1,200, in mis-slotted columns — §2a) + `..._metadata.json` `insp_fallback` recording **INSP SitRep N°0100** (`insp.cd/sitrep-n0100-mvebdb-22-08-2026/`); the case value **5,514** is read from that same sitrep as narrated in `spread_summary.json` row 0 |
| Uganda | **2026-07-28** | **20** | **2** | 18 | `data/processed/uganda/numerical_data_uganda_numerical_values.csv`; metadata `dashboard_as_of_date: 2026-07-28` — also the end-of-outbreak declaration date. `total_persons_tested` now **3,525** |

Per-country anchors, because the two national reporting streams have different as-of dates (DRC
3 days behind `forecast_date`; the Ugandan MoH dashboard has published nothing since the
declaration — metadata records "Updated 28 days ago"). Nothing in the Uganda estimate depends on
this choice; the counts are identical in every later Africa CDC brief, which explicitly retains
them "only as historical cumulative totals for continental reporting".

Derived at the DRC anchor: crude confirmed CFR = 2642/5514 = **0.4791**; resolved-case CFR =
2642/3842 = **0.6877**; share of confirmed cases with a known outcome = 3842/5514 = **0.6968**.

### 2a. Data repairs applied to the refreshed DRC series

`DRC_numerical_data_daily.csv` again contains rows the grid parser mis-slotted, and this week the
**anchor row itself is one of them**. All repairs are applied explicitly in
`2026-08-25_underreporting-full_cfr-deconvolution.py` and each is corroborated by the INSP sitrep
narration in `spread_summary.json` row 0 plus monotonicity of both cumulative curves:

* `2026-08-05` — cases/deaths blank → **dropped**.
* `2026-08-06` — parse artefact: the sitrep's *daily increments* (5 cases, 53 deaths, 3 recovered)
  landed in the *cumulative* columns → **dropped**.
* `2026-08-12 / 13 / 14` — column swap: cumulative **deaths** (2,184 / 2,214 / 2,272) written into
  `national_cumulative_recovered_cases`, with 634 / 749 / 777 in the death column fitting neither
  series → deaths **repaired** from SitReps 090–092.
* `2026-08-16` — death column blank; SitRep 094 / WHO SR 14 give **2,378** → repaired.
* `2026-08-18` — `5208, , 2476`: cases 5,208 and deaths 2,476 (SitRep 096) → repaired.
* `2026-08-21` — `2606, , 5458`: the **death** value sits in the case column and the **case** value
  in the recovered column. SitRep 099 gives 5,458 / 2,606 → repaired.
* **`2026-08-22` (the anchor)** — `2642, , 1200`: the row carries **deaths 2,642** and
  **recovered 1,200**; **no case value was captured at all**. SitRep N°0100 gives
  **5,514 confirmed cases and 2,642 confirmed deaths (CFR 47.9%)**. The recovered value is
  independently confirmed by `pharma_summary.json` idx 3, which records cumulative recoveries
  reaching **1,200** on 22 Aug. → cases repaired to **5,514**.

Using the CSV as-is would have shown the cumulative case count collapsing from 5,375 to 2,642 —
i.e. an unusable anchor. **[CHANGE vs 8-18]** the case figure at the anchor is therefore a repaired
reading, and that is recorded as uncertainty §8.10.

**Anchor validation.** SitRep N°0100 reports **55 new confirmed cases** while the cumulative rises
by 56 (5,458 → 5,514), and footnotes the difference explicitly: one additional Haut-Uélé case was
added "following data correction and reconciliation" and is not counted among the day's 55. So the
anchor row is a documented, reconciled accumulation, and it sits **31 days clear** of the 22 July
harmonisation.

**Reconciliation on matching dates (WHO / INSP over aggregators).**
* `other_findings_summary.json` idx 8 records aggregators attributing the same cumulative pairs to
  different institutions and publishing government-sourced totals ~160 cases / ~66 deaths below
  WHO's for the same day. The **WHO/INSP-aligned repo series is used** throughout; earlier
  government-communication figures (3,442/1,521 for 30 Jul against WHO's 3,605/1,587) are discarded.
* `effectiveness_summary.json` idx 12 carries an AP claim (21 Aug) that **97%** of the deaths
  reported on 17 August occurred outside treatment centres. INSP's own SitRep 095 for that day
  gives **29 community deaths and 13 in treatment centres = 69.0%**. The AP figure is not
  corroborated by any other source and is **rejected** in favour of INSP. RFI (23 Aug) gives ">60%
  cumulative", which is consistent with the INSP/WHO series.
* AP (21 Aug) puts contact tracing at **16% of expected**; INSP's own listed totals for 21 Aug give
  **22–33% of expected** on Africa CDC's 40–60-per-case target (§4b). The INSP-derived figure is used.

## 3. Method

**(a) CFR deconvolution / severity-based ascertainment**, as implemented in the Epiverse-TRACE
`cfr` R package (`cfr::cfr_static`, `cfr::estimate_ascertainment`). Re-verified this run
(<https://cran.r-project.org/web/packages/cfr/readme/README.html>,
<https://epiverse-trace.github.io/cfr/>): the package "can convert estimates of cases with known
outcomes over time into an estimate of under-ascertainment, if a baseline estimate of fatality risk
is available from the literature", using the delay correction of **Nishiura H, Klinkenberg D,
Roberts M, Heesterbeek JAP, "Early Epidemiological Assessment of the Virulence of Emerging
Infectious Diseases: A Case Study of an Influenza Pandemic", PLoS ONE 2009;4(8):e6852**:

  `u_T = Σ_i c_i F(T−i) / Σ_i c_i`,  `CFR_adj = D_T /(C_T · u_T)`, F = CDF of the report-to-death delay.

That standard inversion implicitly assumes deaths are perfectly ascertained; here it is generalised
through the coherence identity, which keeps the two metrics tied together instead of set
independently:
`c_true = D_true/C_true = CFR_adj · ρ_C/ρ_D`  ⇒  **`ρ_C = (c_true / CFR_adj) · ρ_D`**.

**(b) Capture–recapture and burial-swab benchmarks** (external, cited; used as plausibility checks
and as priors on mechanism, never as inputs):
- **Gignoux E, et al. Emerg Infect Dis 2015;21(12):2265–7** (Montserrado County, Liberia,
  1 Jun–14 Aug 2014): two-source Chapman CRC, 227 MoHSW records + 99 ETU records with 25 in both =
  **301 unique → 876 (95% CI 608–1,143)**, a **2.91× undercount (CI 2.02–3.80×)**.
  <https://pmc.ncbi.nlm.nih.gov/articles/PMC4672419/>
- **Rothstein JD, et al. Emerg Infect Dis 2021;27(12)** (unilist CRC, Beni Health Zone, DRC,
  2018–2020): contact-tracing sensitivity **99% (95% CI 0.99–0.99)** for case-patients with *any*
  contacts but **49% (0.43–0.55)** for case-patients with *infected* contacts.
  <https://wwwnc.cdc.gov/eid/article/27/12/20-4958_article>
- **[NEW this run] Dalziel BD, Lau MSY, Tiffany A, McClelland A, Zelner J, Bliss JR, et al.
  "Unreported cases in the 2014-2016 Ebola epidemic: Spatiotemporal variation, and implications for
  estimating transmission." PLoS Negl Trop Dis 2018;12(1):e0006161**
  (<https://journals.plos.org/plosntds/article?id=10.1371/journal.pntd.0006161>). This is the
  closest published analogue to the DRC death channel because it uses **exactly the same
  measurement**: 6,491 Safe and Dignified Burial records with post-mortem swab results, Sierra
  Leone, Oct 2014–Apr 2015. Estimated reporting rates ran **0.27–0.68 by district early in the
  epidemic (capital 0.68, CI 0.45–0.73) and converged to ≥0.83 by late March 2015**, ~6 months in.
  It fixes both the **level** (a functioning SDB-swab channel plateaus well below 1 but well above
  0.5) and the **trajectory** (it improves over months) for `ρ_out`, and it warns that
  transmission estimates corrected for dynamic underreporting diverge materially from uncorrected
  ones. DRC is ~3.5 months in, so the early-to-middle part of that trajectory is the relevant band.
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
already inside `ρ_out` — but it fixes the scale: even a well-run response leaves ~4–5% of its
recorded total outside the confirmed count, and this response's post-mortem swab coverage
(63% of Ituri death alerts) is nowhere near that.

**(f) Monte Carlo.** 800,000 joint draws over all inputs (seed 20260825). The external
stated-detection estimate enters as an **importance-weighting likelihood** on ρ_C so that ρ_C and
ρ_D stay jointly coherent through the identity. Uganda uses a component-accounting route instead
(§5) because the CFR route is uninformative at n = 20 (2 deaths in 20 cases gives an exact binomial
95% CI of 1.2%–31.7%, spanning the whole benchmark).

**(g) Prior elicitation.** Priors are elicited as (median, 5th, 95th) with **asymmetric** intervals,
sampled as a **two-piece ("split") normal** on the logit/log scale so the median and *both* stated
bounds are reproduced exactly. All 11 bounded priors verified in the self-check (max deviation
< 0.0004 on probabilities, < 1% relative on positive-support priors).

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
| **Outside-network death share `f`** | INSP national community/ETC split of confirmed deaths, day by day: 30/23 (16 Aug), 29/13 (17), 35/21 (18), 23/17 (19), 18/23 (20), 27/22 (21), 23/13 (22) — **pooled 185/317 = 58.4%**, against 228/362 = 63.0% pooled 9–15 Aug. WHO (16 Aug) gives the six-week average as ~**162 community and 98 facility deaths per week = 62.3%**, "approximately 60%". WHO cumulative observed share was 55.4% at 2 Aug; carrying the daily splits forward gives a **cumulative observed share ≈ 0.575** at the anchor. RFI (23 Aug) independently says ">60% cumulative". WHO's definition matters: a "community death" is any death **outside a designated Ebola treatment facility, including in another non-Ebola health facility** | `context_summary.json` idx 141; `spread_summary.json` row 0; `effectiveness_summary.json` idx 12 | **0.640**, 90% [0.550, 0.730] **[CHANGE vs 8-18: 0.65 → 0.640]**. The observed share is a *lower* bound on the true `f` (because ρ_out < ρ_etc, missed deaths are disproportionately outside), so the median sits above the pooled 58.4% and near WHO's six-week 62.3%. Two consecutive weeks of decline in the weekly share is the clearest improving death-channel signal in the run |
| **In-network death capture `ρ_etc`** | Ituri counts its treatment-centre deaths individually (**206** of them "to be allocated" **by health zone** on 20 Aug, up from 187 on 19 Aug and 130 on 15 Aug — a mapping gap, not a counting gap); North Kivu tracks intra-treatment-centre mortality patient-by-patient; bed occupancy and exits are reconciled daily in every province (Ituri 528/965 beds on 22 Aug, North Kivu 167/206, Haut-Uélé 72/130, Tshopo 4/14) | `context_summary.json` idx 17; `pharma_summary.json` idx 3 | **0.955**, 90% [0.895, 0.990] (unchanged). Small residual loss: **14 patients absconded from Ituri CTEs on 21 Aug** (10 at Sota for lack of food), 19 patients received no food support on 21 Aug and 25 on 22 Aug, and three isolated alerts absconded overnight at Poko (Bas-Uélé) on 18 Aug |
| **`ρ_out`** — direct route | Ituri **post-mortem swabs per death alert**: 58/85 (17 Aug), 56/103 (18), 62/82 (19), 45/82 (20), 60/93 (21) — **pooled 281/445 = 63.2%**, against 380/583 = 65.2% pooled 8–14 Aug. **SDB completion over the same days 364/445 = 81.8%**, up from 80.1%. Swab *failures* are logged explicitly: 15 (17 Aug), 6 (18), 13 (19), 15 (20), 16 (21), 12 (22) | `npi_summary.json` idx 4 | Recent-period central ~**0.63**, **slightly down** while burial completion is slightly up |
| **`ρ_out`** — cumulative weighting | The estimand is **cumulative**. **999 of the 2,642 cumulative deaths (37.8%)** accrued on or before 20 Jul under a worse regime (~0.54), 62.2% after (~0.64) ⇒ `0.378×0.54 + 0.622×0.64 = 0.602` | repo series; `npi_summary.json` idx 4 | The recent-regime weight has risen from 57.0% to 62.2% in a week, which is what keeps this route flat despite the swab ratio easing |
| **`ρ_out`** — cumulative internal-consistency route | Inverting `g = f·ρ_out /[f·ρ_out+(1−f)·ρ_etc]` on the **cumulative** observed share `g ≈ 0.575` at f = 0.640: `ρ_out/ρ_etc = [g/(1−g)]·[(1−f)/f] = 1.3529 × 0.5625 = 0.7610`, so with ρ_etc = 0.955, **ρ_out ≈ 0.727** | `context_summary.json` idx 141 + repo series | Independent of the swab ratios; sits well above the other two routes and is what pulls the median up |
| **`ρ_out`** — floor, coverage gaps and the external benchmark | Mongbwalu retrospective review, 1 Apr–14 May 2026: 256 records, **57 hospital deaths**; five health-area nurses surfaced **45 further community deaths never notified** ⇒ notification rate 57/102 = **0.559** at outbreak onset. Against the recent period: **Bas-Uélé is the worst case in the country** — a ring opened at Buta on 17 Aug produced **no SDB because the relatives had removed the body**, and on 19 Aug the single death alert at Likati general referral hospital produced **neither a post-mortem swab nor an SDB** because of family opposition; decontaminations blocked by resistance at Buta on 18, 21 and 22 Aug. **Burial teams are being physically attacked**: a swabbing team member cut with a machete at Kyaghala (Butembo) on 17 Aug; an SDB team attacked in the Bunji health area at Kasanga Tuha (Beni) on 19 Aug leaving several injured and **one probable death**; a team wounded and vehicles vandalised at Mungamba (Irumu); a Ugandan Red Cross convoy attacked in Ituri on 17 Aug; two volunteers injured at a Haut-Uélé burial on 18 Aug; two ambulances burned at Aru; the Red Cross reported **nine volunteers injured** by 24 Aug. Persistent burial refusals at Bambu, Mambasa, Nia-Nia, Fataki, Mandima, Nyankunde, Rwampara, Aru, Komanda; a response team **chased with machetes** at Kilo on 22 Aug. Rumours that the body bag "does not open the way to heaven" (Kyondo, 20 Aug). **External benchmark:** Dalziel 2018 puts the same SDB-swab channel at 0.27–0.68 early and ≥0.83 by ~6 months in Sierra Leone | `context_summary.json` idx 13, 195, 198, 200; `npi_summary.json` idx 4; `acceptance_summary.json` idx 38; `other_findings_summary.json` idx 36 | **Median 0.610, 90% [0.450, 0.780]** **[CHANGE vs 8-18: 0.60 → 0.610]**. The alert denominators are **all-cause death alerts**, so these ratios bound capture *given an alert*; the never-alerted clandestine-burial fraction is outside the measure entirely, which is what the lower tail carries. The Dalziel trajectory is what justifies nudging up rather than down despite the assault wave |
| **Residual national reporting loss `resid`** | Pillar reporting is incomplete and uneven and **INSP says so itself**: IPC reporting covered only **9 of Ituri's 14** health zones on 16–18 Aug and **6–7 of North Kivu's 12** on 17, 18, 19, 20 and 22 Aug; three Haut-Uélé zones transmitted no IPC data on 17 Aug; **Haut-Uélé transmitted no alert data at all on 19 Aug**, so the national alert table covered five provinces; the point-of-entry table covered only three provinces on 20 and 21 Aug; the security pillar received nothing from four provinces on 18 Aug; community-feedback reporting fell to **19% of affected zones against 23%**; and on **22 August eight of Ituri's health zones did not transmit contact-follow-up data**, the province's denominator collapsing from 13,629 to 6,940. Retrospective corrections continue: Tshopo +1 case (19 Aug), Haut-Uélé +1 (22 Aug), 206 Ituri ETC deaths unallocated by zone. INSP's standing footnote since 25 May: **"deaths among confirmed cases are underestimated because diagnostic confirmation is late"** | `context_summary.json` idx 194, 17 | **0.922**, 90% [0.845, 0.985] **[CHANGE vs 8-18: 0.92 → 0.922]** — a whisker better, because Bas-Uélé is now inside the reporting stream (contact follow-up 18.6% on 17 Aug → 59.5% on 19–20 Aug; Buta hospital IPC score 32% → 61.6%) even as pillar completeness elsewhere eroded |
| **`pre_D` — pre-declaration block** | Two in-repo-cited analyses disagree. (i) WHO (10 Aug) dates the start to **February 2026** on genomic sequencing, early cases misattributed to malaria and typhoid, testing focused on the Zaire species; INRB BEAST **tMRCA 8 Mar 2026 (95% HPD 1 Feb – 5 Apr)**, doubling time 11.7 d; US CDC back-inferred a spillover date of 19 Feb. (ii) A medRxiv back-calculation (Verheyden & Mudogo, 12 Aug 2026) places transmission onset at **19 April 2026 (95% HDI 9–27 Apr)** with only **4–13 circulating cases at the 5 May alert and ~20–38 by the 15 May declaration** | `other_findings_summary.json` idx 22; `flexible_summary.json` idx 0, 1, 4, 87 | **0.972**, 90% [0.935, 0.993] **[CHANGE vs 8-18: 0.970 → 0.972]** — mechanically a little smaller each week, because exponential growth back-loads cumulative incidence (see below) |

**Sizing `pre_D` / `pre_C` honestly.** The February-start finding matters epidemiologically —
routine surveillance and laboratory triage failed for ~3 months — but its *arithmetic* contribution
to the **cumulative** undercount is small and shrinking. From tMRCA 8 Mar to the 15 May declaration
is 68 days = 5.8 doublings at 11.7 d; from tMRCA to the 22 Aug anchor is 167 days = 14.3 doublings,
so pure phylodynamic back-extrapolation puts the pre-declaration block at
`2^5.8 / 2^14.3 ≈ 0.3%` of the total (0.4% a week ago). In-repo evidence pushes it up (Mongbwalu's
45 unnotified community deaths for 1 Apr–14 May, against 4 confirmed deaths *nationally* on 14 May;
a preprint citing an unpublished retrospective investigation with >500 suspected events from
mid-January) and the back-calculation pushes it down. Net: a **few per cent**, larger for deaths
(the review documented unnotified *deaths* specifically) than for cases ⇒ `pre_D` 0.972,
`pre_C` 0.977. Removing the block entirely moves the death factor 1.52 → 1.48 and the case factor
2.08 → 2.03 (§7), so it remains a real but second-order lever.

**Arithmetic at the medians:** `(1−0.640)·0.955 + 0.640·0.610 = 0.3438 + 0.3904 = 0.7342`;
`× 0.922 = 0.6769`; `× 0.972 = 0.6580`. Monte Carlo median (unweighted) **0.6584**; after the joint
external weighting (which correlates ρ_D with ρ_C through the identity) the posterior median is
**ρ_D = 0.639** (factor 1.56).

### 4b. Cases (ρ_C)

Delay-adjusted CFR from `2026-08-25_underreporting-full_cfr-deconvolution.py`
(90 sitrep anchor rows, 2026-05-14 → 2026-08-22, interpolated to a daily grid and differenced;
the repairs of §2a applied):

| delay mean (sd) | u_T | CFR_adj as-reported | CFR_adj de-harmonised |
|---|---|---|---|
| 3 (2.5) | 0.9505 | 0.5041 | 0.5041 |
| 4 (3.0) | 0.9345 | 0.5127 | 0.5127 |
| **5 (4.0)** | **0.9181** | **0.5219** | **0.5219** |
| 6 (4.5) | 0.9018 | 0.5313 | 0.5313 |
| 8 (6.0) | 0.8695 | 0.5511 | 0.5509 |
| 10 (7.0) | 0.8374 | 0.5722 | 0.5717 |

Central **CFR_adj = 0.5219**, full range 0.504–0.572; carried as split-lognormal (median 0.5219,
5–95% 0.500–0.578). Sanity: it sits between the crude 0.479 and the resolved-case upper bound
0.688. ✔ **[CHANGE vs 8-18: 0.5255 → 0.5219]** — a small *fall*, and for an instructive reason:
the crude CFR rose again (0.470 → 0.479) but `u_T` rose faster (0.894 → 0.918) because daily
confirmations **decelerated** from ~93/day over 9–15 Aug to ~81/day over 16–22 Aug (76, 84, 103,
81, 85, 83, **55**), so a larger share of the series now has a resolved outcome. The severity signal
is essentially unchanged.

| Signal | Value at/near the anchor | Source | Direction / magnitude |
|---|---|---|---|
| **Elevated delay-adjusted CFR vs benchmark** (primary) | `CFR_adj = 0.5219` (0.500–0.578) against a BDBV benchmark of **25%–51%** | benchmark: `flexible_summary.json` idx 24 | Still **above the top** of the benchmark ⇒ missed milder cases. Unchanged in substance from last week |
| **`c_true` internal anchor** — best-ascertained subgroup | **WHO consolidated data as of 16 Aug: 155 confirmed health-care-worker infections with 45 deaths ⇒ crude CFR 29.0%**, against a national crude of 47.4% on the same date (Africa CDC gives 158 HCW cases). The Ituri frontline register's last full breakdown (5 Aug) was 141 confirmed, 43 deaths, 71 recovered, 24 hospitalised ⇒ crude 30.5%, **resolved-case 43/114 = 37.7%**. WHO notes some HCW infections were community-acquired | `context_summary.json` idx 1 | Health workers are the subgroup with near-complete case ascertainment (occupational monitoring, testing on symptom onset, earliest care) and their **29–38%** CFR sits far below the national confirmed 47.9%. `c_true` median **0.38**, 90% [0.28, 0.50] (unchanged). The fresher WHO crude of 29.0% supports the lower half; the resolved-case 37.7% supports the median |
| **External stated detection rate** (likelihood) **[KEY CHANGE]** | **Africa CDC's Yap Boum, quoted in AP copy carried by The Canadian Press (21 Aug 2026): only "30 to 40 percent of cases have been detected", which the wire glosses as the outbreak being "three times the currently known size".** The earlier WHO statements — DG "more than double" (Al Jazeera 25 Jul) and "two to four times" (STAT/AP 22 Jul) — are now a month stale | `other_findings_summary.json` idx 1 | **[CHANGE vs 8-18]** Last week the only external anchor was the 24–27-day-old WHO 2–4×, carried at median 2.8 with 90% [1.70, 4.80]. There is now a **specific, one-day-old, Africa-CDC-attributed detection rate of 0.30–0.40** (factor 2.5–3.3) that is *narrower than and inside* the WHO range but centred **below** the CFR route. Carried as a split-lognormal on the factor, median **2.85**, 90% **[1.85, 4.60]** — the band is deliberately wider than the union of the two statements because an official's stated range is not a credible interval. **This is the single largest mover of the week and the whole of the case-factor deterioration** |
| **Contact identification — the binding gap** | Africa CDC states outright that the published follow-up rate "**overstates true coverage**": it expects **40–60 contacts per case**, i.e. 78,000–118,000 for the 1,958 cases of the three weeks to 10 Aug, against ~8 listed per case then. Recomputing on 21 Aug's listed total: **23,492 contacts listed for the 1,784 cases of the previous three weeks (5,458 − 3,674) = 13.2 per case ⇒ 22–33% of expected**, against 14.0 per case (23–35%) a week ago. AP (21 Aug) gives **16% of expected** and says **<10% of cases come from known contacts** against a 90–95% control benchmark; Al Jazeera (24 Aug) says tracing improved "from 30% in June to more than 85%", which is the *listed-contact* denominator, as is the DRC Ministry of Communication's 85.5% X post of 20 Aug | `context_summary.json` idx 180, 18; `other_findings_summary.json` idx 0 | **Flat to marginally worse** (14.0 → 13.2 contacts per case) and still an order of magnitude short of the Rothstein benchmark (99% CRC sensitivity for case-patients with any contacts). The two denominators remain unreconciled by any source, so the stream is used **directionally** |
| **Contact follow-up on its own denominator** | 84.1% (17 Aug), 84.0% (18), 82.9% (19), **85.5% (20)**, 84.4% (21), 83.4% (22). Provincial spread at 22 Aug: Tshopo 100%, Ituri 85.8%, North Kivu 82.2%, Haut-Uélé 77.9%, **Bas-Uélé 53.4%**. WHO's 100-day statement (24 Aug) reports follow-up improving from 9% in the first week to **84% as of 18 Aug** | `context_summary.json` idx 18; `flexible_summary.json` idx 36 | Used **directionally only**: Africa CDC itself says this denominator is the wrong one. Haut-Uélé recovered from 56.6% to 77.9% and Bas-Uélé from 18.6% to 53.4% over the week — genuine but from a very low base |
| **Testing — net genuinely widening, positivity now falling** **[CHANGE vs 8-18]** | Ituri samples analysed / positives: 248/63 (16 Aug, 25.4%), 287/52 (18.1%), 307/82 (26.7%), 265/56 (21.1%), 344/63 (18.3%), 389/62 (**15.9%**), 173/35 (20.2%) — **pooled 413/2,013 = 20.5%**, against ~319/1,157 = 27.6% over 12–15 Aug. National daily volumes 420–520. WHO's 100-day statement (24 Aug) records **19 laboratories with capacity above 3,000 samples/day**, up from a single site | `npi_summary.json` idx 5; `flexible_summary.json` idx 36 | **Positive.** Last week volumes rose but positivity did not fall, which is what a *selective* expansion looks like. This week Ituri positivity fell ~7 points on rising volumes — the signature of a genuinely widening net. This is the main countervailing signal against the external detection estimate, and it is why the posterior sits above 0.35 rather than at it |
| **Provincial CFR heterogeneity** | WHO (16 Aug): crude CFR **70.5% in North Kivu** against 44.1% Ituri and 45.3% Haut-Uélé; the province holds 16.7% of cases but 24.0% of deaths over the last 21 days; health-zone ratios **85.6% Butembo, 75.8% Beni, 68.1% Katwa** against 29.8% Bunia, 38.9% Rwampara, 49.9% Mongbwalu. INSP (20 Aug): North Kivu 68.1%, Ituri 44.5%, Haut-Uélé 45.5%, Tshopo 53.3%, South Kivu 33.3%, national 47.6%. WHO judges the variation "indicates that mortality is not explained by transmission intensity alone" and calls for assessment of case detection, timeliness of presentation, community deaths and access | `context_summary.json` idx 95 | The ~24-point NK–Ituri gap **narrowed slightly** (26 → 24 points) but WHO now states the ascertainment reading explicitly. A medRxiv beta-binomial analysis (30 Jul) concludes health-zone CFRs "index surveillance heterogeneity, ascertainment and administrative reporting rather than biological severity" — which is how this signal is used |
| **Geographic expansion into worse-ascertained ground** | Two new health zones in the anchor week: **Viadana (Bas-Uélé, 18 Aug)** and **Mutwanga (North Kivu, 21 Aug)** ⇒ 57 of 151 zones. Bas-Uélé has **no ambulance for the response** on any day 17–22 Aug, an IPC pillar "with no means of movement at all", pre-stockouts of gloves and gel across the six-to-seven western/northern health zones, no medicine pre-positioned for supportive treatment, and a Buta treatment centre with no water connection. WHO (16 Aug) names Gombari, Lubero, Bafwasende, Kabondo, Tshopo, Wanie-Rukula and Buta as zones reporting for the first time | `spread_summary.json` rows 67, 69, 71, 72; `context_summary.json` idx 196 | The growth front remains the least-ascertained ground. **Downward** |
| **Care-seeking and access barriers** | Perceived poor quality of care driving refusal of hospitalisation (a Boma Mangbetu family, 20 Aug); persistent rumours at the points of entry of Ituri, Tshopo and Haut-Uélé that "money is being sought in the name of Ebola", that "the water is contaminated by the health workers" and that "the disease does not exist" (21 Aug); "the virus was fabricated by the White man" (Tshopo); "the MRP vaccine is a remedy against Ebola" (Beni); **14 abscondments from Ituri CTEs on 21 Aug, 10 of them at Sota for lack of food**; comorbidities and obstetric complications "insufficiently taken in charge"; 7 of Ituri's 127 admissions on 16 Aug arrived at an advanced stage of disease. A nationwide GeoPoll survey (1,497 respondents, fieldwork to 16 Aug) finds **88% stated acceptance of trained burial teams** — in sharp contrast to observed behaviour in the outbreak zones, and the gap is itself the signal | `context_summary.json` idx 199, 200, 201, 202, 203, 197, 141; `pharma_summary.json` idx 3; `acceptance_summary.json` idx 43, 1 | All push ρ_C down and widen the case–death gap: a death is a visible event attached to an alert/burial pipeline; a surviving mild case leaves no trace |
| **Mobility corroboration** | **Mutwanga**, newly affected on 21 Aug, is one of the seven DRC health zones with a cross-border point of entry into Uganda and carries **1,047 mean daily passengers** through Mpondwe — second only to Kamango/Busunga (1,308/day). Flowminder/Vodacom short-trip outflow from the Mongbwalu epicentre still concentrates on **Lita (21.6% of the cohort), Nizi (16.3), Bambu (12.0), Kilo (7.4), Nyankunde (6.8)** — the same zones where burial resistance and swab failures are logged repeatedly (Bambu, Nizi, Kilo, Fataki, Nyankunde all appear in the 20–22 Aug refusal lists) | `data/raw/bdbv2026_mobility_data/data/cross-border-movements/processed/cross_border__poe_passengers__static.csv` (Imperial MRC GIDA, 18 May 2026); `.../flowminder_short_trips/raw/short_trips_destination_rankings.csv` | Context: exposure flows and ascertainment weakness coincide, and the outbreak has now reached the highest-volume North Kivu crossing toward Uganda. Not an input |
| **Counter-signal: incident death-to-case ratio** | 7 days to 22 Aug: cases +569, deaths +317 ⇒ **0.557**; 7 days to 15 Aug: +736/+409 ⇒ 0.556; 7 days to 8 Aug: 0.562 | repo series | **Flat for a third week.** The deterioration implied in early August has not extended. Held in the tails, not the median |
| **Count harmonisation / classification** | The 22 Jul integration raised cases 2,536 → 2,905 (+14.5%). Since then the corrections have been single-unit: Tshopo +1 (19 Aug), Haut-Uélé +1 (22 Aug). WHO (26 Jul) had attributed 272 of 839 weekly cases and 174 of 470 weekly deaths to retrospective reconciliation; no comparable batch has appeared since | `context_summary.json` idx 17 | Backfill/classification channel, deliberately anchored **31 days clear** of the harmonisation |

**Arithmetic:** CFR-route `ρ_C = (0.38 / 0.5219) · 0.6580 · (0.977/0.972) = 0.7281 · 0.6580 · 1.0051
= 0.4815` at the medians (MC median 0.4734). Pooling the external 30–40%-detected likelihood pulls
it to a posterior median **ρ_C = 0.420** (factor 2.38).

**Coherence check.** Implied eventual true CFR `= CFR_adj · ρ_C/ρ_D = 0.5219 · 0.420/0.639 = 0.343`
— comfortably inside the 25–51% BDBV benchmark, between the WHO health-worker crude (0.290) and the
Ituri register resolved-case CFR (0.377). ✔ The ratio of the *implied totals to date*
(4,135/13,129 = 0.315) is lower, as it must be: **1,672 of the 5,514 confirmed cases have no
recorded outcome yet** (outcome-known share 0.697), so deaths-to-date ÷ cases-to-date is
right-censored below the eventual CFR. ✔

### 4c. Implied corrected totals (context only — not the deliverable)

- Cases: 5,514 / 0.420 ≈ **13,130** (90% ≈ 9,980 – 17,520)
- Deaths: 2,642 / 0.639 ≈ **4,135** (90% ≈ 3,510 – 5,000)

Consistency with the death mechanism: 4,135 true deaths × 0.640 outside-network ≈ 2,646, of which
2,642 × 0.575 (cumulative observed outside share) ≈ 1,519 are captured ⇒ implied
**ρ_out ≈ 0.574**, inside its 90% prior and between the cumulative-weighted (0.602) and
Mongbwalu-floor (0.559) routes. ✔
For scale only, these sit above the WHO stochastic SEIRD central scenario (~8,210 cases by
September 2026; Chamla et al., *Lancet Infect Dis* 2026) and below the US CDC branching-process
20%-isolation scenario (65% of simulations ≥20,000 cases by 22 Aug; *MMWR* 2026;75(22)) — both
recorded in `flexible_summary.json` idx 4, 5. Neither was used as an input.

---

## 5. Uganda — signal by signal

**Status.** Uganda's MoH declared the outbreak **over on 28 July 2026**; the repo carries
`status: ended` with the last confirmed case on **21 June 2026** and 0 active contacts. Africa CDC
briefs Nos. 74–83 repeat the same 20/2/18 as **historical** continental totals only, explicitly
excluded from DRC operational indicators. The estimate is therefore the **final** cumulative
ascertainment of a closed 20-case chain, not a live nowcast.
`other_findings_summary.json` idx 10 records that outlets give **incompatible accounts of the
42-day rule** (Al Jazeera: completed, counted from the 16 June discharge of the last locally
infected patient; Xinhua: an early declaration justified on epidemiological grounds after the
16 July discharge; earlier reporting implied a countdown ending ~27 August). If the declaration was
early, a late undetected chain is marginally more possible — carried in the lower tail of ρ_C.
`effectiveness_summary.json` idx 9 records containment as `working`.

Component accounting is used because the CFR route is uninformative at n = 20:

`T_C = 20 + p_prob + U_C`, `T_D = 2 + p_prob + U_C·cfr_u`, `ρ_C = 20/T_C`, `ρ_D = 2/T_D`.

| Component | Value | Evidence | Source |
|---|---|---|---|
| **`p_prob`** — probability WHO's **1 probable case / 1 probable death** is a true BDBV case-and-death | **0.70**, 90% [0.30, 0.96] (unchanged) | WHO's weekly external situation report **12 (data to 2 Aug 2026)** — still the newest Uganda record in repo — puts Uganda at **20 confirmed + 1 probable case and 2 confirmed + 1 probable death: 21 cases, 3 deaths, CFR 14.3%**, carried consistently by WHO since 30 May across a dozen weekly reports, while the MoH dashboard and Africa CDC report only the confirmed 20/2. The repo records that **"all suspected cases in Uganda were reclassified following investigation, so only confirmed and probable cases are reported"** — which argues the probable survived investigation. Because the same person is one case *and* one death, one probable event is 1/21 of the case total but **1/3 of the death total** | `spread_summary.json` rows 5, 6; `context_summary.json` idx 17 |
| **`U_C`** — symptomatic BDBV infections never captured by any channel (undetected importations) | split-lognormal, median **2.40**, 90% [0.30, 7.50] **[CHANGE vs 8-18: 2.6 → 2.40]** | *For a small U_C:* all **831/836** contacts identified since outbreak start completed 21-day follow-up, 0 remaining; **594/604 alerts verified (98.3%)**; the dashboard's newest row (28 Jul) gives **3,525 persons tested** — up from 2,482 a week earlier — for a **cumulative positivity of 20/3,525 = 0.57%**, against Ituri's 20–31%; 4 operational labs including mobile labs at Bwera and Arua with <24 h turnaround; >3,028 village health team members trained across 19 high-risk districts. Kaseya (7 Aug): Uganda averaged **>40 contacts listed per patient against ~8–13 in DRC**. **[CHANGE vs 8-18]** a further week has elapsed — now **65 days since the last confirmed case, 47 since the last discharge and 28 since the declaration**, all well beyond the 42-day window — with no re-introduction detected anywhere in Uganda and ~1,000 additional negative tests. That is weak but accumulating evidence against a missed chain. *For a non-zero U_C:* 7 points of entry carried **4,357 passengers/day into Uganda** pre-closure (Kamango 1,308, Mutwanga 1,047, Mahagi 593, Aru 566, Ariwara 448, Boga 264, Binza 131) against only **2,105 inbound travellers** logged cumulatively; reported non-compliance with the border-market closure; case 2 was **treated for suspected malaria** before recognition — a channel now shown to have operated in DRC too; modelled syndromic screening lets **~73%** of infected travellers through; the last case was a **truck driver** on the DRC–Uganda corridor; DRC transmission has now reached **Mutwanga**, the Mpondwe crossing zone itself, and continues in Mahagi/Aru/Ariwara; 19 Ugandan genomes show **two sub-groups** (low confidence); minor count inconsistencies (831 vs 836 contacts; 5 vs 6 local cases) | `numerical_data_uganda_numerical_values.csv`; `effectiveness_summary.json` idx 9; `npi_summary.json` idx 14, 16, 54, 60; `spread_summary.json` rows 5, 72; `data/raw/bdbv2026_mobility_data/data/cross-border-movements/processed/cross_border__poe_passengers__static.csv` (Imperial MRC GIDA, 18 May 2026); `acceptance_summary.json` idx 10; `flexible_summary.json` idx 15, 21 |
| **`cfr_u`** — CFR among the never-captured pool | **0.15**, 90% [0.04, 0.35] (unchanged) | Enriched in survivors by construction: nationwide **enhanced mortality surveillance with swabbing of non-trauma deaths** ran throughout (184 non-trauma deaths / 40 samples by 27–29 May; **456 / 212 (46%)** by 7 Jun; continuing nationwide through 26 Jul), so a death in an otherwise-undetected case had roughly a coin-flip chance of being swabbed and would then have become confirmed | `npi_summary.json` idx 54 |

**Results:** **ρ_C = 0.868** (factor 1.15, 90% 1.05–1.41), **ρ_D = 0.661** (factor 1.51, 90%
1.25–2.10). Implied true totals ≈ **23.0 cases** and ≈ **3.0 deaths**; implied true CFR
**13.1%**, against the reported 10.0% and WHO's own including-probable **14.3%** — a tight
consistency check. ✔ With only 2 reported deaths the death estimand is coarse and must be read as
a rate, not a count.

`reporting_rate = 1.0` is **not** reported for Uganda despite excellent surveillance metrics,
because the porous informal border, the malaria-misdiagnosis channel, the weakness of syndromic
screening and the unresolved probable case all leave real residual undercount. The 90% upper bound
on ρ_C is 0.955, not 1.0.

**Note on the Mutwanga signal.** DRC transmission reaching Mutwanga on 21 August raises Uganda's
*prospective* re-importation risk sharply — it is the DRC zone serving Mpondwe, 1,047 passengers a
day. It does **not** raise the undercount of the *closed* Ugandan chain, which is what this row
estimates, so it is recorded here and not priced into ρ_C.

---

## 6. Why cases and deaths differ, and why the two countries differ

- **Within DRC**, deaths (factor **1.56**) are better ascertained than cases (factor **2.38**)
  because a death is a discrete, visible event attached to an operating alert/SDB/post-mortem-swab
  pipeline (63% swab coverage of Ituri death alerts pooled over 17–21 Aug, 82% SDB completion,
  near-complete capture inside the treatment network), whereas a surviving mild or moderate case
  leaves no trace when **only 22–33% of the contacts that should exist are ever listed**, fewer
  than 10% of cases come from known contacts, primary care is avoided, patients abscond from
  treatment centres for lack of food, and two more health zones — one of them in a province with no
  ambulance at all — entered the outbreak in the anchor week. That asymmetry is exactly why the
  delay-adjusted CFR (0.522) sits *above* the 25–51% benchmark while the best-ascertained subgroup
  in the outbreak (health workers, WHO 16 Aug) runs at **29.0%**.
- **Within Uganda the ordering reverses**: cases (factor **1.15**) are better ascertained than
  deaths (factor **1.51**). This is not a broken death-surveillance system — it is small-number
  arithmetic on a documented classification gap. WHO's own count carries one probable death that
  the confirmed series excludes, and one event is **1/3 of a 3-death total but only 1/21 of a
  21-case total**. The undetected-importation channel loads almost entirely onto cases, because
  those importations skew towards recovery and any death among them faced a ~50% chance of being
  caught by nationwide non-trauma-death swabbing.
- **Between countries**, DRC's gap comes from loss of surveillance control in an insecure,
  displacement-affected epicentre that is still adding provinces and zones; Uganda's much smaller
  *case* gap comes only from undetected *importations* across a porous border, since everything
  that entered Ugandan surveillance was tracked to completion at >40 contacts per patient. The
  near-equality of the two death factors (1.56 vs 1.51) is a coincidence of very different
  mechanisms.
- **[CHANGE vs 8-18] Net movement: the case channel got worse and the death channel did not, and
  this week the reason is entirely external.** Every *internal* signal this week was flat or
  better: the community share of confirmed deaths fell 63.0% → **58.4%**, SDB completion rose
  80.1% → **81.8%**, the better-swab regime now covers 62.2% of all cumulative deaths, Ituri test
  positivity fell 27.6% → **20.5%** on rising volumes (the first genuinely-widening-net signature
  of the outbreak), daily confirmations decelerated from ~93 to ~81 a day, `CFR_adj` eased
  0.5255 → **0.5219**, Bas-Uélé entered the reporting stream, and the incident death-to-case ratio
  was flat for a third week. The internal CFR route accordingly *improved*: unweighted MC ρ_C
  0.464 → **0.473**, ρ_D 0.649 → **0.658**.
  What moved the published number is the arrival of **a specific, one-day-old external detection
  estimate from Africa CDC — 30–40% of cases detected — that is materially lower than the internal
  route and much sharper than the month-old WHO 2–4×**. It pulls ρ_C from 0.473 to **0.420**, and,
  because the coherence identity ties the two metrics, it pulls ρ_D back from 0.658 to **0.639**,
  cancelling the internal improvement almost exactly. So:
  * *Improving:* community death share **58.4%**; SDB completion **81.8%**; Ituri positivity
    **20.5%** on 420–520 samples/day nationally; 19 laboratories with >3,000 samples/day capacity;
    `CFR_adj` **0.5219**; Haut-Uélé follow-up 56.6% → **77.9%** and Bas-Uélé 18.6% → **53.4%**;
    NK–Ituri CFR gap 26 → **24** points.
  * *Worsening or newly recognised:* an **explicit 30–40% detection estimate from Africa CDC**;
    contacts listed per case 14.0 → **13.2**; Ituri swab/alert ratio 65.2% → **63.2%**; a **wave of
    physical attacks on burial and swabbing teams** across three provinces (machete injuries at
    Butembo, several injured and one probable death at Beni, ambulances burned at Aru, nine Red
    Cross volunteers injured); **two new health zones**, including Mutwanga on the Mpondwe corridor;
    Bas-Uélé with no ambulance, blocked decontaminations, a body removed by relatives before any
    SDB and a death alert that produced neither swab nor burial; **eight Ituri health zones failing
    to transmit contact data on the anchor day itself**; 14 abscondments from Ituri CTEs for lack
    of food.
  **Better detection of deaths is not the same as better detection of cases; and this week an
  external estimate outweighed a week of genuine internal improvement.**

## 7. Sensitivity (from `2026-08-25_underreporting-full_model.py`)

One-at-a-time swings on the deterministic median arithmetic:

| Scenario | ρ_C | factor_C | ρ_D | factor_D |
|---|---|---|---|---|
| **BASE** | 0.482 | **2.08** | 0.658 | **1.52** |
| `c_true` 0.28 (benchmark floor) | 0.355 | 2.82 | 0.658 | 1.52 |
| `c_true` 0.50 (benchmark ceiling) | 0.634 | 1.58 | 0.658 | 1.52 |
| `CFR_adj` 0.504 (3-day delay) | 0.499 | 2.01 | 0.658 | 1.52 |
| `CFR_adj` 0.572 (10-day delay) | 0.439 | 2.28 | 0.658 | 1.52 |
| `f` 0.55 (outside-network share, low) | 0.502 | 1.99 | 0.686 | 1.46 |
| `f` 0.73 (outside-network share, high) | 0.461 | 2.17 | 0.630 | 1.59 |
| `ρ_out` 0.45 (swab floor) | 0.414 | 2.41 | 0.566 | 1.77 |
| `ρ_out` 0.78 (all alerts swabbed) | 0.553 | 1.81 | 0.755 | 1.32 |
| No pre-declaration block (`pre` = 1) | 0.493 | 2.03 | 0.677 | 1.48 |
| `resid` = 1 (no residual reporting loss) | 0.522 | 1.91 | 0.714 | 1.40 |
| **External likelihood dropped entirely (MC medians)** | **0.473** | **2.11** | **0.658** | **1.52** |

Uganda, on its dominant lever (deterministic, `U_C` = 2.40, `cfr_u` = 0.15):

| `p_prob` | ρ_C | factor_C | ρ_D | factor_D |
|---|---|---|---|---|
| 0.30 | 0.881 | 1.14 | 0.752 | 1.33 |
| 0.70 (base) | 0.866 | 1.15 | 0.654 | 1.53 |
| 0.96 | 0.856 | 1.17 | 0.602 | 1.66 |

(The base rows are median-arithmetic values; the CSV carries the MC posterior medians, which differ
slightly because the median of a product is not the product of medians.)

## 8. Main uncertainties

1. **The external 30–40% detection estimate is now the dominant lever on ρ_C, and it is a single
   official's verbal figure.** Dropping it entirely would put ρ_C at ~0.473 (factor **2.11**)
   instead of 0.420 (factor **2.38**) — the largest single-input swing in the run. It is retained
   at full weight because it is one day old, attributed to Africa CDC's own incident-management
   leadership, and consistent in direction with the month-old WHO 2–4×; but it is a stated estimate,
   not a computed one, no method or denominator is published with it, and the wire that carries it
   also carries a 97%-community-death figure that INSP flatly contradicts (§2). Its 90% band is
   deliberately wider (1.85–4.60) than the union of the two statements.
2. **`c_true` for BDBV in 2026 DRC** remains the biggest *internal* lever on ρ_C: moving it from
   0.38 to 0.28 or 0.50 moves the case factor from 2.08 to **2.82** or **1.58**. The 25–51%
   benchmark is a CFR *among ascertained cases* in earlier, better-ascertained outbreaks, so using
   it as the true CFR biases ρ_C upward; this outbreak's far worse care access biases the true CFR
   upward, which cuts the other way. The health-worker anchor now has a fresh crude value (WHO,
   16 Aug: 45/155 = 29.0%) but its **resolved-case** breakdown has been stale since 5 August, and
   health workers get the earliest and best care, so it is a **lower bound** on the population
   true CFR.
3. **`CFR_adj` rests on an assumed delay shape.** No *confirmation*-to-death distribution exists in
   the repo; the gamma shape is assumed and the 3–10 d span moves `CFR_adj` across 0.504–0.572,
   which is propagated. This week the estimate improved partly because growth decelerated (`u_T`
   0.894 → 0.918); if that deceleration is itself a reporting artefact (the 22 Aug day is a
   conspicuous 55 against 81–103 on the six preceding days), `u_T` is overstated and `CFR_adj`
   understated.
4. **`ρ_out` for DRC deaths** is still the weakest-evidenced input and the dominant lever on ρ_D
   (0.45 → 0.78 moves the death factor 1.77 → 1.32). The three routes disagree by a wide margin —
   direct swab ratio 0.632, cumulative-weighted 0.602, consistency inversion 0.727 — and the swab
   ratios have *all-cause* death alerts in the denominator, so they bound rather than measure the
   quantity. Escape without any alert — clandestine burial, a body taken by the family before the
   team arrives, as documented at Buta on 17 August — is repeatedly described and never quantified.
   The Dalziel 2018 benchmark tells us the plateau of this channel is somewhere in 0.6–0.85 for a
   maturing response, which is why the prior is centred at 0.61 with an open upper tail.
5. **The assault wave on burial teams post-dates most of the swab data.** The machete attack at
   Butembo (17 Aug), the Beni attack leaving one probable death (19 Aug) and the Kilo machete
   incident (22 Aug) will depress post-mortem swab coverage in the *following* weeks more than in
   the pooled 17–21 Aug figure used here. If teams stand down or require escorts, `ρ_out` falls and
   the death factor rises. That risk is in the lower tail, not the median.
6. **The outbreak's start date is contested in two directions.** WHO's February 2026 framing
   (genomic; US CDC back-inferred 19 February) and the medRxiv 19 April back-calculation cannot both
   be right, and neither gives a pre-declaration case count. My few-per-cent sizing rests on
   phylodynamic back-extrapolation from in-repo tMRCA and doubling-time estimates, bounded above by
   a single unpublished retrospective line list (>500 suspected events) and below by the
   back-calculation (~20–38 cases at declaration). If a substantial ancestral pre-declaration
   epidemic is later confirmed, both DRC rates fall further.
7. **The two contact-tracing denominators remain unreconciled in value.** Africa CDC states plainly
   that the follow-up percentage "overestimates true contact-tracing coverage"; recomputing on
   21 Aug's listed total gives 22–33% of expected, AP says 16%, Al Jazeera says >85% on the other
   denominator, and the DRC Ministry of Communication posts 85.5%. Africa CDC's 40–60-per-case
   expectation is an operational target, not a measured exposure distribution. The stream is used
   directionally only.
8. **Pillar reporting is deteriorating even as province coverage improves.** On the anchor day
   itself, **eight of Ituri's health zones did not transmit contact-follow-up data** and the
   province's denominator halved; the point-of-entry table covered three of six provinces on 20 and
   21 Aug; the security pillar received nothing from four provinces on 18 Aug. `resid` = 0.922 is a
   judgement about how much of the true national total those gaps hide, and it is not directly
   measurable.
9. **Uganda rests on one probable event.** `p_prob` alone moves ρ_D from ~0.75 (p_prob = 0.30) to
   ~0.60 (p_prob = 0.96). No statistic computed from 20 cases and 2 deaths can discipline this; the
   estimate is surveillance-process evidence plus that one documented classification gap. The
   **Uganda end-of-outbreak declaration date is also contested** (16 June vs 16 July countdown
   start), so it cannot be ruled out that the declaration preceded a full 42-day window. Uganda's
   dashboard has been static for 28 days, so nothing new can move this estimate either way.
10. **The anchor's case count is a repair, not a direct reading of the numeric series.** The CSV row
    for 22 August carries no case value at all; **5,514** is read from the INSP SitRep N°0100
    narration in `spread_summary.json` row 0, corroborated by monotonicity (5,458 on 21 Aug), by the
    sitrep's own arithmetic (55 new + 1 reconciled = +56) and by the matching recovered figure
    (1,200) appearing independently in `pharma_summary.json`. Six other rows in the anchor month
    required similar repairs (§2a). If the repairs are wrong the whole DRC estimate shifts.
11. **Permanent undercount vs backfill.** The 22 Jul harmonisation shows ~20% of the eventual count
    can be pending at any instant. Anchoring 31 days after it, on a row whose one discrepancy is
    explicitly footnoted and reconciled, minimises but does not eliminate the pending share, so a
    modest late-reporting component remains folded into the lower tail of `reporting_rate` rather
    than stripped out.

## 9. Self-check performed

Executed programmatically over the written CSV by
`reasoning/2026-08-25_underreporting-full_selfcheck.py` — **all PASS**:

- Header exactly `forecast_date,anchor_date,country,metric,quantity,median,lo50,hi50,lo90,hi90`;
  no `horizon` / `days_from_anchor` column. **Pass**
- 12 rows total, **6 per country**; `metric` ∈ {cases, deaths}; `quantity` ∈ {reporting_rate,
  underreporting_rate, underreporting_factor}; `forecast_date` = 2026-08-25 on all rows;
  `anchor_date` = 2026-08-22 (DRC) / 2026-07-28 (Uganda) on all rows. **Pass**
- `reporting_rate` ∈ (0,1], `underreporting_rate` ∈ [0,1), `underreporting_factor` ≥ 1 on **every
  value of every row**; no `reporting_rate` median of 1.0. **Pass**
- Ordering `lo90 ≤ lo50 ≤ median ≤ hi50 ≤ hi90` on all 12 rows. **Pass**
- Cross-quantity coherence per (country, metric), **tail-flipped**: `underreporting_rate =
  1 − reporting_rate` and `underreporting_factor = 1/reporting_rate` for the median and **both**
  50% and **both** 90% bounds, within rounding. Guaranteed by construction — the CSV writer rounds
  `reporting_rate` first and derives the two transforms from the *rounded* values. **Pass**
- Decimal places: rates 3 dp, factor 2 dp on every value. **Pass**
- Per-country and per-metric values all differ, with the signed orderings asserted: DRC cases worse
  than DRC deaths; Uganda's ordering reversed; Uganda cases better than DRC cases. **Pass**
- Anchors trace to the in-repo files: the last row of `data/processed/DRC_numerical_data_daily.csv`
  is 2026-08-22 and carries 2,642 / 1,200 in mis-slotted columns; INSP SitRep N°0100's
  5,514 / 2,642 is present in `spread_summary.json` row 0; DRC `status: active` with last confirmed
  case 2026-08-22; Uganda `status: ended` with last confirmed case 2026-06-21; Uganda 2026-07-28 =
  20 / 2 / 3,525 tested. **Pass**
- Every quoted signal ratio recomputed from its constituent counts: community-death share
  185/317 = 0.5836; WHO six-week share 162/260 = 0.6231; Ituri swabs/alerts 281/445 = 0.6315;
  SDB completion 364/445 = 0.8180; pre-20-Jul death share 999/2642 (post-share 1643/2642 = 0.6219);
  cumulative-weighted `ρ_out` = 0.6022; consistency inversion = 0.7268; crude CFR 0.4791;
  resolved-case CFR 0.6877; outcome-known 0.6968; contacts per case 23,492/1,784 = 13.17;
  WHO health-worker crude CFR 45/155 = 0.2903; Ituri register resolved-case 43/114 = 0.3772;
  Uganda cumulative positivity 20/3,525 = 0.0057. **Pass**
- Internal coherence of the implied totals: implied eventual true CFR 0.343 inside the 25–51%
  benchmark; deaths-to-date/cases-to-date 0.315 < 0.343 (right-censoring); back-implied
  `ρ_out` = 0.574 inside its 90% prior; implied Uganda true CFR 0.131 between the reported 0.100
  and WHO's including-probable 0.143. **Pass**
- Prior calibration: all 11 priors reproduce their elicited median and **both** 90% bounds under
  the split-normal (max deviation 0.0004 on probabilities). **Pass**
- Every outbreak figure traces to a file under `data/`; every method or benchmark brought from the
  web carries its citation in §3 (Nishiura 2009 / Epiverse-TRACE `cfr`; Gignoux *EID* 2015;
  Rothstein *EID* 2021; **Dalziel *PLoS Negl Trop Dis* 2018**; Boatemaa *BMC Infect Dis* 2026 +
  CDC *MMWR* 2026 for the 25–51% BDBV CFR benchmark; ECDC CDTR wk 33 for the confirmed/total scale
  check). **Pass**
