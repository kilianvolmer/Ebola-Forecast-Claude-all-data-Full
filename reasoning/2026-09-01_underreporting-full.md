# Underreporting (ascertainment) nowcast — 2026 Bundibugyo virus disease outbreak

**forecast_date:** 2026-09-01 (run context)
**Output CSV:** `forecasts/underreporting/2026-09-01_full.csv` (12 rows = 2 countries × 2 metrics × 3 quantities)
**Scripts:**
`reasoning/2026-09-01_underreporting-full_cfr-deconvolution.py`,
`reasoning/2026-09-01_underreporting-full_model.py`,
`reasoning/2026-09-01_underreporting-full_selfcheck.py`
(intermediate: `reasoning/2026-09-01_underreporting-full_cfr.json`)
**Prior run consulted as a prior, not copied:** `reasoning/2026-08-25_underreporting-full.md`.
Changes against it are flagged **[CHANGE vs 8-25]**.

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
| DRC | cases | 0.420 | 0.375–0.469 | 0.317–0.549 | **2.38** (90% 1.82–3.15) |
| DRC | deaths | 0.645 | 0.600–0.691 | 0.535–0.757 | **1.55** (90% 1.32–1.87) |
| Uganda | cases | 0.872 | 0.821–0.923 | 0.717–0.956 | **1.15** (90% 1.05–1.39) |
| Uganda | deaths | 0.664 | 0.603–0.716 | 0.483–0.802 | **1.51** (90% 1.25–2.07) |

Movement against 8-25: DRC cases 2.38 → **2.38** (flat), DRC deaths 1.56 → **1.55** (a whisker
better), Uganda cases 1.15 → **1.15**, Uganda deaths 1.51 → **1.51**. The DRC case number being
numerically identical to last week's is a coincidence of two offsetting moves, not an unchanged
picture: **every internal signal improved** (unweighted mechanistic ρ_C 0.473 → **0.484**) and was
cancelled by **a new and more authoritative external estimate that is worse** (WHO's own IHR
Emergency Committee triangulation, 3–4×, replacing a single Africa CDC official's 2.5–3.3× as the
sharpest external anchor). §6 sets this out.

---

## 1. Countries in and out

| Country | Status in repo | In estimate? | Why |
|---|---|---|---|
| **DR Congo** | `status: active`, last confirmed case **2026-08-30**, six provinces (Ituri, North Kivu, Haut-Uélé, Tshopo, South Kivu, Bas-Uélé), **60 of 151 health zones (39.7%)** after Ganga (Bas-Uélé, 24 Aug) and **Biena and Manguredjipa (North Kivu, 26 Aug)** | **Yes** | Sustained, still-expanding community transmission. The second IHR (2005) Emergency Committee (meeting 18 Aug, report 28 Aug 2026) calls the continuing rapid growth and geographic expansion "of grave concern" and warns that without a rapid change of trajectory the epidemic risks exceeding the 2013–2016 west Africa epidemic; the DG determined on 24 Aug that it continues to meet the PHEIC criteria |
| **Uganda** | `status: ended` — MoH declared the outbreak **over on 28 July 2026**; WHO declared it over on **25 August 2026** after 42 clear days (ECDC CDTR week 35); 20 confirmed (15 imported + 5 local), last confirmed case **2026-06-21**, 0 active contacts, 0 admissions | **Yes, with a status caveat** | Not a single imported case: a documented **local secondary chain** of 5 cases including health workers and the index case's driver. Transmission is no longer ongoing, so this is a **terminal (final) cumulative** ascertainment estimate for a closed chain, not a live one. Retained because the brief names cross-border Uganda and because the final undercount is a well-defined quantity. **72 days have now elapsed since the last confirmed case, 47 since the last discharge, 35 since the MoH declaration and 7 since WHO's**, with no re-introduction detected |
| France | `status: ended` — 1 imported case (an ALIMA intensivist), recovered and discharged 4 Jul, no secondary transmission among the five traced flight contacts | **No** | Single imported/recovered case — excluded per the brief |
| Germany | 1 **medevac** (US humanitarian worker, Frankfurt high-isolation unit); no first- or last-case date recorded, and the country does not appear in WHO's country summary table | **No** | Single medevac-only case — excluded per the brief |

Sources: `data/spread-summaries/spread_summary.json` rows 0, 5, 41, 58, 67, 73, 74, 75;
`data/web_research/flexible_summary.json` idx 149, 164;
`data/processed/uganda/numerical_data_uganda_metadata.json`.

## 2. Anchors and reported counts (all in-repo)

| Country | `anchor_date` | Confirmed cases | Confirmed deaths | Recovered | Source |
|---|---|---|---|---|---|
| DRC | **2026-08-30** | **6,100** | **2,950** | 1,366 (29 Aug) | `data/processed/DRC_numerical_data_daily.csv` last row + `..._metadata.json` `insp_fallback` recording **INSP SitRep N°108** (`insp.cd/sitrep-n108-mvebdb-30-08-2026/`), narrated in `spread_summary.json` row 0 |
| Uganda | **2026-07-28** | **20** | **2** | 18 | `data/processed/uganda/numerical_data_uganda_numerical_values.csv`; metadata `dashboard_as_of_date: 2026-07-28`, "Updated 35 days ago" — also the MoH end-of-outbreak declaration date. `total_persons_tested` **3,525** |

Per-country anchors, because the two national reporting streams have different as-of dates (DRC
2 days behind `forecast_date`; the Ugandan MoH dashboard has published nothing since the
declaration). Nothing in the Uganda estimate depends on this choice; the counts are identical in
every later Africa CDC brief, which retains them "only as historical cumulative totals for
continental reporting".

Derived at the DRC anchor: crude confirmed CFR = 2950/6100 = **0.4836**; resolved-case CFR =
2950/(2950+1366) = **0.6835**; share of confirmed cases with a known outcome = 4316/6100 =
**0.7075**.

### 2a. Data repairs applied to the refreshed DRC series

`DRC_numerical_data_daily.csv` again contains rows the INSP grid parser mis-slotted — the parser
writes only the two or three indicators it recognises, and does so into the wrong columns whenever
the sitrep layout changes. The anchor row is one of them. All repairs are applied explicitly in
`2026-09-01_underreporting-full_cfr-deconvolution.py`, and every one is corroborated by the INSP
sitrep narration in `spread_summary.json` row 0 plus monotonicity of both cumulative curves:

* `2026-08-05` — cases/deaths blank → **dropped**.
* `2026-08-06` — parse artefact (5 / 53 / 3 / 4 in cumulative slots) → **dropped**.
* `2026-08-08` — CSV carries `4209 / 1916 / 828`, which is the **7 August** pair; SitRep N°086 for
  the reporting day of 8 August gives **4,294 / 1,960** → repaired.
* `2026-08-12 / 13 / 14` — column swap: cumulative **deaths** (2,184 / 2,214 / 2,272) written into
  `national_cumulative_recovered_cases` → repaired from SitReps 090–092.
* `2026-08-16` — death column blank; SitRep 094 / WHO SR 14 give **2,378** → repaired.
* `2026-08-18` — `5208, , 2476`: deaths in the recovered slot (SitRep 096) → repaired.
* `2026-08-21` — `2606, , 5458`: **both** columns wrong (SitRep 099: 5,458 / 2,606) → repaired.
* `2026-08-22 / 23 / 27 / 29` — `2642, ,1200`; `2680, ,1215`; `2824, ,1318`; `2911, ,1366`: the
  **death** value sits in the case column and the recovered value in the recovered column; **no
  case value was captured at all**. SitReps N°0100/101/105/107 give 5,514 / 5,584 / 5,863 / 6,041
  cases → repaired.
