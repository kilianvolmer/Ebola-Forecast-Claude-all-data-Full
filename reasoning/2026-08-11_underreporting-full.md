# Underreporting (ascertainment) nowcast — 2026 Bundibugyo virus disease outbreak

**forecast_date:** 2026-08-11 (run context)
**Output CSV:** `forecasts/underreporting/2026-08-11_full.csv` (12 rows = 2 countries × 2 metrics × 3 quantities)
**Scripts:**
`reasoning/2026-08-11_underreporting-full_cfr-deconvolution.py`,
`reasoning/2026-08-11_underreporting-full_model.py`,
`reasoning/2026-08-11_underreporting-full_selfcheck.py`
**Prior run consulted as a prior, not copied:** `reasoning/2026-08-04_underreporting-full.md`.
Changes against it are flagged **[CHANGE vs 8-04]**.

**Estimand.** `reporting_rate` (ρ) = reported **laboratory-confirmed** count at `anchor_date`
divided by the **true** cumulative number of symptomatic BDBV cases (cases) / deaths in BDBV cases
(deaths) occurring on or before that date. This is a **present-state nowcast of the permanent
undercount** — events never captured — and is distinct from late-reporting backfill. It is **not**
a +1..+4-week forecast of counts, regime or spillover; there is no `horizon` column.

**Case definition of the target.** "Cases" = symptomatic disease meeting the national case
definition; asymptomatic/paucisymptomatic infection is **excluded** from the denominator.
"Reported" = the confirmed count only, which is what the repo series carries; epi-linked unswabbed
**probable** cases and deaths are therefore part of the *true* total but not of the *reported*
total, and that is a quantified part of the gap in both countries.

**Headline result**

| Country | Metric | ρ (median) | 50% | 90% | underreporting factor |
|---|---|---|---|---|---|
| DRC | cases | 0.440 | 0.392–0.494 | 0.329–0.581 | **2.27** (90% 1.72–3.04) |
| DRC | deaths | 0.625 | 0.580–0.672 | 0.518–0.740 | **1.60** (90% 1.35–1.93) |
| Uganda | cases | 0.853 | 0.796–0.911 | 0.685–0.950 | **1.17** (90% 1.05–1.46) |
| Uganda | deaths | 0.651 | 0.583–0.705 | 0.454–0.793 | **1.54** (90% 1.26–2.20) |

---

## 1. Countries in and out

| Country | Status in repo | In estimate? | Why |
|---|---|---|---|
| **DR Congo** | `status: active`, last confirmed case **2026-08-07**, 5 provinces (Ituri, North Kivu, Haut-Uélé, Tshopo, South Kivu), **53 health zones** by 5 Aug with Gombari (Haut-Uélé) and Bafwasende (Tshopo) newly affected | **Yes** | Sustained, still-expanding community transmission |
| **Uganda** | `status: ended` — MoH declared the outbreak **over on 28 July 2026**; 20 confirmed (15 imported + 5 local), last confirmed case **2026-06-21**, 0 active contacts | **Yes, with a status caveat** | Not a single imported case: a documented **local secondary chain** of 5 cases including health workers and the driver of the index case. Transmission is no longer ongoing, so this is a **terminal (final) cumulative** ascertainment estimate for a closed chain, not a live one. Retained because the brief names cross-border Uganda and because the final undercount is a well-defined quantity |
| France | `status: silent`; 1 imported case (an ALIMA intensivist symptomatic on a flight, notified 24 Jun 2026), **no secondary transmission** among contacts | **No** | Single imported/recovered case — excluded per the brief |
| Germany | 1 **medevac** (US humanitarian worker, Frankfurt high-isolation unit) | **No** | Single medevac-only case — excluded per the brief |

Sources: `data/spread-summaries/spread_summary.json` rows 0, 5, 41, 58, 64, 65;
`data/web_research/effectiveness_summary.json` idx 0 (53 health zones), idx 9.

## 2. Anchors and reported counts (all in-repo)

| Country | `anchor_date` | Confirmed cases | Confirmed deaths | Recovered | Source |
|---|---|---|---|---|---|
| DRC | **2026-08-08** | **4,209** | **1,916** | 828 | `data/processed/DRC_numerical_data_daily.csv` last row; `..._metadata.json` records `latest_date: 2026-08-08` for all three INSP GitHub series (INRB-UMIE/BDBV2026-Data) |
| Uganda | **2026-07-28** | **20** | **2** | 18 | `data/processed/uganda/numerical_data_uganda_numerical_values.csv`; metadata `dashboard_as_of_date: 2026-07-28` — also the end-of-outbreak declaration date |

Per-country anchors, because the two national reporting streams have different as-of dates (DRC
3 days, Uganda 14 days behind `forecast_date`).

Derived at the DRC anchor: crude confirmed CFR = 1916/4209 = **0.4552**; resolved-case CFR =
1916/2744 = **0.6983**; share of confirmed cases with a known outcome = 2744/4209 = **0.6519**.

**Two rows of the refreshed DRC series were excluded as unusable**, both handled by a generic
filter in the deconvolution script:
* `2026-08-05` — cases/deaths blank (only the under-investigation column parsed).
* `2026-08-06` — a **parse artefact**: the extractor captured the sitrep's *daily increments*
  (5 cases, 53 deaths, 3 recovered, 2 in isolation) into the *cumulative* columns, which breaks
  monotonicity against 3,973/1,801 on 4 Aug. Treating it as cumulative would be catastrophic.

**The anchor row validates exactly.** 4,209 − 3,973 = **+236 cases** over 4 Aug → 8 Aug, which is
precisely the sum of the daily confirmations INSP published for the three intervening reporting
days: **80 (5 Aug) + 67 (6 Aug) + 89 (7 Aug) = 236** (`context_summary.json` idx 17;
`npi_summary.json` idx 5). So the anchor is a **clean accumulation, not a harmonisation** — which
is what the estimand needs. Deaths rose +115 over the same span.