* `2026-08-25` — CSV gives deaths **2,755**; SitRep N°103's summary and provincial tables give
  **2,744** (its key-messages box repeats the previous day's 5,656/2,715 — an inconsistency INSP's
  own report carries). 2,744 is retained because 2,744 + 42 (26 Aug: 35 community + 7 intra-CTE) =
  **2,786**, the published 26 Aug cumulative. An 11-death discrepancy, immaterial at this scale.
* **`2026-08-30` (the anchor)** — `39, , 6100`: **6,100** is the cumulative confirmed case count and
  **39** is the *deaths of the day*. SitRep N°108 gives **6,100 confirmed cases and 2,950 confirmed
  deaths (CFR 48.4%)**, with 59 new confirmations and 39 confirmed deaths (19 community swab-confirmed
  + 20 intra-CTE) → cases and deaths both repaired.

**Anchor validation (two independent arithmetic closures).** 6,041 (29 Aug) + 59 new = **6,100**;
2,911 (29 Aug) + 19 + 20 = **2,950**. Both the case and the death value at the anchor therefore
close exactly against the previous day plus the day's published components. The anchor also sits
**39 days clear** of the 22 July harmonisation batch.
**[CHANGE vs 8-25]** — last week the anchor's case figure had to be inferred from narration alone;
this week the case figure *is* in the CSV (in the recovered column) and both values close
arithmetically, so the anchor is materially better evidenced than a week ago.