**Reconciliation on matching dates.** `other_findings_summary.json` idx 8 records that outlets
attribute the *same* cumulative pairs to different institutions and use different as-of dates:
Al Jazeera gives 3,802/1,707 on 4 Aug, 3,973/1,801 on 6 Aug and 4,053/1,850 on 7 Aug citing the
health ministry; by 10 Aug Al Jazeera and AP/PBS report "about 4,200 cases and more than 1,900
deaths". Per the reconciliation rule the **WHO/INSP-aligned repo series is used** throughout; the
aggregator figures agree with it to within a reporting day and are used only as a cross-check
(the 10 Aug "~4,200 / >1,900" matches the repo's 4,209/1,916 at 8 Aug). Earlier
government-communication figures (3,442/1,521 for 30 July) are discarded as less authoritative.
The **22 Jul 2026 INSP harmonisation** (cases 2,536 → 2,905, deaths 1,033 → 1,269 in one day,
footnoted as database integration rather than 24-hour notifications) is treated as a
**retrospective reallocation** and handled explicitly in the delay-adjusted CFR, not as incident
cases; the anchor sits **17 days clear of it**.

## 3. Method

**(a) CFR deconvolution / severity-based ascertainment**, as implemented in the Epiverse-TRACE
`cfr` R package (`cfr::cfr_static`, `cfr::estimate_ascertainment`,
<https://cran.r-project.org/web/packages/cfr/vignettes/cfr.html>), whose delay adjustment follows
**Nishiura H, Klinkenberg D, Roberts M, Heesterbeek JAP. PLoS ONE 2009;4(8):e6852**:

  `u_T = Σ_i c_i F(T−i) / Σ_i c_i`,  `CFR_adj = D_T /(C_T · u_T)`, F = CDF of the report-to-death delay.

`estimate_ascertainment` inverts this as ascertainment = baseline severity ÷ delay-adjusted CFR
(verified from the vignette). That standard form implicitly assumes deaths are perfectly
ascertained; here it is generalised through the coherence identity, which keeps the two metrics
tied together instead of set independently:
`c_true = D_true/C_true = CFR_adj · ρ_C/ρ_D`  ⇒  **`ρ_C = (c_true / CFR_adj) · ρ_D`**.

**(b) Capture–recapture benchmarks** for the death / case-finding channels:
- **Gignoux E, et al. Emerg Infect Dis 2015;21(12):2265–7** (Montserrado County, Liberia,
  1 Jun–14 Aug 2014): two-source Chapman CRC on the MoHSW investigation database (227) and the
  ELWA ETU registry (99), 25 in both, **301 unique recorded cases → 876 (95% CI 608–1,143)**, i.e.
  a **2.91× undercount (CI 2.02–3.80×)**. Verified from
  <https://pmc.ncbi.nlm.nih.gov/articles/PMC4672419/>.
  **[CHANGE vs 8-04]** the prior run recorded the recorded-case total as 326 (= 227+99, which
  double-counts the 25 overlaps) and the factor as ~2.7×; the correct unique total is 301 and the
  factor 2.91×. Used as an order-of-magnitude external plausibility check only, not as an input.
- **Rothstein JD, et al. Emerg Infect Dis 2021;27(12)** (unilist CRC, Beni Health Zone, DRC,
  31 Jul 2018–26 Apr 2020): contact-tracing sensitivity **99% (95% CI 0.99–0.99)** for
  case-patients *with any contacts* but only **49% (95% CI 0.43–0.55)** for case-patients *with
  infected contacts* (wave 1 24%, wave 2 48%). Verified from
  <https://wwwnc.cdc.gov/eid/article/27/12/20-4958_article>.
- The outbreak's **own** in-repo record review (Mongbwalu, §4a).

**(c) Delay distribution.** Gamma, means 3–10 d (sd scaled), because the DRC series is dated by
**confirmation/report**, not symptom onset, so confirmation-to-death is shorter than onset-to-death.
**[CHANGE vs 8-04] the anchor for this is now in-repo rather than external**: WHO (2 Aug) reports a
**median interval of eight days from symptom onset to death, with almost half of deaths occurring
within the first week of illness** (`context_summary.json` idx 141). With confirmation typically
some days after onset, a 5-day central confirmation-to-death mean is well supported.

**(d) True-CFR benchmark (labelled).** **BDBV historical CFR 25%–51%** — Boatemaa, Osei & Forkuo,
PRISMA-ScR scoping review of 100 studies (4,379 records screened), *BMC Infect Dis*, 9 Jul 2026,
recorded in `data/web_research/flexible_summary.json` idx 24; independently corroborated there by
**US CDC MMWR, 11 Jun 2026 (25%–50% in the 2007 and 2012 BDBV outbreaks)**.

**(e) Monte Carlo.** 800,000 joint draws over all inputs. The WHO stated case multiplier enters as
an **importance-weighting likelihood** on ρ_C so that ρ_C and ρ_D stay jointly coherent through the
identity. Uganda uses a component-accounting route instead (§5) because the CFR route is
uninformative at n = 20 (2 deaths in 20 cases gives an exact binomial 95% CI of 1.2%–31.7%,
spanning the whole benchmark).

**(f) [CHANGE vs 8-04] Prior-elicitation fidelity fixed.** Priors are elicited as
(median, 5th, 95th) and those intervals are **asymmetric**, which a single-sigma logit-/log-normal
cannot honour. The prior run averaged the two one-sided sigmas, which silently widened the tighter
tail — a stated `ρ_etc` 90% of [0.90, 0.993] was actually sampled as **[0.865, 0.989]**, and
`resid` [0.85, 0.99] as [0.776, 0.978]. This run uses a **two-piece ("split") normal** on the
logit/log scale, which reproduces the median and **both** stated bounds exactly. Verified for all
nine bounded priors in the self-check (all PASS, max deviation < 0.002). This is a fidelity fix,
not a re-specification: it makes the documented priors the priors actually used.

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
| **Outside-network death share `f`** | Africa CDC DG Kaseya (7 Aug): **67% of deaths in the preceding week** occurred in communities rather than health facilities. INSP national daily community share among confirmed deaths: 20/36 (1 Aug), 30/44 = 68.2% (3 Aug), 37/52 = **71.2%** (4 Aug), 33/49 = 67.3% (5 Aug) — **pooled 120/181 = 66.3%**, against 51.7% for 26 Jul–1 Aug last week. Radio Okapi (Ituri as at 6 Aug): 35 of 47 deaths in 24 h in the community = **74.5%**. North Kivu cumulative **209 of 285 confirmed deaths (73.3%)**. WHO AFRO RD (17 Jul): "approximately two-thirds". The repo itself records the share as **"not improving"** | `effectiveness_summary.json` idx 12; `context_summary.json` idx 141, 95; `flexible_summary.json` idx 36 | **0.67**, 90% [0.58, 0.75] **[CHANGE vs 8-04: 0.65 → 0.67]**. Tempered by WHO's own note that ~**30% of "community deaths" occur in non-designated health facilities** rather than in the community — those are more capturable than a home death, which is why `ρ_out` is not driven to the floor |
| **In-network death capture `ρ_etc`** | North Kivu tracks intra-treatment-centre mortality patient-by-patient (**39% on both 6 and 7 Aug**, on cumulative admissions of 235 and 247; 36% on 4–5 Aug), so the denominator is followed individually; facility swab coverage near-complete | `context_summary.json` idx 95 | **0.96**, 90% [0.90, 0.993]. Small residual loss because **Haut-Uélé files no case-management table at all**, so its admissions and exits are undocumented, and Tshopo logged an escapee on 5 Aug |
| **`ρ_out`** — direct route | Ituri **post-mortem swabs per death alert**: 34/71 = 47.9% (1 Aug), 60/99 = 60.6% (2 Aug), 55/78 = 70.5% (3 Aug), 63/83 = 75.9% (4 Aug), 53/69 = 76.8% (5 Aug), 44/74 = 59.5% (7 Aug) — **pooled 309/474 = 65.2%**, up from 53.2% last week. SDB completion 76–82%; cumulative **2,914 SDB on 3,583 death alerts = 81.3%** (5 Aug). North Kivu **swabbed and secured all 33 notified bodies** (1 Aug and 5 Aug). Tshopo: **8 of 9 community deaths (89%)** received an SDB | `npi_summary.json` idx 4; `context_summary.json` idx 63, 70, 152 | Recent-period central ~**0.65** |
| **`ρ_out`** — cumulative internal-consistency route | Inverting `g = f·ρ_out /[f·ρ_out+(1−f)·ρ_etc]` on WHO's **cumulative** observed share `g = 0.554` (2 Aug) at f = 0.67: `ρ_out/ρ_etc = [g/(1−g)]·[(1−f)/f] = 1.2422 × 0.4925 = 0.612`, so with ρ_etc = 0.96, **ρ_out ≈ 0.587** | `context_summary.json` idx 141 (WHO: "more than half (55.4%) of all confirmed deaths continue to occur outside designated treatment facilities") | Independent of the swab ratios and lands in the same place |
| **`ρ_out`** — **cumulative weighting [CHANGE vs 8-04]** | The estimand is **cumulative**, so the recent improvement must be blended with the worse earlier regime. **999 of the 1,916 cumulative deaths (52.1%) accrued on or before 20 Jul**; early-regime ρ_out ≈ 0.54, recent ≈ 0.65 ⇒ `0.521×0.54 + 0.479×0.65 = 0.593` | repo series; `npi_summary.json` idx 4 | The prior run applied a *daily-mean* share as if cumulative; correcting this is why ρ_out rises only to 0.59, not to 0.65 |
| **`ρ_out`** — floor and coverage gaps | Mongbwalu retrospective review, 1 Apr–14 May 2026: 256 records, **57 hospital deaths**; a meeting of five health-area nurses surfaced **45 further community deaths never notified** ⇒ notification rate 57/102 = **0.559** at outbreak onset. Against that: burial-pillar reporting completeness **fell to 10 of 29 health zones (34%)** on 7 Aug (from 13–16 of 32); **6 SDBs not carried out at Aru, Mangala and Mandima** through community resistance (7 Aug); failed SDBs at Bambu, Nyankunde, Rwampara, Tchomia (6 Aug); a body **taken away by the family at Isiro** amid disease denial (7 Aug, the first such event in Haut-Uélé) | `context_summary.json` idx 13, 176; `npi_summary.json` idx 4 | **Median 0.59, 90% [0.44, 0.76]** **[CHANGE vs 8-04: 0.54 → 0.59]**. The alert denominators are **all-cause death alerts**, so these ratios bound capture *given an alert*; the never-alerted clandestine-burial fraction is outside the measure entirely, which is what the lower tail carries |
| **Residual national reporting loss `resid`** | On 7 Aug alerts were recorded "in the **four provinces reporting for the day**" and **Tshopo transmitted no laboratory data**; North Kivu laboratory reporting incomplete; Haut-Uélé filed no alert table on 5 Aug and no case-management table; Africa CDC (6 Aug) **carried the contacts denominator and the health-worker total forward for want of an update** and says health-worker deaths "require reconciliation"; INSP's epi curve rests on only **3,066 of 3,874 confirmed cases with vital status and onset date (79.1%)**; internal inconsistencies persist (1,851 vs 1,850 deaths on 5 Aug; **15 new deaths on the cover vs 42 in the key messages** on 6 Aug; the non-regression rule breached); providers and security personnel at the **Mukulia point of control assaulted by provincial deputies** and the Vulindi equipment removed (7 Aug); INSP's standing footnote since 25 May: **"deaths among confirmed cases are underestimated because diagnostic confirmation is late"** | `npi_summary.json` idx 0, 5; `context_summary.json` idx 17, 1, 179 | **0.925**, 90% [0.85, 0.99] **[CHANGE vs 8-04: 0.92 → 0.925]** — marginally better (one province silent on the anchor date rather than two) but still lossy |
| **`pre_D` — pre-declaration block [NEW this run]** | WHO (10 Aug, Al Jazeera + AP/PBS) states the outbreak **began in February 2026**, not around the 15 May declaration, on **genomic sequencing**, with the AFRO RD saying **some early cases were wrongly attributed to malaria and typhoid** and testing initially focused on the Zaire species rather than Bundibugyo. In-repo genomics agree: INRB BEAST **tMRCA 8 Mar 2026 (95% HPD 1 Feb – 5 Apr)** and 15 Mar under SkyGrid, Volz & Franceschi 18 Mar; **doubling time 11.7 d (95% HPD 6.8–17.5)**. Mechanistically corroborated in *Nature Medicine*: all 19 early Bunia specimens tested **negative on the EBOV-specific GeneXpert assay**; only pan-Orthoebolavirus assays and sequencing confirmed BDBV | `other_findings_summary.json` idx 22; `effectiveness_summary.json` idx 23; `flexible_summary.json` idx 0, 1, 67 | **0.965**, 90% [0.930, 0.990] — see the sizing note below |

**Sizing `pre_D` / `pre_C` honestly.** The February-start finding is epidemiologically important —
it shows routine surveillance and laboratory triage failed for ~3 months — but its *arithmetic*
contribution to the **cumulative** undercount is **small**, because exponential growth back-loads
cumulative incidence. From tMRCA 8 Mar to the 15 May declaration is 68 days = 5.8 doublings at
11.7 d; from tMRCA to the 8 Aug anchor is 153 days = 13.1 doublings. Pure phylodynamic
back-extrapolation therefore puts the pre-declaration cumulative block at
`2^5.8 / 2^13.1 ≈ 0.6%` of the total. In-repo evidence pushes it up: the Mongbwalu review found
**45 unnotified community deaths alongside 57 hospital deaths in one health zone** for 1 Apr–14 May
(against 4 confirmed deaths *nationally* on 14 May), and a medRxiv preprint cites an unpublished
retrospective investigation documenting **>500 suspected events from mid-January to 15 May**.
But the same preprint's ABC-SMC analysis puts **68.7–89.3% posterior probability on the early
mortality being *not* one continuous ancestral chain** (repeated zoonotic introduction or
substantially non-ancestral mortality), which caps how much of it can be attributed to this
outbreak. Net: a **few per cent**, larger for deaths (the review specifically documented unnotified
*deaths*) than for cases ⇒ `pre_D` 0.965, `pre_C` 0.970. Dropping the block entirely would move
the death factor 1.57 → 1.52 and the case factor 2.24 → 2.18 (§7 sensitivity table), so it is a
real but second-order lever. Flagging it as a *headline* driver would be overreacting to a headline.

| Cross-check (not an input) | Health-worker deaths: INSP totals 141 Ituri (43 deaths) + 14 North Kivu (3) + 4 Haut-Uélé at 5 Aug; Africa CDC carries **154 health-worker/frontline cases** for DRC 4–7 Aug and says they "require reconciliation"; WHO's 2 Aug cover page gives 140 cases / 43 deaths while its own IPC narrative repeats the previous week's 123 / 37 unchanged | `context_summary.json` idx 1 | Official counts **match or exceed** the aggregators, so no HCW death undercount is evidenced. Neutral; supports `ρ_etc` being high for tracked groups |

**Arithmetic at the medians:** `(1−0.67)·0.96 + 0.67·0.59 = 0.3168 + 0.3953 = 0.7121`;
`× 0.925 = 0.6587`; `× 0.965 = 0.6357`. Monte Carlo median (unweighted) **0.6395**; after the joint
WHO weighting (which correlates ρ_D with ρ_C through the identity) the posterior median is
**ρ_D = 0.625** (factor 1.60).

### 4b. Cases (ρ_C)

Delay-adjusted CFR from `2026-08-11_underreporting-full_cfr-deconvolution.py`
(sitrep dates 2026-05-14 → 2026-08-08 interpolated to a daily grid and differenced; the 8-05 and
8-06 rows dropped as above):

| delay mean (sd) | u_T | CFR_adj as-reported | CFR_adj de-harmonised |
|---|---|---|---|
| 3 (2.5) | 0.947 | 0.4807 | 0.4806 |
| 4 (3.0) | 0.930 | 0.4893 | 0.4892 |
| **5 (4.0)** | **0.911** | **0.4994** | **0.4989** |
| 6 (4.5) | 0.893 | 0.5097 | 0.5087 |
| 8 (6.0) | 0.853 | 0.5335 | 0.5303 |
| 10 (7.0) | 0.813 | 0.5597 | 0.5536 |

Central **CFR_adj = 0.499** (mean of the two 5-day treatments), full range 0.481–0.560; carried as
split-lognormal (median 0.499, 5–95% 0.472–0.565). Sanity: it sits between the crude 0.455 and the
resolved-case upper bound 0.698. ✔ **[CHANGE vs 8-04: CFR_adj 0.505 → 0.499]** — the crude CFR rose
(0.449 → 0.455) but `u_T` rose more (0.886 → 0.911) because daily confirmations eased from ~77/day
to ~66/day, so more of the series has a resolved outcome.

| Signal | Value at/near the anchor | Source | Direction / magnitude |
|---|---|---|---|
| **Elevated delay-adjusted CFR vs benchmark** (primary) | `CFR_adj = 0.499` (0.472–0.565) against a BDBV benchmark of **25%–51%** | benchmark: `flexible_summary.json` idx 24 | CFR_adj sits at the **top** of the benchmark ⇒ missed milder cases |
| **`c_true` internal anchor** — best-ascertained subgroup | INSP frontline-personnel register, Ituri 5 Aug: **141 confirmed, 43 deaths, 71 recovered, 24 hospitalised** ⇒ crude CFR 30.5%, **resolved-case CFR 43/114 = 37.7%**. North Kivu **intra-treatment-centre mortality 36–39%** | `context_summary.json` idx 1, 95 | Health workers are the subgroup with near-complete case ascertainment (occupational monitoring, testing on symptom onset), and their ~30–38% CFR sits well below the national confirmed 45.5%. `c_true` median **0.38**, 90% [0.28, 0.50] (unchanged; the register barely moved, 140 → 141) |
| **WHO's own stated multiplier** (external likelihood) | WHO DG: true cases "could be **more than double**" the government figures (Al Jazeera 25 Jul); WHO estimating the true scale at **"two to four times"** official (STAT/AP 22 Jul) | `other_findings_summary.json` idx 1 | Split-lognormal on the factor, median **2.8**, 90% [1.80, 4.60] ⇒ ρ_C 0.22–0.56. **Now 17–20 days stale and NOT refreshed in this run's web pass** — the interval is widened slightly for that, but it is retained at full weight as the conservative choice |
| **Transmission outside known chains — improving** | **60–70% of new cases** arising outside monitored contacts, attributed to Africa CDC's Kaseya by AP/ABC (5 Aug), Al Jazeera (6 Aug), Euronews (5 Aug) and AP/PBS (10 Aug); Mongabay (3 Aug) instead cites WHO for **80%**. No outlet reconciles the two | `other_findings_summary.json` idx 0; `effectiveness_summary.json` idx 0 | **[CHANGE vs 8-04]** better than the >80% that prevailed last week, but still far worse than DRC 2018–20 (Rothstein: 99% CRC sensitivity for cases with any contacts). Used directionally |
| **Contact-list *quality* — new and bad [NEW this run]** | Kaseya (Health Policy Watch, 7 Aug): DRC lists on average **about 10 contacts per patient against more than 40 per patient in Uganda**, and "**contact lists do not mean anything because they are not accurate**" | `other_findings_summary.json` idx 0; `effectiveness_summary.json` idx 9 | A **~4× shortfall in exposures enumerated per case**. This is the signal that explains why the *follow-up percentage* improved while ascertainment did not: the denominator itself is thin. Strong downward pressure on ρ_C; it largely cancels the improvement in the row above |
| **Contact follow-up — improving on its own denominator** | National **83.4% on 7 Aug (14,923/17,896)**, up from 75.3% (4 Aug) and 77.7% (5 Aug); Ituri **88.8%**, North Kivu 77.1%, Haut-Uélé **50.1%**. INSP's stated threshold shifted from 95% to "close to the 85% threshold". The government's own X channel gives 77.7% at 5 Aug, and a **3–4 point drift down over five weeks** (81.3% at 28 Jun → 78.6% at 9 Jul → 77.7% at 5 Aug). Africa CDC's rival denominator: of ~**97,000** contacts that should have been traced only ~10,000 identified (**<9%**) | `npi_summary.json` idx 3; `effectiveness_summary.json` idx 0 | Used **directionally**: the repo itself flags the <9%-of-expected vs ~78–83%-of-listed denominators as unreconciled, and Kaseya's list-quality finding shows the listed-contact measure is the weaker one |
| **Testing — plateaued, not still improving** | Ituri apparent positivity 25.2% (2 Aug), 23.3% (3 Aug), **36.8% (4 Aug)**, 20.8% (6 Aug); national **326 samples / 89 positive = 27.3% (7 Aug)** and 360 samples / 67 cases (6 Aug), on Ituri volumes of 202–297/day. WHO: **19 diagnostic laboratories** operational across five provinces (29 Jul), 54 laboratory experts, 2,496 PCR kits, 14,000 RadiOne tests, North Kivu backlog cleared. But **only 1 of Haut-Uélé's 13 planned laboratories** is operational and the Rwampara, Fataki, Bambu-mine, Boga and Mambasa proximity labs are still "being installed"; Tshopo returned **no result at all** on 3, 4 and 7 Aug | `npi_summary.json` idx 5 | **[CHANGE vs 8-04]** last week's halving of Ituri positivity has **not continued**; the 4 Aug spike to 36.8% and the volume-weighted 32.1% to 30 Jul say the testing net stopped widening. Neutral-to-slightly-negative, where last week it was the single biggest improvement |
| **Provincial CFR heterogeneity** | At/near the anchor: **North Kivu 67.0% (7 Aug)** — highest in the country — Tshopo 71.4%, Haut-Uélé 58.2%, **Ituri 42.7%**, South Kivu 33.3%; national 45.5%. INSP reads the ~25-point NK–Ituri gap as "probably reflecting later detection", and from 13–14 Jul explicitly as "compatible with late detection of cases and **under-notification of less severe forms**". Africa CDC repeats on 4, 5 and 6 Aug that late detection remains a concern in North Kivu | `context_summary.json` idx 95 | Ituri's 42.7% is inside the benchmark; NK's 67.0% is far above it. Under-ascertainment of cases is concentrated in NK, Tshopo and Haut-Uélé. A medRxiv beta-binomial analysis (30 Jul) concludes health-zone CFRs "index surveillance heterogeneity, ascertainment and administrative reporting rather than biological severity" — i.e. this signal reads as ascertainment, which is how it is used |
| **Geographic expansion into worse-ascertained ground** | **53 health zones** in five provinces by 5 Aug, with **Gombari (Haut-Uélé)** and **Bafwasende (Tshopo)** newly affected, both imported along the Nia-Nia/PK-51 axis. Haut-Uélé community reach is thin: only **4 of the province's 14 radios** broadcasting, 1,231 people reached in 351 home visits (7 Aug); its contact follow-up is 50.1% | `effectiveness_summary.json` idx 0; `context_summary.json` idx 171; `spread_summary.json` rows 64, 65 | The growth front is the least-ascertained ground. Downward |
| **Care-seeking and access barriers** | Persistent community challenges listed by INSP for 7 Aug: **denial of the disease, demotivation of response actors**, and vaccine expectations. Isiro: **body removed by the family** amid burial opposition (7 Aug). Tshopo: an **escapee** from the treatment centre (5 Aug). Responder pay: the daily risk premium **halved from US$25 to US$12** and Mongbwalu general referral hospital was **blockaded on 3 Aug** over three months of arrears, with police dispersing protesters; >12,000 responders in Ituri alone. Al Jazeera (10 Aug) lists rebel-group threats, limited access, PPE shortages and displaced populations without clean water. ~90% of cases in remote Ituri with M23/ADF-driven access loss; a Tshopo IDP camp scored **19.4% on IPC** and Tshopo has a unidirectional triage circuit in only **6% (5/81)** of its facilities | `context_summary.json` idx 176, 177, 178; `effectiveness_summary.json` idx 5, 14, 18; `other_findings_summary.json` idx 15; `context_summary.json` idx 152 | All push ρ_C down and widen the case–death gap: a death is a visible event attached to an alert/burial pipeline, a surviving mild case leaves no trace |
| **Indirect corroboration of care avoidance** | UNFPA via AP: weekly maternal deaths in Ituri rose from **3.1 (pre-outbreak 2026) to 5.8 (25 May–19 Jul)**, and the share of maternal deaths **outside** health centres from **9.1% to 17.4%** | `other_findings_summary.json` idx 12 | Independent, non-Ebola evidence that facility avoidance roughly doubled — the mechanism that hides mild cases. Context, not an input |
| **Counter-signal: incident death-to-case ratio rose** | Over the 7 days to the anchor, cases +461 and deaths +259 ⇒ incident ratio **0.562**, against 0.500 (+540/+270) for the 7 days to 2 Aug | repo series | **Cuts against** the improvement story: at the margin, deaths are being added faster than cases. Kept in the lower tail of ρ_C rather than moving the median, because a 4-day cumulative step (4 → 8 Aug) cannot be attributed by day with confidence |
| **Count harmonisation / classification** | The 22 Jul integration raised cases 2,536 → 2,905 (+14.5%); the Ituri frontline-personnel cumulative **fell by two** through reclassification, which INSP says "breaches the non-regression rule"; the IPC pillar's separate count of contaminated providers (134/2,884) has contradicted the surveillance register (140/141) for several editions | `context_summary.json` idx 1, 13, 17 | Backfill/classification channel, deliberately anchored 17 days clear of |

**Arithmetic:** CFR-route `ρ_C = (0.38 / 0.499) · 0.6357 · (0.970/0.965) = 0.7615 · 0.6357 · 1.005
= 0.4866` at the medians (MC median 0.481). Pooling the WHO 2–4× likelihood pulls it to a posterior
median **ρ_C = 0.440** (factor 2.27).

**Coherence check.** Implied eventual true CFR `= CFR_adj · ρ_C/ρ_D = 0.499 · 0.440/0.625 = 0.352`
— comfortably inside the 25–51% BDBV benchmark and close to the health-worker resolved-case CFR of
0.377. ✔ The ratio of the *implied totals to date* (3,065/9,557 = 0.321) is lower, as it must be:
**1,465 of the 4,209 confirmed cases have no recorded outcome yet** (outcome-known share 0.652), so
deaths-to-date ÷ cases-to-date is right-censored below the eventual CFR. ✔

### 4c. Implied corrected totals (context only — not the deliverable)

- Cases: 4,209 / 0.440 ≈ **9,560** (90% ≈ 7,240 – 12,790)
- Deaths: 1,916 / 0.625 ≈ **3,065** (90% ≈ 2,590 – 3,700)

Consistency with the death mechanism: 3,065 true deaths × 0.67 outside-network ≈ 2,054, of which
1,916 × 0.554 (WHO's cumulative observed outside share) ≈ 1,061 are captured ⇒ implied
ρ_out ≈ 0.52, inside its prior and towards the cumulative-weighted low end. ✔
For scale only, these sit between the WHO stochastic SEIRD central scenario (~8,210 cases by
September 2026; Chamla et al., *Lancet Infect Dis* 2026) and the US CDC branching-process
20%-isolation scenario (65% of simulations ≥20,000 cases by 22 Aug; *MMWR* 2026;75(22)) — both
recorded in `flexible_summary.json` idx 4, 5. Neither was used as an input.

---

## 5. Uganda — signal by signal

**Status.** Uganda's MoH declared the outbreak **over on 28 July 2026**; the repo carries
`status: ended` with the last confirmed case on **21 June 2026** and 0 active contacts. The
estimate is therefore the **final** cumulative ascertainment of a closed 20-case chain, not a live
nowcast. `other_findings_summary.json` idx 10 records that outlets give **incompatible accounts of
the 42-day rule** (Al Jazeera: completed, counted from the 16 June discharge of the last locally
infected patient; Xinhua: an early declaration justified on epidemiological grounds after the
16 July discharge; earlier reporting implied a countdown ending ~27 August). If the declaration was
early, a late undetected chain is marginally more possible — carried in the lower tail of ρ_C.
`effectiveness_summary.json` idx 9 (updated to 7 Aug) still records containment as `working` with
no new cases.

Component accounting is used because the CFR route is uninformative at n = 20:

`T_C = 20 + p_prob + U_C`, `T_D = 2 + p_prob + U_C·cfr_u`, `ρ_C = 20/T_C`, `ρ_D = 2/T_D`.

| Component | Value | Evidence | Source |
|---|---|---|---|
| **`p_prob`** — probability WHO's **1 probable case / 1 probable death** is a true BDBV case-and-death | **0.70**, 90% [0.30, 0.96] **[CHANGE vs 8-04: 0.65 → 0.70]** | WHO's weekly external situation report **12 (data to 2 Aug 2026)** — one week fresher than last run's report 11 — still puts Uganda at **20 confirmed + 1 probable case and 2 confirmed + 1 probable death: 21 cases, 3 deaths, CFR 14.3%**, carried consistently by WHO since 30 May across a dozen weekly reports, while the MoH dashboard and Africa CDC report only the confirmed 20/2. The repo records that **"all suspected cases in Uganda were reclassified following investigation, so only confirmed and probable cases are reported"** — which argues the probable survived investigation. Because the same person is one case *and* one death, one probable event is 1/21 of the case total but **1/3 of the death total** | `spread_summary.json` rows 5, 6; `context_summary.json` idx 17 |
| **`U_C`** — symptomatic BDBV infections never captured by any channel (undetected importations) | split-lognormal, median **2.8**, 90% [0.4, 8.5] **[CHANGE vs 8-04: 3.0 → 2.8]** | *For a small U_C:* all **831/836** contacts identified since outbreak start completed 21-day follow-up, 0 remaining; **594/604 alerts verified (98.3%)**; **2,482 persons tested** at 0.81% cumulative positivity (contrast Ituri's 20–37%); 4 operational labs incl. mobile labs at Bwera and Arua with <24 h turnaround; >3,028 village health team members trained across 19 high-risk districts; **42+ days with no case**. **[NEW this run]** Kaseya (7 Aug): Uganda averaged **>40 contacts listed per patient against ~10 in DRC**, and all Ugandan patients received remdesivir — i.e. the contact net around each Ugandan case was ~4× denser than DRC's, which is direct evidence of thorough case investigation and is why the median is nudged down. *For a non-zero U_C:* 7 points of entry carried ~**4,357 passengers/day into Uganda** pre-closure (Kamango 1,308, Mutwanga 1,047, Mahagi 593, Aru 566, Ariwara 448, Boga 264, Binza 131) against only **2,105 inbound travellers** logged cumulatively; reported non-compliance with the border-market closure; case 2 was **treated for suspected malaria** before recognition; modelled syndromic screening lets **~73%** of infected travellers through; the last case was a **truck driver** on the DRC–Uganda corridor; DRC transmission continues in the adjacent Mahagi/Aru/Ariwara zones and has now expanded to 53 health zones; 19 Ugandan genomes show **two sub-groups** (low confidence); minor count inconsistencies (831 vs 836 contacts; 5 vs 6 local cases) | `numerical_data_uganda_numerical_values.csv`; `effectiveness_summary.json` idx 9; `npi_summary.json` idx 14, 16, 54, 60; `context_summary.json` idx 17; `data/raw/bdbv2026_mobility_data/data/cross-border-movements/processed/cross_border__poe_passengers__static.csv` (Imperial MRC GIDA, 18 May 2026); `acceptance_summary.json` idx 10; `flexible_summary.json` idx 15, 21 |
| **`cfr_u`** — CFR among the never-captured pool | **0.15**, 90% [0.04, 0.35] | Enriched in survivors by construction: nationwide **enhanced mortality surveillance with swabbing of non-trauma deaths** ran throughout (184 non-trauma deaths / 40 samples by 27–29 May; **456 / 212 (46%)** by 7 Jun; continuing nationwide through 26 Jul), so a death in an otherwise-undetected case had roughly a coin-flip chance of being swabbed and would then have become confirmed | `npi_summary.json` idx 54 |

**Results:** **ρ_C = 0.853** (factor 1.17, 90% 1.05–1.46), **ρ_D = 0.651** (factor 1.54, 90%
1.26–2.20). Implied true totals ≈ **23.4 cases** and ≈ **3.1 deaths**; implied true CFR
**13.1%**, against the reported 10.0% and WHO's own including-probable **14.3%** — a tight
consistency check. ✔ With only 2 reported deaths the death estimand is coarse and must be read as
a rate, not a count.

`reporting_rate = 1.0` is **not** reported for Uganda despite excellent surveillance metrics,
because the porous informal border, the malaria-misdiagnosis channel (now shown to have operated in
DRC as well), the weakness of syndromic screening and the unresolved probable case all leave real
residual undercount. The 90% upper bound on ρ_C is 0.950, not 1.0.

---

## 6. Why cases and deaths differ, and why the two countries differ

- **Within DRC**, deaths (factor **1.60**) are better ascertained than cases (factor **2.27**)
  because a death is a discrete, visible event attached to an operating alert/SDB/post-mortem-swab
  pipeline (65% swab coverage of Ituri death alerts pooled over 1–7 Aug, 81% cumulative SDB
  completion, all 33 North Kivu bodies swabbed, near-complete capture inside the treatment
  network), whereas a surviving mild or moderate case leaves no trace when 60–70% of cases arise
  outside monitored contacts, the contact lists themselves enumerate only ~10 exposures per patient
  against >40 in Uganda, primary care is avoided, responders are on strike over a halved risk
  premium, and one of five provinces filed no alert data on the day before the anchor. That
  asymmetry is exactly why the delay-adjusted CFR (0.499) sits at the top of the 25–51% benchmark
  while the best-ascertained subgroup in the outbreak (health workers) runs at 30–38%.
- **Within Uganda the ordering reverses**: cases (factor **1.17**) are better ascertained than
  deaths (factor **1.54**). This is not a broken death-surveillance system — it is small-number
  arithmetic on a documented classification gap. WHO's own count carries one probable death that
  the confirmed series excludes, and one event is **1/3 of a 3-death total but only 1/21 of a
  21-case total**. The undetected-importation channel, by contrast, loads almost entirely onto
  cases, because those importations skew towards recovery and any death among them faced a ~50%
  chance of being caught by nationwide non-trauma-death swabbing.
- **Between countries**, DRC's gap comes from loss of surveillance control in an insecure,
  displacement-affected epicentre that is still adding health zones; Uganda's much smaller *case*
  gap comes only from undetected *importations* across a porous border, since everything that
  entered Ugandan surveillance was tracked to completion at >40 contacts per patient. The near-
  equality of the two death factors (1.60 vs 1.54) is a coincidence of very different mechanisms.
- **[CHANGE vs 8-04] Net movement: a near-standstill for DRC, and that is the finding.**
  DRC cases 2.30 → **2.27**, DRC deaths 1.61 → **1.60**, Uganda cases 1.18 → **1.17**, Uganda
  deaths 1.57 → **1.54**. The DRC standstill is not inertia — it is two opposing sets of movements
  that nearly cancel:
  * *Improving:* post-mortem swab coverage of Ituri death alerts 53% → **65%**; the cumulative
    internal-consistency route for `ρ_out` 0.55 → **0.59**; contact follow-up 79.2% → **83.4%**
    (Ituri 88.8%); cases outside monitored contacts >80% → **60–70%**; `CFR_adj` 0.505 → **0.499**;
    one province silent on the anchor date rather than two.
  * *Worsening or newly recognised:* the outside-network death share `f` 0.65 → **0.67** with the
    share explicitly "not improving"; **contact-list quality** newly quantified at ~10 exposures
    per patient against >40 in Uganda ("contact lists do not mean anything"); the **February 2026
    start date** and the ~3 months of pre-declaration transmission misattributed to malaria and
    typhoid; burial-pillar reporting completeness down to **10 of 29 health zones (34%)**; the
    testing net having **stopped widening**; expansion to **53 health zones** including two
    newly-affected ones on the worst-ascertained axis; the incident death-to-case ratio up from
    0.50 to **0.56**.
  * Two methodological corrections also pulled in opposite directions: **cumulative weighting** of
    `ρ_out` (which held it to 0.59 rather than 0.65, downward) and the **split-normal prior fix**
    (which stopped the tighter tails being over-widened, upward).

## 7. Sensitivity (from `2026-08-11_underreporting-full_selfcheck.py`)

One-at-a-time swings on the deterministic median arithmetic:

| Scenario | ρ_C | factor_C | ρ_D | factor_D |
|---|---|---|---|---|
| **BASE** | 0.446 | **2.24** | 0.636 | **1.57** |
| `c_true` 0.28 (benchmark floor) | 0.328 | 3.05 | 0.636 | 1.57 |
| `c_true` 0.50 (benchmark ceiling) | 0.586 | 1.71 | 0.636 | 1.57 |
| `CFR_adj` 0.481 (3-day delay) | 0.462 | 2.16 | 0.636 | 1.57 |
| `CFR_adj` 0.560 (10-day delay) | 0.397 | 2.52 | 0.636 | 1.57 |
| `f` 0.58 (outside-network share, low) | 0.466 | 2.14 | 0.665 | 1.50 |
| `f` 0.75 (outside-network share, high) | 0.427 | 2.34 | 0.609 | 1.64 |
| `ρ_out` 0.44 (swab floor) | 0.383 | 2.61 | 0.546 | 1.83 |
| `ρ_out` 0.76 (all alerts swabbed) | 0.517 | 1.93 | 0.737 | 1.36 |
| No pre-declaration block (`pre` = 1) | 0.459 | 2.18 | 0.659 | 1.52 |
| WHO multiplier dropped entirely | 0.487 | 2.06 | 0.636 | 1.57 |

(The base row is the median-arithmetic value; the CSV carries the MC posterior medians, 2.27 and
1.60, which differ slightly because the median of a product is not the product of medians.)

## 8. Main uncertainties

1. **`c_true` for BDBV in 2026 DRC** remains the single biggest lever on ρ_C: moving it from 0.38
   to 0.28 or 0.50 moves the case factor from 2.24 to **3.05** or **1.71**. The 25–51% benchmark is
   a CFR *among ascertained cases* in earlier, better-ascertained outbreaks, so using it as the
   true CFR biases ρ_C upward; this outbreak's far worse care access biases the true CFR upward,
   which cuts the other way. The health-worker anchor (resolved-case 37.7%) partly resolves this,
   but health workers also get the earliest and best care, so it is a **lower bound** on the
   population true CFR.
2. **Report-to-death delay.** The DRC series is dated by confirmation, not onset. WHO's in-repo
   median onset-to-death of 8 days now anchors the choice, but no *confirmation*-to-death
   distribution exists in the repo and the gamma shape is assumed; the 3–10 d span moves CFR_adj
   across 0.481–0.560 and is propagated.
3. **The WHO 2–4× multiplier is 17–20 days stale** (22–25 Jul) and was **not refreshed** in this
   run's web pass. Dropping it entirely would raise ρ_C to ~0.487 (factor **2.06**); keeping it at
   full weight is the conservative choice and is what the CSV reflects.
4. **`ρ_out` for DRC deaths** is still the weakest-evidenced input and the dominant lever on ρ_D
   (0.44 → 0.76 moves the death factor 1.83 → 1.36). The swab/death-alert ratios have *all-cause*
   death alerts in the denominator, so they bound rather than measure the quantity, and the burial
   pillar reported from only **10 of 29 health zones (34%)** on 7 Aug. As a scale check, the Ituri
   alert net logged 3,583 death alerts since 20 May against roughly 14,000 expected all-cause
   deaths in a province of ~7 million over that period, so the net covers ~1/4 of deaths overall —
   Ebola-suspect deaths are strongly prioritised within it, but escape without any alert is clearly
   possible and is genuinely unobserved.
5. **The February 2026 start date is qualitative.** WHO gives no revised pre-declaration count, no
   exact February date and no estimate of how many infections went unrecorded. My few-per-cent
   sizing rests on phylodynamic back-extrapolation from in-repo tMRCA and doubling-time estimates,
   bounded above by a single unpublished retrospective line list (>500 suspected events) and below
   by a preprint that puts 68.7–89.3% posterior on the early mortality not being one continuous
   ancestral chain. If a substantial ancestral pre-declaration epidemic is later confirmed, both
   DRC rates fall further.
6. **The two contact-tracing denominators remain unreconciled** (<9% of expected vs 78–83% of
   listed), and Kaseya's own verdict is that the listed-contact measure "does not mean anything".
   That stream is therefore used directionally only, and the ~10-vs->40 contacts-per-patient ratio
   is a *quality* indicator that has not been converted into a multiplier.
7. **Provincial composition is shifting to the worse-ascertained provinces.** North Kivu (CFR
   67.0%, positivity 13%, alert flow largest in the country), Tshopo (71.4%, no laboratory result
   on three of the last six days) and Haut-Uélé (58.2%, 1 of 13 planned labs, 50.1% contact
   follow-up, 4 of 14 radios) are the growth fronts, and two new health zones were added on the
   Nia-Nia axis on 5 Aug.
8. **The counter-signal in the last week.** The incident death-to-case ratio rose from 0.50 to
   0.56, which is what a *deteriorating* case ascertainment would look like. It is held in the
   lower tail rather than the median because the anchor step spans 4 days and cannot be attributed
   by day.
9. **Uganda rests on one probable event.** `p_prob` alone moves ρ_D from ~0.85 (p_prob = 0.30) to
   ~0.59 (p_prob = 0.96). No statistic computed from 20 cases and 2 deaths can discipline this; the
   estimate is surveillance-process evidence plus that one documented classification gap. The
   **Uganda end-of-outbreak declaration date is also contested** (16 June vs 16 July countdown
   start), so it cannot be ruled out that the declaration preceded a full 42-day window.
10. **Permanent undercount vs backfill.** The 22 Jul harmonisation shows ~20% of the eventual count
    can be pending at any instant. Anchoring 17 days after it — on a row verified to be a clean
    accumulation of three days of published confirmations — minimises but does not eliminate the
    pending share, so a modest late-reporting component remains folded into the lower tail of
    `reporting_rate` rather than stripped out.

## 9. Self-check performed

Executed programmatically over the written CSV by
`reasoning/2026-08-11_underreporting-full_selfcheck.py` — **all PASS**:

- Header exactly `forecast_date,anchor_date,country,metric,quantity,median,lo50,hi50,lo90,hi90`;
  no `horizon` / `days_from_anchor` column. **Pass**
- 12 rows total, **6 per country**; `metric` ∈ {cases, deaths}; `quantity` ∈ {reporting_rate,
  underreporting_rate, underreporting_factor}; `forecast_date` = 2026-08-11 on all rows. **Pass**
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
- Anchors trace to the in-repo files: DRC 2026-08-08 = 4,209/1,916 is the latest reliable row of
  `data/processed/DRC_numerical_data_daily.csv`; Uganda 2026-07-28 = 20/2 in
  `data/processed/uganda/numerical_data_uganda_numerical_values.csv`. **Pass**
- Prior calibration: all nine bounded priors reproduce their elicited median and **both** 90%
  bounds under the split-normal (max deviation < 0.002). **Pass**
- Every outbreak figure traces to a file under `data/`; every method or benchmark brought from the
  web carries its citation in §3 (Nishiura 2009 / Epiverse-TRACE `cfr`; Gignoux *EID* 2015;
  Rothstein *EID* 2021; Boatemaa *BMC Infect Dis* 2026 + CDC *MMWR* 2026 for the 25–51% BDBV CFR
  benchmark). **Pass**