**Reconciliation on matching dates (WHO / INSP over aggregators).**
* `other_findings_summary.json` idx 8 records the same cumulative pair attributed to different
  institutions by different outlets and pairs published on 31 August that differ by two reporting
  days (6,041/2,911 vs 5,945/2,862). The **WHO/INSP-aligned repo series is used** throughout;
  earlier government-communication figures (3,442/1,521 for 30 Jul against WHO's 3,605/1,587) are
  discarded.
* `effectiveness_summary.json` idx 12 carries an AP claim (21 Aug) that **97%** of the deaths
  reported on 17 August occurred outside treatment centres. INSP's own SitRep 095 for that day
  gives **29 community and 13 intra-CTE = 69.0%**. The AP figure is **rejected** in favour of INSP.
* AP (21 Aug) puts contact tracing at **16% of expected**; INSP's own listed totals for 30 Aug give
  **23.6–35.4% of expected** on Africa CDC's 40–60-per-case target (§4b), and WHO's own IHR EC
  report gives **13 listed contacts per case**, which is what INSP's series implies. The
  INSP/WHO-derived figures are used.
* `other_findings_summary.json` idx 32 and `acceptance_summary.json` idx 8 record attack tallies
  differing by an order of magnitude (13 vs >100 vs >260) with no stated definitions. Used
  directionally only; no count enters the estimate.

## 3. Method

**(a) CFR deconvolution / severity-based ascertainment**, as implemented in the Epiverse-TRACE
`cfr` R package (`cfr::cfr_static`, `cfr::estimate_ascertainment`). Re-verified this run
(<https://cran.r-project.org/web/packages/cfr/readme/README.html>,
<https://epiverse-trace.github.io/cfr/>,
<https://cran.r-project.org/web/packages/cfr/vignettes/estimate_ascertainment.html>): the package
"can convert estimates of cases with known outcomes over time into an estimate of
under-ascertainment, if a baseline estimate of fatality risk is available from the literature",
using the delay correction of **Nishiura H, Klinkenberg D, Roberts M, Heesterbeek JAP, "Early
Epidemiological Assessment of the Virulence of Emerging Infectious Diseases: A Case Study of an
Influenza Pandemic", PLoS ONE 2009;4(8):e6852**:

  `u_T = Σ_i c_i F(T−i) / Σ_i c_i`,  `CFR_adj = D_T /(C_T · u_T)`, F = CDF of the report-to-death delay.

That standard inversion implicitly assumes deaths are perfectly ascertained; here it is generalised
through the coherence identity, which keeps the two metrics tied together instead of set
independently:
`c_true = D_true/C_true = CFR_adj · ρ_C/ρ_D`  ⇒  **`ρ_C = (c_true / CFR_adj) · ρ_D`**.

**(b) Capture–recapture and burial-swab benchmarks** (external, cited; used as plausibility checks
and as priors on mechanism, never as inputs). All three re-verified against source this run:
- **Gignoux E, et al. Emerg Infect Dis 2015;21(12):2265–7** (Montserrado County, Liberia,
  1 Jun–14 Aug 2014): two-source Chapman CRC, 227 MoHSW records + 99 ETU records with 25 in both =
  **301 unique → 876 (95% CI 608–1,143)**, i.e. a **2.91× undercount on the merged lists** (the
  paper's own phrasing is "at least 3-fold higher than reported").
  <https://pmc.ncbi.nlm.nih.gov/articles/PMC4672419/>
- **Rothstein JD, et al. Emerg Infect Dis 2021;27(12)** (unilist CRC, Beni Health Zone, DRC,
  2018–2020): contact-tracing sensitivity **99% (95% CI 0.99–0.99)** for case-patients with *any*
  contacts but **49% (0.43–0.55)** for case-patients with *infected* contacts.
  <https://wwwnc.cdc.gov/eid/article/27/12/20-4958_article>
- **Dalziel BD, Lau MSY, Tiffany A, McClelland A, Zelner J, Bliss JR, et al. "Unreported cases in
  the 2014-2016 Ebola epidemic: Spatiotemporal variation, and implications for estimating
  transmission." PLoS Negl Trop Dis 2018;12(1):e0006161**
  (<https://journals.plos.org/plosntds/article?id=10.1371/journal.pntd.0006161>). The closest
  published analogue to the DRC death channel, because it uses **exactly the same measurement**:
  **6,491 Safe and Dignified Burial records**, Sierra Leone, 17 Oct 2014 – 3 Apr 2015, with
  laboratory results for 4,020 (61.9%) and 386 positive (9.6%). Estimated reporting rates on
  20 Oct 2014 were **0.68 (CrI 0.45–0.73) in Western Area Urban, 0.55 Western Area Rural, 0.33 Bo,
  0.27 Bombali**, rising to **≥0.83 in every district by 30 March 2015** (the capital reached 0.96
  by 5 January while Bo and Bombali stayed near their initial values much longer). This fixes both
  the **level** of a functioning SDB-swab channel (well below 1, well above 0.5) and its
  **trajectory** (improving over months, unevenly by district), and warns that transmission
  estimates corrected for dynamic underreporting diverge materially from uncorrected ones. DRC is
  ~3.5 months in, so the early-to-middle part of that trajectory is the relevant band.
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
recorded total outside the confirmed count, and this response's post-mortem swab coverage is
nowhere near that.

**(f) Monte Carlo.** 800,000 joint draws over all inputs (seed 20260901). The external
stated-detection estimates enter as an **importance-weighting likelihood** on the case factor
1/ρ_C so that ρ_C and ρ_D stay jointly coherent through the identity (effective sample size
531,691 of 800,000). Uganda uses a component-accounting route instead (§5) because the CFR route is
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
| **Outside-network death share `f`** | INSP national community/intra-CTE split of confirmed deaths, day by day for the anchor week: 18/17 (24 Aug), 11/18 (25), 35/7 (26), 23/15 (27), 24/14 (28), 41/8 (29), 19/20 (30) — **pooled 171/270 = 63.3%**, against 171/302 = 56.6% pooled 17–23 Aug. Carrying WHO's cumulative 55.4% at 2 Aug forward on the published daily splits gives a **cumulative observed share `g` ≈ 0.581** at the anchor (against 0.578 at 22 Aug). WHO's six-week average to 16 Aug was ~**162 community and 98 facility deaths per week = 62.3%**, "approximately 60%"; RFI (23 Aug) gives ">60% cumulative". WHO's definition matters: a "community death" is any death **outside a designated Ebola treatment facility, including in another non-Ebola health facility** | `context_summary.json` idx 141; `spread_summary.json` row 0; `effectiveness_summary.json` idx 12 | **0.645**, 90% [0.555, 0.735] **[CHANGE vs 8-25: 0.640 → 0.645]**. The observed share is a *lower* bound on the true `f` (because ρ_out < ρ_etc, missed deaths are disproportionately outside), so the median sits above `g` and near WHO's six-week 62.3%. Last week's two-week improvement in the weekly share **reversed**: 56.6% → 63.3% |
| **In-network death capture `ρ_etc`** | Deaths inside the network are counted patient by patient and bed occupancy and exits are reconciled daily in every province: 30 Aug Ituri 524/978 beds (53.6%), **North Kivu 282/220 = 128.2% — over-saturation**, Tshopo 7/25 (32.0%), Bas-Uélé 1/3; 29 Aug Ituri 550/978, Haut-Uélé 44/120. 133 of the day's 258 investigated suspected cases were transferred to a CT/CTE | `pharma_summary.json` idx 3; `context_summary.json` idx 17 | **0.955**, 90% [0.895, 0.990] (unchanged). Residual loss: North Kivu's occupancy has exceeded capacity every day since 26 Aug (103.9% → 105.5% → 107.3% → 128.2%), with suspected cases isolated in facilities that are not treatment centres; CTEs at Bambu and Nizi and CTs at Kigonze and Lolwa saturated; Bas-Uélé still has neither a standards-compliant CTE nor a partner supporting case management. Note the mechanism: spill-over out of the CTE network **raises `f`**, it does not lower `ρ_etc` |
| **`ρ_out`** — direct route | Ituri **post-mortem swabs per death alert**: 62/83 (23 Aug), 71/86 (25), 65/87 (26), 66/98 (27), 48/83 (30) — **pooled 312/437 = 71.4%**, against 281/445 = 63.2% pooled 17–21 Aug. **SDB completion over the same days 369/437 = 84.4%**, up from 81.8% | `npi_summary.json` idx 4 | Recent-period central ~**0.71**, up ~8 points, with burial completion also up. But the last observed day is the worst (48/83 = 57.8%, nine bodies unswabbed for community resistance) |
| **`ρ_out`** — cumulative weighting | The estimand is **cumulative**. **999 of the 2,950 cumulative deaths (33.9%)** accrued on or before 20 Jul under a worse regime (~0.54), 1,326 (44.9%) between 21 Jul and 15 Aug (~0.63) and 625 (21.2%) since 16 Aug (~0.67) ⇒ `0.339×0.54 + 0.449×0.63 + 0.212×0.67 = 0.608` | repo series; `npi_summary.json` idx 4 | The better-regime weight keeps rising (recent-period share 62.2% → 66.1%), which is what lifts this route from 0.602 to 0.608 |
| **`ρ_out`** — cumulative internal-consistency route | Inverting `g = f·ρ_out /[f·ρ_out+(1−f)·ρ_etc]` on the **cumulative** observed share `g ≈ 0.581` at f = 0.645: `ρ_out/ρ_etc = [g/(1−g)]·[(1−f)/f] = 1.3866 × 0.5504 = 0.7636`, so with ρ_etc = 0.955, **ρ_out ≈ 0.729** | `context_summary.json` idx 141 + repo series | Independent of the swab ratios; sits at the top of the three routes, as it did last week |
| **`ρ_out`** — floor, coverage gaps and the external benchmark | Mongbwalu retrospective review, 1 Apr–14 May 2026: 256 records, **57 hospital deaths**; five health-area nurses surfaced **45 further community deaths never notified** ⇒ notification rate 57/102 = **0.559** at outbreak onset. Against the anchor fortnight: the **Magambe point of control (Isiro, Haut-Uélé) released an intercepted body on 26 Aug before it could be swabbed — 0% of intercepted bodies swabbed that day**, an incident INSP repeated among its security challenges on 27, 28, 29 and 30 Aug; a **body was left unswabbed at Mangina (Komanda) on 25 Aug for insecurity**; two of three bodies intercepted at Kasitu (Beni) on 25 Aug went unswabbed to a morgue; **an Ebola response team was attacked with machetes on the outskirts of Mambasa on 29 Aug** while responding to a call to secure a body, one member injured and the team forced to flee, with no confirmation the body was secured; a burial-team member **died in a road-traffic accident** in Bambu and two others were assaulted at Rwampara on 24 Aug; refusals of sampling (Nia-Nia) and of swab (Alimasi) persisted all fortnight; and on 30 Aug **nine bodies could not be swabbed because of community resistance**. Radio Okapi (29 Aug) names Ndibe, Simbilyabo, part of Lembabo, Miala, Centrale Soleniama, Nizi and Iga-Barrière as places where residents still deny the disease and deaths keep occurring in homes. **External benchmark:** Dalziel 2018 puts the same SDB-swab channel at 0.27–0.68 early and ≥0.83 by ~6 months in Sierra Leone | `context_summary.json` idx 13, 19, 204, 207; `npi_summary.json` idx 4; `acceptance_summary.json` idx 50, 52; `other_findings_summary.json` idx 41 | **Median 0.630, 90% [0.470, 0.795]** **[CHANGE vs 8-25: 0.610 → 0.630]**. The alert denominators are **all-cause death alerts**, so these ratios bound capture *given an alert*; the never-alerted clandestine-burial fraction is outside the measure entirely, which is what the lower tail carries. The uplift is driven by the direct route (+8 points) and the still-rising recent-regime weight, tempered by an assault wave that has not stopped |
| **Residual national reporting loss `resid`** | Pillar reporting remains incomplete and uneven and **INSP says so itself**: **South Kivu transmitted no alert data at all on 26 and 28 Aug** (national verification rates of 82.8% and 80.9% therefore cover only five provinces); **Haut-Uélé transmitted no alert or contact-follow-up data at all on 25 Aug**; **11 of Ituri's health zones did not transmit contact-follow-up data on 24 Aug** (six on 23 Aug); point-of-entry reporting completeness ran 80.1–89.5% nationally with Bas-Uélé at 22.2% (24 Aug) and Haut-Uélé at 36% (30 Aug); the infection-prevention section carried no data at all for North Kivu on 28 Aug; national alert verification fell to **77.4% on 29 Aug**. Retrospective corrections continue and **confirmed deaths in Ituri's treatment centres remain unallocated by health zone in growing numbers — 206 (20 Aug), 280 (25 Aug), 314 (29 Aug), 329 (30 Aug)**. SitRep 103's key messages contradict its own tables. INSP's standing footnote since 25 May: **"deaths among confirmed cases are underestimated because diagnostic confirmation is late"** | `context_summary.json` idx 194, 17, 18, 19 | **0.920**, 90% [0.845, 0.982] **[CHANGE vs 8-25: 0.922 → 0.920]** — a whisker worse. Provincial coverage improved where it was worst (Bas-Uélé follow-up 53.4% → 63.3%, Haut-Uélé 77.9% → 68.5% but off a fortnight low of 57.4%) while whole-province alert streams dropped out on four separate days and alert verification eroded. The unallocated-by-zone CTE deaths *are* inside the national total, so they cost precision, not level |
| **`pre_D` — pre-declaration block** | Two in-repo-cited analyses disagree. (i) WHO (10 Aug) dates the start to **February 2026** on genomic sequencing, early cases misattributed to malaria and typhoid, testing focused on the Zaire species; INRB BEAST **tMRCA 8 Mar 2026 (95% HPD 1 Feb – 5 Apr)**, doubling time 11.7 d; US CDC back-inferred a spillover date of 19 Feb. (ii) A medRxiv back-calculation (Verheyden & Mudogo, 12 Aug 2026) places transmission onset at **19 April 2026 (95% HDI 9–27 Apr)** with only **4–13 circulating cases at the 5 May alert and ~20–38 by the 15 May declaration** | `other_findings_summary.json` idx 22; `flexible_summary.json` idx 0, 1, 4, 87 | **0.974**, 90% [0.940, 0.994] **[CHANGE vs 8-25: 0.972 → 0.974]** — mechanically a little smaller each week, because exponential growth back-loads cumulative incidence |

**Sizing `pre_D` / `pre_C` honestly.** The February-start finding matters epidemiologically —
routine surveillance and laboratory triage failed for ~3 months — but its *arithmetic* contribution
to the **cumulative** undercount is small and shrinking. From tMRCA 8 Mar to the 15 May declaration
is 68 days = 5.8 doublings at 11.7 d; from tMRCA to the 30 Aug anchor is 175 days = 15.0 doublings,
so pure phylodynamic back-extrapolation puts the pre-declaration block at
`2^5.8 / 2^15.0 ≈ 0.2%` of the total (0.3% a week ago). In-repo evidence pushes it up (Mongbwalu's
45 unnotified community deaths for 1 Apr–14 May, against 4 confirmed deaths *nationally* on 14 May;
a preprint citing an unpublished retrospective investigation with >500 suspected events from
mid-January) and the back-calculation pushes it down. Net: a **few per cent**, larger for deaths
(the review documented unnotified *deaths* specifically) than for cases ⇒ `pre_D` 0.974,
`pre_C` 0.979. Removing the block entirely moves the death factor 1.50 → 1.46 and the case factor
2.03 → 1.99 (§7), so it remains a real but second-order lever.

**Arithmetic at the medians:** `(1−0.645)·0.955 + 0.645·0.630 = 0.3390 + 0.4064 = 0.7454`;
`× 0.920 = 0.6858`; `× 0.974 = 0.6679`. Monte Carlo median (unweighted) **0.6682**; after the joint
external weighting (which correlates ρ_D with ρ_C through the identity) the posterior median is
**ρ_D = 0.645** (factor 1.55).

### 4b. Cases (ρ_C)

Delay-adjusted CFR from `2026-09-01_underreporting-full_cfr-deconvolution.py`
(96 sitrep anchor rows, 2026-05-14 → 2026-08-30, interpolated to a daily grid and differenced;
the repairs of §2a applied):

| delay mean (sd) | u_T | CFR_adj as-reported | CFR_adj de-harmonised |
|---|---|---|---|
| 3 (2.5) | 0.9569 | 0.5054 | 0.5054 |
| 4 (3.0) | 0.9445 | 0.5120 | 0.5120 |
| **5 (4.0)** | **0.9320** | **0.5189** | **0.5189** |
| 6 (4.5) | 0.9194 | 0.5260 | 0.5260 |
| 8 (6.0) | 0.8933 | 0.5414 | 0.5414 |
| 10 (7.0) | 0.8668 | 0.5579 | 0.5578 |

Central **CFR_adj = 0.5189**, full range 0.505–0.558; carried as split-lognormal (median 0.5189,
5–95% 0.500–0.565). Sanity: it sits between the crude 0.4836 and the resolved-case upper bound
0.6835. ✔ **[CHANGE vs 8-25: 0.5219 → 0.5189]** — a further small *fall*, for the same instructive
reason as last week: the crude CFR rose again (0.479 → 0.484) but `u_T` rose faster
(0.918 → 0.932) because daily confirmations **decelerated again**, from ~81/day over 16–22 Aug to
**~74/day over 24–30 Aug**, so a larger share of the series now has a resolved outcome. The
severity signal is essentially unchanged for a third week.

| Signal | Value at/near the anchor | Source | Direction / magnitude |
|---|---|---|---|
| **Elevated delay-adjusted CFR vs benchmark** (primary) | `CFR_adj = 0.5189` (0.500–0.565) against a BDBV benchmark of **25%–51%** | benchmark: `flexible_summary.json` idx 24 | Still **above the top** of the benchmark ⇒ missed milder cases. Unchanged in substance |
| **`c_true` internal anchor** — best-ascertained subgroup | **Africa CDC continental indicators, 26–28 Aug 2026: 174 cumulative health-care-worker infections (170 DRC, 4 Uganda) with 49 deaths, all in DRC ⇒ DRC crude CFR 49/170 = 28.8%**, against a national crude of 48.1% on the same days. WHO's consolidated data as of 16 Aug gave 155 HCW infections with 45 deaths = 29.0%. The Ituri frontline register's last full breakdown (5 Aug) was 141 confirmed, 43 deaths, 71 recovered, 24 hospitalised ⇒ crude 30.5%, **resolved-case 43/114 = 37.7%**. WHO notes some HCW infections were community-acquired | `context_summary.json` idx 1 | Health workers are the subgroup with near-complete case ascertainment (occupational monitoring, testing on symptom onset, earliest care) and their **29–38%** CFR sits ~19 points below the national confirmed 48.1%. `c_true` median **0.38**, 90% [0.28, 0.50] (unchanged). **[CHANGE vs 8-25]** the crude anchor is now 10 days fresher (49/170 = 28.8% vs 45/155 = 29.0%) and has barely moved, which is the strongest evidence yet that this is a stable structural gap and not a censoring artefact |
| **External stated-detection estimate** (likelihood) **[KEY CHANGE]** | **WHO Secretariat, second IHR (2005) Emergency Committee meeting report — meeting 18 Aug 2026, report transmitted 28 Aug 2026 via ReliefWeb, indicators to 12 Aug: "Triangulation across multiple methods and data sources further estimated that the true size of the epidemic is 3 to 4 times larger than reflected by surveillance data."** The same report gives case-based estimates of a 52-day doubling time and Rt 1.24 which it says "are likely to understate true transmission because of low case ascertainment", and treats **deaths as the more reliable growth indicator "given higher relative ascertainment of fatal outcomes"** (mortality-based doubling time 21 days, Rt 1.55). Alongside it, Africa CDC's Yap Boum (AP via The Canadian Press, 21 Aug) gives **30–40% of cases detected** (factor 2.5–3.3). The earlier WHO DG statements — "more than double" (Al Jazeera 25 Jul), "two to four times" (STAT/AP 22 Jul) — are now six weeks stale | `flexible_summary.json` idx 150, 149; `other_findings_summary.json` idx 1 | **[CHANGE vs 8-25]** Last week the sharpest external anchor was a single official's verbal 2.5–3.3×, carried at median 2.85 with 90% [1.85, 4.60]. There is now a **WHO institutional triangulation across multiple methods, three days old, centred higher at 3–4×**. Carried as a split-lognormal on the factor, median **3.10**, 90% **[2.05, 4.60]** — the band is deliberately wider than the union of the two statements (2.5–4.0) because neither publishes a method or a credible interval, both predate the anchor by 1–2.5 weeks in a period when testing was demonstrably widening, and WHO's "size of the epidemic" may target *infections* rather than the symptomatic-case estimand used here. **This is the single largest mover of the week and the whole reason the case factor did not improve** |
| **Contact identification — the binding gap** | WHO's IHR EC report quantifies it directly for the first time (data to 12 Aug): follow-up of listed contacts ~80%, but **an average of 13 listed contacts per case, "far lower than observed in previous viral haemorrhagic fever outbreaks"; only ~20% of cases are identified through follow-up of listed contacts and only ~40% are eventually linked to a chain of transmission**. Recomputing on INSP's own listed total at the anchor: **24,330 contacts to follow for the 1,719 cases of the previous three weeks (6,100 − 4,381) = 14.2 per case ⇒ 23.6–35.4% of Africa CDC's 40–60-per-case expectation**, against 13.2 per case (22–33%) a week ago. AP (21 Aug) gives 16% of expected and <10% of cases from known contacts; Al Jazeera (24 and 31 Aug) reports tracing both "improved from 30% in June to more than 85%" and "failing" | `flexible_summary.json` idx 151; `context_summary.json` idx 18, 180; `other_findings_summary.json` idx 0; `effectiveness_summary.json` idx 0 | **Marginally better on the repo-derived measure (13.2 → 14.2 contacts per case) and now corroborated at 13 by WHO's own institutional count.** Still an order of magnitude short of the Rothstein benchmark (99% CRC sensitivity for case-patients with any contacts). WHO's "only ~40% of cases linked to a chain" is the cleanest available statement that the majority of cases are found outside any traced network — a direct read on how much is being missed |
| **Contact follow-up on its own denominator** | 80.9% (24 Aug), 84.6% (25), 82.3% (26), **87.3% (27)**, 84.4% (28), 82.4% (29), **86.3% (30)**. Provincial spread at 30 Aug: Tshopo 100%, Ituri 89.4%, North Kivu 84.8%, Haut-Uélé 68.5%, Bas-Uélé 63.3% | `context_summary.json` idx 18 | Used **directionally only**: Africa CDC heads its own briefs "read the contact follow-up rate with caution", and WHO's EC report says the same in different words. The rate crossed the 85% threshold twice in the fortnight, having crossed it once in the preceding fortnight |
| **Testing — the net is genuinely widening, positivity falling in both major provinces** | Ituri samples analysed / positives: 152/52 (26 Aug, 34.2%), 292/43 (14.7%), 358/66 (18.4%), 342/61 (17.8%), 311/44 (**14.1%**) — **pooled 266/1,455 = 18.3%**, against 413/2,013 = 20.5% over 16–22 Aug. North Kivu: 185/22, 185/13, 185/12, 157/28, 199/8 — **pooled 83/911 = 9.1%**, against 118/935 = 12.6%. National daily volumes ~530 at the anchor (Ituri 311 + North Kivu 199 + Haut-Uélé 17). WHO's 100-day statement (24 Aug) records **19 laboratories with capacity above 3,000 samples/day**, up from a single site | `npi_summary.json` idx 5; `flexible_summary.json` idx 36 | **Positive, and now for a second consecutive fortnight.** Positivity fell ~2 points in Ituri and ~3.5 points in North Kivu on flat-to-rising volumes — the signature of a genuinely widening net rather than a selective expansion. This is the main countervailing signal against the external estimate and is why the posterior sits at 0.42 and not at the external's 0.32 |
| **Provincial CFR heterogeneity** | WHO (16 Aug): crude CFR **70.5% in North Kivu** against 44.1% Ituri and 45.3% Haut-Uélé; health-zone ratios 85.6% Butembo, 75.8% Beni, 68.1% Katwa against 29.8% Bunia. WHO judges the variation "indicates that mortality is not explained by transmission intensity alone" and calls for assessment of case detection, timeliness of presentation, community deaths and access. The IHR EC report adds that crude CFR varies by age with no meaningful difference by sex | `context_summary.json` idx 95; `flexible_summary.json` idx 150 | A medRxiv beta-binomial analysis (30 Jul) concludes health-zone CFRs "index surveillance heterogeneity, ascertainment and administrative reporting rather than biological severity" — which is how this signal is used. North Kivu's laboratory positivity collapsing to 9.1% while its CFR stays ~70% is the same story from the other side: the province is now testing far more and still finding mostly late, fatal presentations |
| **Geographic expansion into worse-ascertained ground** | Three new health zones in the anchor fortnight: **Ganga (Bas-Uélé, 24 Aug)** and **Biena and Manguredjipa (North Kivu, 26 Aug)** ⇒ 60 of 151 zones. Bas-Uélé still has neither a standards-compliant CTE nor a partner supporting case management, and its point-of-entry reporting completeness ran 22.2–60% across the fortnight. Only **one of Ituri's 11 strategic crossings (9.09%)** functioned without interruption on every single day, with Avakubi non-functional for security reasons; five to six Haut-Uélé points of control were closed by a strike of unremunerated providers throughout | `spread_summary.json` rows 73, 74, 75; `context_summary.json` idx 19, 196 | The growth front remains the least-ascertained ground. **Downward** |
| **Care-seeking and access barriers** | Persistent denial and non-cooperation in named Bunia neighbourhoods (Ndibe, Simbilyabo, part of Lembabo) and peripheral localities (Miala, Centrale Soleniama, Nizi, Iga-Barrière), where "deaths continue to occur in the community" (Radio Okapi, 29 Aug); a live validated suspected case **refused transfer at the Magambe point of control on 29 Aug**; providers threatened by a suspected case's relatives at Mangobo (Tshopo, 23 Aug), requiring psychosocial support, and two police units assigned to secure the Tshopo laboratory on 30 Aug; **Wazalendo combatants had to be "sensitised on adhering to response activities"** to secure three North Kivu points of control (29 Aug); comorbidities and obstetric complications "insufficiently taken in charge". Counter-signals: eight groupement chiefs of the Baboa Bokoe chiefdom signed commitment acts, a youth-led mobilisation ran at Beni/Butembo/Bulengera, and Ervebo frontline vaccination began at Kisangani on 30 Aug | `acceptance_summary.json` idx 50, 52, 48, 53; `context_summary.json` idx 19, 197, 206, 208 | All push ρ_C down and widen the case–death gap: a death is a visible event attached to an alert/burial pipeline; a surviving mild case leaves no trace. The counter-mobilisation is real but is leader-level endorsement, not yet measured behaviour |
| **Mobility corroboration** | Flowminder/Vodacom short-trip outflow from the Mongbwalu epicentre concentrates on **Lita (21.6% of the cohort at D+31), Nizi (16.3), Bambu (12.0), Kilo (7.4), Nyankunde (6.8), Tchomia (6.6)** — and Nizi, Bambu, Fataki, Nyankunde and Mandima are precisely the zones appearing in the 23–30 Aug swab-refusal and burial-resistance lists, with Nizi and Iga-Barrière also named in Radio Okapi's 29 Aug denial report. Cross-border: 7 points of entry carry **4,357 passengers/day** into Uganda (Kamango/Busunga 1,308, **Mutwanga/Mpondwe 1,047**, Mahagi/Goli 593, Aru/Vurra 566, Ariwara/Odramacaku 448, Boga/Ntoroko 264, Binza/Busanza 131) | `data/raw/bdbv2026_mobility_data/data/flowminder_short_trips/raw/short_trips_destination_rankings.csv` and `.../processed/flowminder_short_trips__outflow_20260524__static.csv` (Flowminder/Vodacom, cohort 3–23 Apr, snapshot 24 May 2026); `.../cross-border-movements/processed/cross_border__poe_passengers__static.csv` (Imperial MRC GIDA, 18 May 2026) | Context: exposure flows and ascertainment weakness coincide in the same named zones. Not an input |
| **Counter-signal: incident death-to-case ratio** | 7 days to 30 Aug: cases +725, deaths +393 ⇒ **0.542**; 7 days to 23 Aug: +741/+408 ⇒ 0.551; 7 days to 22 Aug: 0.557 | repo series | **Flat to marginally better for a fourth week.** The deterioration implied in early August has not extended. Held in the tails, not the median |
| **Count harmonisation / classification** | The 22 Jul integration raised cases 2,536 → 2,905 (+14.5%). Since then the corrections have been single-unit (Tshopo +1 on 19 Aug, Haut-Uélé +1 on 22 Aug) and the anchor closes arithmetically against the previous day (§2a). No comparable batch has appeared in 39 days | `context_summary.json` idx 17 | Backfill/classification channel, deliberately anchored **39 days clear** of the harmonisation |

**Arithmetic:** CFR-route `ρ_C = (0.38 / 0.5189) · 0.6679 · (0.979/0.974) = 0.7323 · 0.6679 · 1.0051
= 0.4917` at the medians (MC median 0.4844). Pooling the external 3–4× / 30–40%-detected likelihood
pulls it to a posterior median **ρ_C = 0.420** (factor 2.38).

**Coherence check.** Implied eventual true CFR `= CFR_adj · ρ_C/ρ_D = 0.5189 · 0.420/0.645 = 0.338`
— comfortably inside the 25–51% BDBV benchmark, between the Africa CDC health-worker crude (0.288)
and the Ituri register resolved-case CFR (0.377). ✔ The ratio of the *implied totals to date*
(4,574/14,524 = 0.315) is lower, as it must be: **1,784 of the 6,100 confirmed cases have no
recorded outcome yet** (outcome-known share 0.708), so deaths-to-date ÷ cases-to-date is
right-censored below the eventual CFR. ✔

**Death-mechanism closure.** At the posterior medians, `ρ_D = 0.645` with `resid·pre_D = 0.896`
requires `(1−f)·ρ_etc + f·ρ_out = 0.720`; at f = 0.645 and ρ_etc = 0.955 that implies
**`ρ_out ≈ 0.591`** — inside its 90% prior [0.470, 0.795], just above the Mongbwalu floor (0.559)
and just below the cumulative-weighted route (0.608). The direct-swab (0.714) and
consistency-inversion (0.729) routes sit above it, and that residual tension is exactly what the
external likelihood introduces: it buys a worse case channel partly at the cost of a slightly
pessimistic death channel. ✔

### 4c. Implied corrected totals (context only — not the deliverable)

- Cases: 6,100 / 0.420 ≈ **14,520** (90% ≈ 11,110 – 19,240)
- Deaths: 2,950 / 0.645 ≈ **4,570** (90% ≈ 3,900 – 5,510)

For scale only, these sit above the WHO stochastic SEIRD central scenario (~8,210 cases by
September 2026; Chamla et al., *Lancet Infect Dis* 2026) and below the US CDC branching-process
20%-isolation scenario (65% of simulations ≥20,000 cases by 22 Aug; *MMWR* 2026;75(22)) — both
recorded in `flexible_summary.json` idx 4, 5. Neither was used as an input. Note that WHO's own
IHR EC triangulation of 3–4× applied to 6,100 confirmed cases would give **18,300–24,400**, i.e.
above the top of my 90% interval; §8.1 explains why the posterior does not simply adopt it.

---

## 5. Uganda — signal by signal

**Status.** Uganda's MoH declared the outbreak **over on 28 July 2026** and WHO declared it over on
**25 August 2026** after 42 days without a new confirmed case (ECDC CDTR week 35, 22–28 Aug). The
repo carries `status: ended` with the last confirmed case on **21 June 2026** and 0 active contacts.
Africa CDC briefs Nos. 74–83 repeat the same 20/2/18 as **historical** continental totals only,
explicitly excluded from DRC operational indicators. The estimate is therefore the **final**
cumulative ascertainment of a closed 20-case chain, not a live nowcast.
`flexible_summary.json` idx 164 records a **new institutional date discrepancy**: the WHO IHR
Emergency Committee report of 28 August commends Uganda for control "with no new cases detected
since 16 July 2026", while ECDC (week 35) and the repo series both give 21 June; 16 July is the
date of the last patient's *discharge*, so the EC statement appears to conflate the two. It is
recorded as a data-quality caveat and carried in the lower tail of ρ_C, not in the median.
`effectiveness_summary.json` idx 9 records containment as `working`.

Component accounting is used because the CFR route is uninformative at n = 20:

`T_C = 20 + p_prob + U_C`, `T_D = 2 + p_prob + U_C·cfr_u`, `ρ_C = 20/T_C`, `ρ_D = 2/T_D`.

| Component | Value | Evidence | Source |
|---|---|---|---|
| **`p_prob`** — expected number of true BDBV case-and-death events among WHO's **1 probable case / 1 probable death** | **0.70**, 90% [0.30, 0.96] (unchanged) | WHO's weekly external situation report **12 (data to 2 Aug 2026)** — still the newest Uganda record in repo — puts Uganda at **20 confirmed + 1 probable case and 2 confirmed + 1 probable death: 21 cases, 3 deaths, CFR 14.3%**, carried consistently by WHO since 30 May across a dozen weekly reports, while the MoH dashboard and Africa CDC report only the confirmed 20/2. The repo records that **"all suspected cases in Uganda were reclassified following investigation, so only confirmed and probable cases are reported"** — which argues the probable survived investigation. Because the same person is one case *and* one death, one probable event is 1/21 of the case total but **1/3 of the death total** | `spread_summary.json` rows 5, 6; `context_summary.json` idx 17 |
| **`U_C`** — symptomatic BDBV infections never captured by any channel (undetected importations) | split-lognormal, median **2.30**, 90% [0.28, 7.20] **[CHANGE vs 8-25: 2.40 → 2.30]** | *For a small U_C:* all **831/836** contacts identified since outbreak start completed 21-day follow-up, 0 remaining; **594/604 alerts verified (98.3%)**; the dashboard's newest row (28 Jul) gives **3,525 persons tested** for a **cumulative positivity of 20/3,525 = 0.57%**, against Ituri's 18–21%; 4 operational labs including mobile labs at Bwera and Arua with <24 h turnaround; >3,028 village health team members trained across 19 high-risk districts. Kaseya (7 Aug): Uganda averaged **>40 contacts listed per patient against ~13–14 in DRC**. **[CHANGE vs 8-25]** the outbreak has now been closed **twice** — MoH 28 Jul and **WHO 25 Aug after a full 42 clear days** — with **72 days since the last confirmed case, 47 since the last discharge and 35 since the national declaration**, and no re-introduction detected anywhere in Uganda. That is weak but steadily accumulating evidence against a missed chain. *For a non-zero U_C:* 7 points of entry carried **4,357 passengers/day into Uganda** pre-closure against only **2,105 inbound travellers** logged cumulatively; reported non-compliance with the border-market closure; case 2 was **treated for suspected malaria** before recognition — a channel shown to have operated in DRC too; modelled syndromic screening lets **~73%** of infected travellers through; the last case was a **truck driver** on the DRC–Uganda corridor; DRC transmission continues in Mutwanga (the Mpondwe crossing zone), Mahagi, Aru and Ariwara; 19 Ugandan genomes show **two sub-groups** (low confidence); minor count inconsistencies (831 vs 836 contacts; 5 vs 6 local cases) | `numerical_data_uganda_numerical_values.csv`; `effectiveness_summary.json` idx 9; `npi_summary.json` idx 14, 16, 54, 60; `spread_summary.json` rows 5, 72; `flexible_summary.json` idx 164; `.../cross_border__poe_passengers__static.csv` (Imperial MRC GIDA, 18 May 2026); `acceptance_summary.json` idx 10; `flexible_summary.json` idx 15, 21 |
| **`cfr_u`** — CFR among the never-captured pool | **0.15**, 90% [0.04, 0.35] (unchanged) | Enriched in survivors by construction: nationwide **enhanced mortality surveillance with swabbing of non-trauma deaths** ran throughout (184 non-trauma deaths / 40 samples by 27–29 May; **456 / 212 (46%)** by 7 Jun; continuing nationwide through 26 Jul), so a death in an otherwise-undetected case had roughly a coin-flip chance of being swabbed and would then have become confirmed | `npi_summary.json` idx 54 |

**Treatment of `p_prob`.** It enters as the *expected* number of true BDBV case-and-death events
among the single probable, i.e. classification uncertainty is averaged into the count. The strict
Bernoulli alternative is bimodal and gives ρ_D median 0.636 with 90% [0.470, **0.965**]; that upper
tail over-states how sharply a 2-death total can be pinned down, so the continuous treatment is
used and the Bernoulli variant is reported as a sensitivity (§7).

**Results:** **ρ_C = 0.872** (factor 1.15, 90% 1.05–1.39), **ρ_D = 0.664** (factor 1.51, 90%
1.25–2.07). Implied true totals ≈ **22.9 cases** and ≈ **3.0 deaths**; implied true CFR
**13.1%**, against the reported 10.0% and WHO's own including-probable **14.3%** — a tight
consistency check. ✔ With only 2 reported deaths the death estimand is coarse and must be read as
a rate, not a count.

`reporting_rate = 1.0` is **not** reported for Uganda despite excellent surveillance metrics,
because the porous informal border, the malaria-misdiagnosis channel, the weakness of syndromic
screening and the unresolved probable case all leave real residual undercount. The 90% upper bound
on ρ_C is 0.956, not 1.0.

---

## 6. Why cases and deaths differ, and why the two countries differ

- **Within DRC**, deaths (factor **1.55**) are better ascertained than cases (factor **2.38**)
  because a death is a discrete, visible event attached to an operating alert/SDB/post-mortem-swab
  pipeline (71% swab coverage of Ituri death alerts pooled over 23–30 Aug, 84% SDB completion,
  near-complete capture inside the treatment network), whereas a surviving mild or moderate case
  leaves no trace when **only 23–35% of the contacts that should exist are ever listed, only ~20%
  of cases are found through contact follow-up and only ~40% are ever linked to a transmission
  chain at all** (WHO's own IHR EC figures). That asymmetry is exactly why the delay-adjusted CFR
  (0.519) sits *above* the 25–51% benchmark while the best-ascertained subgroup in the outbreak —
  health-care workers, Africa CDC 26–28 Aug — runs at **28.8%**. **WHO now states the ordering
  itself**: its Secretariat treats deaths as the more reliable growth indicator "given higher
  relative ascertainment of fatal outcomes", using a mortality-based Rt of 1.55 in preference to a
  case-based 1.24 that it says understates transmission because of low case ascertainment.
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
  near-equality of the two death factors (1.55 vs 1.51) is a coincidence of very different
  mechanisms.
- **[CHANGE vs 8-25] Net movement: a genuinely better internal picture, cancelled by a worse and
  more authoritative external estimate.** Every *internal* signal moved the right way this
  fortnight: Ituri swab-per-death-alert rose 63.2% → **71.4%**, SDB completion 81.8% → **84.4%**,
  Ituri test positivity fell 20.5% → **18.3%** and North Kivu 12.6% → **9.1%** on flat-to-rising
  volumes, contacts listed per case rose 13.2 → **14.2**, `CFR_adj` eased 0.5219 → **0.5189**,
  daily confirmations decelerated from ~81 to **~74/day**, the incident death-to-case ratio was
  flat for a fourth week, contact follow-up crossed the 85% threshold twice, and the fresh
  health-worker CFR anchor (28.8%) barely moved from the 16 Aug reading. The internal mechanistic
  route accordingly *improved*: unweighted MC ρ_C 0.473 → **0.484**, ρ_D 0.658 → **0.668**.
  What held the published number back is **WHO's own IHR Emergency Committee triangulation,
  transmitted 28 August: the true epidemic is 3 to 4 times larger than surveillance shows**. That
  supersedes a single Africa CDC official's 2.5–3.3× as the sharpest external anchor, is centred
  worse, and is institutionally far stronger. It pulls ρ_C from 0.484 to **0.420** and, because the
  coherence identity ties the two metrics, ρ_D from 0.668 to **0.645** — leaving cases exactly flat
  and deaths a whisker better. So:
  * *Improving:* Ituri swab/alert **71.4%**; SDB completion **84.4%**; Ituri positivity **18.3%**
    and North Kivu **9.1%**; contacts per case **14.2**; `CFR_adj` **0.5189**; ~74 confirmations
    per day; death-to-case ratio **0.542**; Bas-Uélé follow-up 53.4% → **63.3%**; an anchor that
    closes arithmetically on both metrics for the first time in three weeks.
  * *Worsening or newly recognised:* **WHO's 3–4× institutional triangulation**; WHO's finding that
    only **~20% of cases come from contact follow-up and only ~40% are ever linked to a chain**;
    the weekly community-death share back up 56.6% → **63.3%**; **three new health zones**, two of
    them in North Kivu; **North Kivu CTE occupancy at 128.2%**, over capacity every day since
    26 Aug; whole provinces dropping out of the alert table on four separate days; national alert
    verification down to **77.4%** on 29 Aug; **329 Ituri CTE deaths still unallocated by health
    zone**; a body released unswabbed at Magambe, a body left unswabbed at Mangina, nine bodies
    unswabbed on 30 Aug for resistance, and a machete attack on a burial team at Mambasa on 29 Aug.
  **Better detection of deaths is not the same as better detection of cases; and this fortnight an
  institutional external estimate outweighed a fortnight of genuine internal improvement.**

## 7. Sensitivity (from `2026-09-01_underreporting-full_model.py`)

One-at-a-time swings on the deterministic median arithmetic:

| Scenario | ρ_C | factor_C | ρ_D | factor_D |
|---|---|---|---|---|
| **BASE** | 0.492 | **2.03** | 0.668 | **1.50** |
| `c_true` 0.28 (benchmark floor) | 0.362 | 2.76 | 0.668 | 1.50 |
| `c_true` 0.50 (benchmark ceiling) | 0.647 | 1.55 | 0.668 | 1.50 |
| `CFR_adj` 0.5054 (3-day delay) | 0.505 | 1.98 | 0.668 | 1.50 |
| `CFR_adj` 0.5579 (10-day delay) | 0.457 | 2.19 | 0.668 | 1.50 |
| `f` 0.555 (outside-network share, low) | 0.511 | 1.96 | 0.694 | 1.44 |
| `f` 0.735 (outside-network share, high) | 0.472 | 2.12 | 0.642 | 1.56 |
| `ρ_out` 0.470 (swab floor) | 0.424 | 2.36 | 0.575 | 1.74 |
| `ρ_out` 0.795 (all alerts swabbed) | 0.562 | 1.78 | 0.763 | 1.31 |
| No pre-declaration block (`pre` = 1) | 0.502 | 1.99 | 0.686 | 1.46 |
| `resid` = 1 (no residual reporting loss) | 0.534 | 1.87 | 0.726 | 1.38 |
| **External likelihood dropped entirely (MC medians)** | **0.484** | **2.06** | **0.668** | **1.50** |

Uganda, on its dominant lever (deterministic, `U_C` = 2.30, `cfr_u` = 0.15):

| `p_prob` | ρ_C | factor_C | ρ_D | factor_D |
|---|---|---|---|---|
| 0.30 | 0.885 | 1.13 | 0.756 | 1.32 |
| 0.70 (base) | 0.870 | 1.15 | 0.657 | 1.52 |
| 0.96 | 0.860 | 1.16 | 0.605 | 1.65 |
| *Bernoulli variant (MC)* | *0.874* | *1.14* | *0.636 (90% 0.470–0.965)* | *1.57* |

(The base rows are median-arithmetic values; the CSV carries the MC posterior medians, which differ
slightly because the median of a product is not the product of medians.)

## 8. Main uncertainties

1. **The external 3–4× estimate is the dominant lever on ρ_C, and the posterior does not fully
   adopt it.** Dropping the external likelihood entirely puts ρ_C at ~0.484 (factor **2.06**)
   instead of 0.420 (factor **2.38**) — the largest single-input swing in the run. Taken at face
   value, WHO's 3–4× would imply 18,300–24,400 true cases, above the top of my 90% interval. The
   posterior sits between the internal route and the external statement for three stated reasons:
   (i) the WHO figure rests on indicators to **12 August**, 18 days before the anchor and before
   the clearest widening-net signals in the laboratory series; (ii) "the true size of the epidemic"
   is not defined in the report and may include asymptomatic/paucisymptomatic infection, which this
   estimand excludes — on typical ebolavirus subclinical fractions a 3–4× *infection* factor maps
   to roughly 2.5–3.4× on symptomatic cases; (iii) no method, denominator or credible interval is
   published with either external statement. Reaching the external median through the internal
   identity would require a true CFR of ~26.6%, below the health-worker anchor (28.8%) and at the
   bottom of the 25–51% BDBV benchmark. If WHO's figure is right on the symptomatic-case estimand,
   my case factor is too optimistic by ~25–30%.
2. **`c_true` for BDBV in 2026 DRC** remains the biggest *internal* lever on ρ_C: moving it from
   0.38 to 0.28 or 0.50 moves the case factor from 2.03 to **2.76** or **1.55**. The 25–51%
   benchmark is a CFR *among ascertained cases* in earlier, better-ascertained outbreaks, so using
   it as the true CFR biases ρ_C upward; this outbreak's far worse care access biases the true CFR
   upward, which cuts the other way. The health-worker anchor is now 10 days fresher (49/170 =
   28.8%) and essentially unchanged, but its **resolved-case** breakdown has been stale since
   5 August, and health workers get the earliest and best care, so it is a **lower bound** on the
   population true CFR.
3. **`CFR_adj` rests on an assumed delay shape.** No *confirmation*-to-death distribution exists in
   the repo; the gamma shape is assumed and the 3–10 d span moves `CFR_adj` across 0.505–0.558,
   which is propagated. The estimate improved again partly because growth decelerated (`u_T`
   0.918 → 0.932); if that deceleration is itself a reporting artefact rather than real, `u_T` is
   overstated and `CFR_adj` understated.
4. **`ρ_out` for DRC deaths** is still the weakest-evidenced input and the dominant lever on ρ_D
   (0.470 → 0.795 moves the death factor 1.74 → 1.31). The three routes now disagree by more than
   last week — direct swab ratio 0.714, cumulative-weighted 0.608, consistency inversion 0.729 —
   and the swab ratios have *all-cause* death alerts in the denominator, so they bound rather than
   measure the quantity. Escape without any alert — clandestine burial, a body removed by the
   family before the team arrives — is repeatedly described and never quantified. Dalziel 2018
   tells us the plateau of this channel is somewhere in 0.6–0.85 for a maturing response, which is
   why the prior is centred at 0.630 with an open upper tail.
5. **The community-death share turned back up.** The weekly outside-network share rose 56.6% →
   63.3% in the anchor week, reversing two weeks of decline, at the same time as the swab ratio
   improved. Both cannot be extrapolated: a rising community share with rising swab coverage is
   consistent either with genuinely worse care access or with the burial channel simply finding
   more of what was always there. Held in `f`'s upper half rather than in a shifted median.
6. **The assault wave on burial and swabbing teams has not stopped.** A machete attack at Mambasa
   (29 Aug), a body released by security at Magambe before swabbing (26 Aug, repeated in the
   challenges of 27–30 Aug), a body left unswabbed at Mangina for insecurity (25 Aug), assaults at
   Isiro and Pawa, a burial-team member killed in a road accident and two assaulted at Rwampara
   (24 Aug), and nine bodies unswabbed for resistance on the anchor day itself. If teams stand down
   or require escorts, `ρ_out` falls and the death factor rises. That risk is in the lower tail,
   not the median.
7. **The outbreak's start date is contested in two directions.** WHO's February 2026 framing
   (genomic; US CDC back-inferred 19 February) and the medRxiv 19 April back-calculation cannot both
   be right, and neither gives a pre-declaration case count. My few-per-cent sizing rests on
   phylodynamic back-extrapolation from in-repo tMRCA and doubling-time estimates, bounded above by
   a single unpublished retrospective line list (>500 suspected events) and below by the
   back-calculation (~20–38 cases at declaration). If a substantial ancestral pre-declaration
   epidemic is later confirmed, both DRC rates fall further.
8. **The two contact-tracing denominators are now partly, but only partly, reconciled.** WHO's IHR
   EC report supplies an institutional 13-listed-contacts-per-case that matches the repo-derived
   14.2, and an explicit ~20%-of-cases-from-contacts and ~40%-linked-to-a-chain. But AP still says
   16% of expected and Al Jazeera still says >85%, on the other denominator, and Africa CDC's
   40–60-per-case expectation is an operational target rather than a measured exposure
   distribution. The stream is used directionally only.
9. **Pillar reporting is deteriorating on the streams that matter most for ascertainment.** Whole
   provinces dropped out of the national alert table on 25, 26 and 28 August; national alert
   verification fell to 77.4% on 29 August; 11 of Ituri's health zones failed to transmit
   contact-follow-up data on 24 August; 329 Ituri treatment-centre deaths remain unallocated by
   health zone. `resid` = 0.920 is a judgement about how much of the true national total those gaps
   hide, and it is not directly measurable.
10. **Uganda rests on one probable event and a static dashboard.** `p_prob` alone moves ρ_D from
    ~0.76 (0.30) to ~0.61 (0.96), and the Bernoulli treatment of the same event moves the 95th
    percentile of ρ_D from 0.802 to 0.965. No statistic computed from 20 cases and 2 deaths can
    discipline this. The **date of Uganda's last case is now contested by two WHO-family documents**
    (ECDC week 35: 21 June; WHO IHR EC, 28 August: 16 July), and the dashboard has been static for
    35 days, so nothing new can move this estimate either way.
11. **Permanent undercount vs backfill.** The 22 Jul harmonisation showed ~14.5% of the eventual
    count could be pending at an instant. Anchoring 39 days after it, on a row that closes
    arithmetically against the previous day on both metrics, minimises but does not eliminate the
    pending share, so a modest late-reporting component remains folded into the lower tail of
    `reporting_rate` rather than stripped out.
12. **The anchor's values are still a repair of a mis-slotted row.** The CSV row for 30 August
    reads `39, , 6100`; 6,100 is the cumulative case count in the recovered column and 39 is the
    day's deaths in the case column. The repair is corroborated by SitRep N°108's narration, by
    monotonicity, and by both arithmetic closures (6,041 + 59 = 6,100; 2,911 + 19 + 20 = 2,950).
    Ten other rows in the anchor month required similar repairs (§2a). If the repairs are wrong the
    whole DRC estimate shifts.

## 9. Self-check performed

Executed programmatically over the written CSV by
`reasoning/2026-09-01_underreporting-full_selfcheck.py` — **all PASS**:

- Header exactly `forecast_date,anchor_date,country,metric,quantity,median,lo50,hi50,lo90,hi90`;
  no `horizon` / `days_from_anchor` column. **Pass**
- 12 rows total, **6 per country**; `metric` ∈ {cases, deaths}; `quantity` ∈ {reporting_rate,
  underreporting_rate, underreporting_factor}; `forecast_date` = 2026-09-01 on all rows;
  `anchor_date` = 2026-08-30 (DRC) / 2026-07-28 (Uganda) on all rows. **Pass**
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
  is 2026-08-30; the metadata `insp_fallback` records INSP SitRep N°108 for that date and carries
  the value 6,100; `spread_summary.json` row 0 narrates "6,100 confirmed cases and 2,950 confirmed
  deaths" with DRC `status: active` and last confirmed case 2026-08-30; Uganda `status: ended` with
  last confirmed case 2026-06-21 and dashboard as of 2026-07-28 = 20 / 3,525 tested; France
  `status: ended` (single import) and Germany with no case dates (medevac) are both excluded.
  **Pass**
- CFR deconvolution intermediates: C_T = 6,100, D_T = 2,950, crude CFR = 0.4836, CFR_adj = 0.5189
  strictly between the crude and the resolved-case 0.6835, implied true CFR 0.338 inside the
  25–51% BDBV benchmark. **Pass**
