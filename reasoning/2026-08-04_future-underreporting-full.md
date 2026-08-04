# Reporting-delay / backfill nowcast — most recent reporting week
## 2026 Bundibugyo virus disease outbreak, DR Congo (+ cross-border Uganda)

- **forecast_date:** 2026-08-04
- **current_week_ending:** 2026-08-02 (ISO week 31; Mon 2026-07-27 – Sun 2026-08-02)
- **anchor_date:** DRC **2026-08-02**; Uganda **2026-07-28** (per-country, see §2)
- **Countries:** DRC (active), Uganda (conditional — outbreak **declared over 2026-07-28**, see §2)
- **Output CSV:** `/home/user/Ebola-Forecast-Claude-all-data-Full/forecasts/future_underreporting/2026-08-04_full.csv`
- **Model script:** `/home/user/Ebola-Forecast-Claude-all-data-Full/reasoning/2026-08-04_future-underreporting-full_model.py`
  (numpy/scipy Monte-Carlo, seed 20260804, N = 400,000 parameter draws)
- **Check / arithmetic script:** `/home/user/Ebola-Forecast-Claude-all-data-Full/reasoning/2026-08-04_future-underreporting-full_check.py`

**What this is.** For the cohort of *true* cases (resp. deaths) whose **occurrence**
(symptom onset; for deaths, date of death) falls in the week ending 2026-08-02, this
estimates (a) the fraction **not** in that week's report, (b) the **incremental**
fraction that arrives as **late reports** in each of the four following weeks, and
(c) the **cumulative** fraction still unreported at the end of each of those weeks.
All quantities are fractions of the week's TRUE occurrences, in [0,1].

**What this is not.** It is not a four-week forecast of counts, and it is not the
permanent undercount. Recoverable backfill and permanent undercount are separated
explicitly: the `still_unreported_fraction` at **+4** is the residual expected to
remain missing after backfill has run its course — the *bridge* to the separately
estimated permanent under-ascertainment (§7), not a restatement of it.

---

## 1. Sources

### 1.1 In-repo numerical time series (primary; all outbreak figures trace here)

| File | Content used | As-of |
|---|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | INSP national daily cumulative confirmed cases / confirmed deaths / recovered / suspected cases / suspects in isolation / suspects under investigation, 2026-05-14 → **2026-08-02** (73 data rows) | 2026-08-02 |
| `data/processed/DRC_numerical_data_daily_metadata.json` | Provenance: INRB-UMIE/BDBV2026-Data GitHub mirror of INSP SitReps. Latest = **SitRep N° 080, 2026-08-02** (`https://insp.cd/sitrep-n080-mve-b_02-08-2026/`, PDF `https://insp.cd/wp-content/uploads/2026/08/SitRep_MVE_RDC_N_080_02-08-2026.pdf`), values 3,802 cases / 1,707 deaths / 727 recovered / 275 suspected / 707 in isolation / 14,466 under investigation. GitHub CSV mirror lags one day (latest 2026-08-01, 3,748 / 1,657); the 2026-08-02 row is an INSP-PDF fallback. Gap-fallback records for SitRep N° 71 (07-24), N° 68 (07-21), N° 61 (07-14), N° 59 (07-12). **No SitRep rows for 2026-07-28 or 2026-07-29** (see §3.2). | 2026-08-02 |
| `data/processed/uganda/numerical_data_uganda_cases.csv` | Uganda daily new/cumulative confirmed cases, 2026-05-15 → **2026-07-28** (66 rows); **0 new confirmed cases every day from 2026-06-22 to 2026-07-28**; cumulative 20 | 2026-07-28 |
| `data/processed/uganda/numerical_data_uganda_numerical_values.csv` + `..._metadata.json` | Uganda dashboard snapshot: 20 cumulative confirmed, 2 deaths, 18 recoveries, **0 contacts under follow-up**, 831 contacts listed / 821 completed 21-day follow-up, 2,482 persons tested, 604 alerts / 594 verified, 15 imported / 5 local. Metadata `dashboard_as_of_date: 2026-07-28`, `dashboard_updated_relative: "Updated 7 days ago"` — i.e. the dashboard content itself is frozen | 2026-07-28 |
| `data/processed/outdated_INSP_reports.csv` | Log of superseded INSP SitRep PDFs (direct evidence that published reports are revised and replaced) | 2026-08-04 |
| `forecasts/underreporting/2026-08-04_full.csv` | **Imported** permanent-undercount estimate used for `alpha` (§4) — the **same-day** estimate, whose anchors match this run's exactly: DRC cases reporting_rate **0.434** (90% 0.325–0.569; factor 2.30), DRC deaths **0.621** (0.515–0.723; factor 1.61), Uganda cases **0.845** (0.599–0.938; factor 1.18), Uganda deaths **0.637** (0.434–0.780; factor 1.57) | anchors 2026-08-02 / 2026-07-28 |
| `forecasts/underreporting/2026-07-28_full.csv` | Previous week's permanent-undercount estimate, used only for the week-over-week comparison in §5 (DRC cases 0.382, DRC deaths 0.594, Uganda cases 0.775, Uganda deaths 0.886) | anchors 2026-07-25 / 2026-07-21 |

### 1.2 In-repo qualitative summaries (reporting-dynamics signal)

- `data/context-summaries/context_summary.json` — 23 entries with
  `category: surveillance_data_quality`, report dates to **2026-08-03**. Entries used:
  data-provisionality/harmonisation (n = 80 reports), contact tracing (n = 98),
  laboratory backlog and turnaround (n = 99), alert investigation in Ituri (n = 88),
  points-of-entry alert handling (n = 63), post-mortem ascertainment (n = 28),
  North Kivu reporting gaps (n = 20), Haut-Uele (n = 25 + 1 new), Tshopo (n = 12),
  case documentation / DHIS2 extract completeness (n = 58), apparent interruption
  of transmission (n = 54). Also `community_behavior` (post-mortem swabbing,
  community-death share), `security_access` (burial-team attacks),
  `health_system` (responder strikes, triage), `funding_resources`.
- `data/spread-summaries/spread_summary.json` — 64 location records to 2026-08-03.
  DRC `active` (last confirmed 2026-08-02, 51 of 140 health zones, five provinces);
  **Uganda `ended`** (last confirmed 2026-06-21; MoH declared the outbreak over
  **2026-07-28**); France `silent` (single imported case 2026-06-24, discharged
  2026-07-04); Germany (single US humanitarian-worker medevac to Frankfurt,
  WHO data as of 2026-07-12).
- `data/npi-summaries/npi_summary.json` — laboratory decentralisation chronology
  (**19 diagnostic laboratories and testing units operational as of 2026-07-29**,
  up from 16 on 19 July, 14 on 12 July, 12 earlier, 1 at outbreak start; North Kivu
  backlog "fully cleared with all pending samples processed"); daily sample /
  positivity / alert-management series for week 31; points-of-entry activation;
  Uganda's four laboratories with <24 h turnaround.
- `data/pharma-summaries/pharma_summary.json` — response/treatment chronology
  (no independent delay signal used).
- `data/web_research/other_findings_summary.json` — the **WHO-vs-government
  cumulative discrepancy** used for the 28–29 July reconciliation in §3.2
  ([Al Jazeera 2026-07-30](https://www.aljazeera.com/news/2026/7/30/congos-ebola-death-toll-passes-1500-as-it-struggles-to-halt-spread),
  [Al Jazeera 2026-07-31](https://www.aljazeera.com/news/2026/7/31/dr-congo-ebola-epidemic-becomes-worlds-second-largest-outbreak),
  [AFP via Medical Xpress 2026-08-02](https://medicalxpress.com/news/2026-08-outbreak-dr-congo.html));
  the reported-vs-true-burden gap (WHO 2–4×,
  [STAT/AP 2026-07-22](https://www.statnews.com/2026/07/22/congo-ebola-outbreak-1000-deaths/);
  DG's "more than double",
  [Al Jazeera 2026-07-25](https://www.aljazeera.com/news/2026/7/25/ebola-deaths-in-drc-surge-past-1300-as-virus-spreading-like-a-wildfire));
  the contact-tracing denominator discrepancy (Africa CDC via
  [Xinhua 2026-07-22](https://english.news.cn/africa/20260722/1e1c7cc985844e3a90afd90dca1eaa7a/c.html):
  ~97,000 contacts should have been traced, ~10,000 identified, 8,500 followed);
  the discrepancy over the basis of Uganda's end-of-outbreak declaration
  ([Al Jazeera 2026-07-28](https://www.aljazeera.com/news/2026/7/28/uganda-declares-end-to-ebola-outbreak),
  [Xinhua 2026-07-28](https://english.news.cn/20260728/b8f2e1310c254e6fa74e6072b4294de6/c.html)).
- `data/web_research/effectiveness_summary.json` — testing turnaround (waits of
  **more than four days** for some results, patients leaving facilities before
  diagnosis, STAT/AP 2026-07-22); the DRC Ministry of Communication's own X post
  of 2026-07-30 giving the **situation as at 28 July 2026** (3,442 confirmed cases,
  1,521 deaths, 78.3% contact follow-up); the responder-pay episode
  ([Actualite.cd 2026-07-29](https://actualite.cd/), Journal de Kinshasa and
  [Radio Okapi 2026-08-03](https://www.radiookapi.net/2026/08/03/actualite/sante/ituri-des-agents-de-la-riposte-ebola-manifestent-mongbwa)).
- `data/web_research/flexible_summary.json` — WHO Disease Outbreak News **DON614
  (2026-08-01)**: next IHR Emergency Committee 18 August 2026; **WHO monitoring
  continues for 42 days from Uganda's 2026-07-28 end-of-outbreak declaration**
  (`https://www.who.int/emergencies/disease-outbreak-news/item/2026-DON614`).
  Also the epiforecasts `BVDOutbreakSize` live Bayesian outbreak-size nowcast
  (`https://github.com/epiforecasts/BVDOutbreakSize`) — noted as an external
  method comparator only; **no figure in this note is taken from it**.
- `data/raw/bdbv2026_mobility_data/README_bdbv2026_mobility_data.md` and
  `manifest.json` (`checked_at: 2026-07-27T00:18:32Z`, 68 files) — reviewed for
  truncation signal: **no mobility series reaches the current week** (OSRM static,
  period 2026-03; cross-border PoE static, source report 2026-05-18; IOM DTM
  weekly ends 2025-12-22; Flowminder relocations end 2026-04; short-trip cohorts
  end 2026-06-08). Used only qualitatively: `cross_border__poe_passengers__static.csv`
  gives mean daily passengers of 1,308 at Kamango/Busunga, 1,047 at
  Mutwanga/Mpondwe, 593 at Mahagi/Goli, 566 at Aru/Vurra, 448 at
  Ariwara/Odramacaku, 264 at Boga, 131 at Binza — high, sustained cross-border
  volume that supports a longer delay tail in border/insecure zones and keeps the
  Uganda re-introduction estimate non-vacuous during the 42-day watch.

### 1.3 Method and delay-parameter sources from the web (methods only, no current-outbreak figures)

| Source | Used for |
|---|---|
| McGough SF, Johansson MA, Lipsitch M, Menzies NA. **Nowcasting by Bayesian Smoothing (NobBS)**. PLOS Comput Biol 2020;16(4):e1007735. doi:10.1371/journal.pcbi.1007735 — https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1007735 | Model skeleton: reporting triangle `n_{t,d}` (t = occurrence week, d = delay), occurrence intensity × Dirichlet reporting-delay PMF over delays 0…D, "occurred but not yet reported" as the missing cells of a right-truncated triangle; D chosen from domain knowledge; weekly aggregation. Cites the Höhle & an der Heiden two-part nowcasting structure. |
| Charniga K, et al. **Best practices for estimating and reporting epidemiological delay distributions of infectious diseases**. PLOS Comput Biol 2024;20(10):e1012520. doi:10.1371/journal.pcbi.1012520; PMC11516000 — https://pmc.ncbi.nlm.nih.gov/articles/PMC11516000/ | Right-truncation handling: analyse delays as *forward* distributions and adjust for truncation; do not correct for right truncation and dynamical bias simultaneously; treat discretised (daily) reporting as interval-censored. Implemented via the +0.5-day continuity correction and by applying the growth tilt only to the occurrence-day weights. |
| Tariq A, Roosa K, Mizumoto K, Chowell G. **Assessing reporting delays and the effective reproduction number: the 2018–19 Ebola epidemic in DRC, May 2018 – January 2019**. Epidemics 2019 — https://www.sciencedirect.com/science/article/pii/S175543651830166X | EVD-specific delay anchor in a DRC outbreak: mean reporting delay fell from **17.4 weeks (95% CI 13–24.1)** in May 2018 to **3.3 weeks (95% CI 2.7–4.2)** in September 2018 — i.e. delays are long early and shorten as the response matures. Sets the upper end of the plausible routine-delay range. |
| **Analyzing and forecasting the Ebola incidence in North Kivu, DRC, 2018–19 in real time**. Epidemics 2019 — https://www.sciencedirect.com/science/article/pii/S1755436519300234 | The central routine-delay anchor. Weibull, gamma, lognormal and exponential delay distributions were fitted and compared; the **Weibull was selected, mean 11.7 days (95% CI 11.6–11.7), sd 7.0 days (6.9–7.1)** (a companion statement gives mean 11.6 d, 95% CI 11.3–11.9, with sd moving 8.5 → 6.0 d). This is an *onset → report* delay for weekly EVD reporting in a **mature** DRC EVD response. |
| Mizumoto K, Tariq A, Roosa K, Kong J, Yan P, Chowell G. **Spatial variability in the reproduction number of Ebola virus disease, DRC, January–September 2019**. Eurosurveillance 2019;24(42):1900588. doi:10.2807/1560-7917.ES.2019.24.42.1900588 — https://pmc.ncbi.nlm.nih.gov/articles/PMC6807257/ | Same-outbreak delay trajectory: reporting delay declined from **25.7 days (CI 17.4–36.0)** in February 2019 to **11.02 days (CI 10.28–11.8)** by September 2019. Brackets the current outbreak (surging, week 12) between the mature and the active-wave values. |
| Ilunga Kalenga O, et al. **The Ongoing Ebola Epidemic in the DRC, 2018–2019**. NEJM 2019 (NEJMsr1904253) — https://www.nejm.org/doi/full/10.1056/NEJMsr1904253 | The *short* end of the range: **median 6.0 days (IQR 3.0–9.0)** from **alert** of onset of illness to official report as a confirmed EVD case. This excludes the onset → alert interval, which is why it is shorter than the onset → report anchors above; used as the lower bound on the routine channel. |
| ECDC. **Epidemiological update: Ebola virus disease in West Africa, 18 December 2014** — https://www.ecdc.europa.eu/en/news-events/epidemiological-update-outbreak-ebola-virus-disease-west-africa-18-december-2014 | Precedent for the episodic harmonisation-dump channel: "the marked increase in the cumulative total number of cases in week 43 is due to a more comprehensive assessment of patient databases leading to 3 792 additional reported cases"; "In week 45/2014, the WHO carried-out a retrospective correction … reporting 299 fewer cases". Establishes that EVD database consolidation adds cases that occurred *throughout* the preceding period (a multi-week delay tail) and that corrections can be negative. |
| Atkins KE, et al. **Under-reporting and case fatality estimates for emerging epidemics**. BMJ 2015; PMC4707560 — https://pmc.ncbi.nlm.nih.gov/articles/PMC4707560/ | Evidence that EVD case and death reporting completeness differ, and differ in *direction* by setting (Sierra Leone cases 72–95% more likely reported than deaths; Liberia deaths 55–64% more likely reported than cases). Justifies separate PMFs for cases and deaths rather than reusing one. |
| **Evaluation of Early Warning, Alert and Response System for EVD, DRC, 2018–2020**. Emerg Infect Dis; PMC8632192 — https://www.ncbi.nlm.nih.gov/pmc/articles/PMC8632192/ | Alert-system context: ~92% of alerts fail the suspected-case definition partly because of "a time lag of days between symptom onset … and the symptoms actually present at investigation"; community-death reports are a distinct alert stream; delays longer in rural zones. Supports the long right tail and the case/death asymmetry. |

No delay distribution or parameter in this note is remembered or invented: each is
either computed from an in-repo file (§3) or taken from a cited source above.

---

## 2. Frame

**Countries with active/ongoing reported transmission: DRC only.**

- **DRC** — `active`. Last confirmed case 2026-08-02; **51 of 140 health zones**
  across five provinces (Ituri, North Kivu, South Kivu, Haut-Uélé, Tshopo);
  Lubero (North Kivu) newly affected on 2 August. Ituri holds ~89% of cumulative
  cases.
- **Uganda** — **`ended`**. The Ministry of Health **declared the outbreak over on
  2026-07-28** (Africa CDC executive situation brief No. 71 for reporting date
  2026-07-27, published 2026-07-28; repeated in briefs No. 74–76 for 30–31 July
  and 1 August, which state that Uganda's figures are "retained only as historical
  cumulative totals"). Last confirmed case 2026-06-21; 20 confirmed cases, 2 deaths,
  18 recoveries, 0 contacts under follow-up. **Uganda therefore no longer has active
  transmission on the definition used here.** It is nevertheless retained in the CSV
  because the task specifies cross-border Uganda and downstream consumers expect
  per-country rows — but its 18 rows are an explicitly **conditional
  re-introduction-detection profile**: *if* a BDBV occurrence had happened in Uganda
  in week 31 under the current post-declaration regime, this is how it would be
  reported. Uganda's week-31 true cohort is expected to be **zero**, so the implied
  late counts are **0** (§5.1). The regime is not vacuous: WHO's DON614 (2026-08-01)
  records that **WHO monitoring continues for 42 days from the 2026-07-28
  declaration** (to ~2026-09-08) to confirm no missed transmission chains, and
  Africa CDC repeats in every brief of 30 July – 1 August that sustained mobility
  through Mahagi, Aru and Ariwara keeps regional preparedness needs high.
- **Excluded:** **France** (single imported laboratory-confirmed case notified
  2026-06-24 in a returning physician, discharged 2026-07-04, no secondary
  transmission; `silent`) and **Germany** (single US humanitarian worker medically
  evacuated to Frankfurt; not in WHO's country summary table). Both are single
  imported/medevac events with no local transmission, and are **noted and excluded**
  as instructed.

**Current week.** ISO week 31 = Mon 2026-07-27 → Sun 2026-08-02;
`current_week_ending = 2026-08-02`. This is the most recent *complete* reporting
week: ISO week 32 began 2026-08-03 and no in-repo data point falls in it (the
latest DRC row is 2026-08-02, the latest report date anywhere in the summaries is
2026-08-03).

**Anchors.** DRC `anchor_date = 2026-08-02` — **INSP SitRep N° 080, the last day of
the week**, so all seven report-days of week 31 are represented (contrast the
2026-07-28 run, whose anchor was day 5 of 7). Uganda `anchor_date = 2026-07-28` —
dashboard as-of date, the date of the MoH end-of-outbreak declaration, and the last
date in the Uganda case series; that is day 1 of week 31. Anchors are per-row in
the CSV.

**Horizons.** `+1 … +4` are weekly steps from `current_week_ending`:
**2026-08-09, 2026-08-16, 2026-08-23, 2026-08-30**. Horizon `0` = as reported
within the current week itself (i.e. up to the anchor).

---

## 3. Evidence and arithmetic

### 3.1 Weekly reported increments (computed from `DRC_numerical_data_daily.csv`)

Cumulative at the last report of each ISO week, differenced
(`..._check.py` reproduces these):

| ISO week | span | last report | new confirmed cases | new confirmed deaths | deaths/cases |
|---|---|---|---|---|---|
| 27 | 06-29 … 07-05 | 07-05 | 350 | 161 | 0.460 |
| 28 | 07-06 … 07-12 | 07-12 | 339 | 198 | 0.584 |
| 29 | 07-13 … 07-19 | 07-19 | 460 | 248 | 0.539 |
| 30 | 07-20 … 07-26 | 07-26 | **839** | **470** | 0.560 |
| **31** | **07-27 … 08-02** | **08-02** | **540** | **270** | **0.500** |

Week 30's 839/470 is now the *complete* week-30 figure (the previous run's anchor
of 07-25 gave 777/438).

### 3.2 Reconstructing the week-31 daily series, and the reconciliation it required

`DRC_numerical_data_daily.csv` has **no rows for 2026-07-28 or 2026-07-29** (those
SitReps were not captured), so the 07-30 row carries a three-day increment of
+245 cases / +100 deaths. Two independent government-sourced figures in
`data/web_research` fill the gap, and reconciling them on matching dates resolves
what `other_findings_summary.json` had flagged as an unexplained WHO-vs-government
discrepancy:

- The **DRC Ministry of Communication and Media's own X post of 2026-07-30**
  (recorded in `effectiveness_summary.json`) gives the situation **as at 28 July
  2026**: 3,442 confirmed cases, 1,521 deaths, 78.3% contact follow-up.
- Al Jazeera (2026-07-30) reported those same 3,442 / 1,521 as being "as of 30
  July"; Al Jazeera (2026-07-31) reported 3,532 / 1,556 citing the DRC ministries.
  AFP/WSWS/NAN (2–3 August) all cite **WHO** for 3,605 / 1,587 as of 30 July,
  which matches **INSP SitRep N° 077** exactly.

**Resolution** (authoritative source wins, then reconcile on matching dates):
INSP/WHO's 3,605 / 1,587 *is* 30 July, so the Al Jazeera figures are the
government's own numbers carried with a two-day publication lag. Taking 3,442 /
1,521 at its government-stated date of 28 July, and 3,532 / 1,556 as 29 July,
reproduces the INSP series without residual:

| date | cum. cases | Δ cases | cum. deaths | Δ deaths | source |
|---|---|---|---|---|---|
| 07-27 (Mon) | 3,360 | +98 | 1,487 | +50 | INSP SitRep N° 074 (in-repo CSV) |
| 07-28 (Tue) | 3,442 | +82 | 1,521 | +34 | DRC MinCom X post, stated as at 28 July |
| 07-29 (Wed) | 3,532 | +90 | 1,556 | +35 | DRC ministries via Al Jazeera, date reconciled |
| 07-30 (Thu) | 3,605 | +73 | 1,587 | +31 | INSP SitRep N° 077 = WHO figure (in-repo CSV) |
| 07-31 (Fri) | 3,674 | +69 | 1,621 | +34 | INSP SitRep N° 078 (in-repo CSV) |
| 08-01 (Sat) | 3,748 | +74 | 1,657 | +36 | INSP SitRep N° 079 (in-repo CSV) |
| 08-02 (Sun) | 3,802 | +54 | 1,707 | +50 | INSP SitRep N° 080 (in-repo CSV) |

The 07-30 Δ of +73 cases matches INSP's stated "73 new confirmed cases in the
previous 24 hours" for SitRep N° 077 **exactly**, which validates the
reconciliation. Daily cases 98, 82, 90, 73, 69, 74, 54 — flat to gently declining,
**with no backlog dump anywhere in week 31**.

### 3.3 The key measurement: WHO's own quantification of batch reporting

This run's central new evidence is a direct, authoritative measurement of the
batch/backfill channel, for the *previous* week:

> **WHO external situation report 11 (data as of 2026-07-26):** of the **839
> additional confirmed cases and 470 additional confirmed deaths** reported since
> the update of 19 July 2026, **272 cases and 174 deaths were identified through
> retrospective data reconciliation (batch reporting)** and "therefore do not
> necessarily represent new infections or deaths that occurred during the reporting
> period"; the shaded area of the most recent epidemiological week of its curve
> again marks the data as incomplete because of reporting delays.
> [`spread_summary.json`, `context_summary.json`, surveillance_data_quality entry 3]

Arithmetic:

- batch share of week-30 case reports = **272/839 = 0.324**
- batch share of week-30 death reports = **174/470 = 0.370**
- de-batched week-30 flow = **567 cases / 296 deaths** (deaths/cases 0.522)

The 296 cross-checks against a second, independent WHO statement in the same
report: "in the seven reporting days from 20 to 26 July 2026, **186 of the 296
confirmed deaths (62.8%) were classified as community deaths** and 110 (37.2%)
occurred in designated treatment or care centres". 470 − 174 = 296 exactly, so
WHO's 174 is unambiguously the retrospective component — and its 62.8/37.2%
community/treatment-centre split is the empirical basis for the two-component
death delay in §4.

**Week 31 is the mirror image.** Explicitly footnoted retrospective additions in
week 31, from `context_summary.json`:

| date | retrospective additions stated by INSP |
|---|---|
| 27 Jul | North Kivu death harmonisation **+11 deaths** |
| 30 Jul | the seven Haut-Uele deaths previously "under harmonisation" **integrated (+7)**; Tshopo's fifth zone (Wanie-Rukula, case confirmed 29 July) **left out** pending harmonisation |
| 2 Aug | North Kivu retrospective reclassifications (Katwa +6 cases/+14 deaths, Butembo −1 case/+2 deaths): cumulative deaths advanced 23 although only 14 confirmed deaths were recorded in 24 h, **nine being earlier deaths attached retrospectively**; Haut-Uele harmonisation raised cumulative deaths **30 → 34 (+4)** |

- identifiable retrospective **deaths** in week 31 ≈ 11 + 7 + 9 + 4 = **31 of 270 = 11.5%**
- identifiable retrospective **cases** in week 31 ≈ Katwa +6, Butembo −1, and on
  2 Aug the announced 58 new confirmations against a cumulative Δ of +54, i.e. a
  **net −4 reclassification**: on the order of **0–1%** of 540.

So the batch share collapsed from 32.4% (cases) / 37.0% (deaths) in week 30 to
~1% / ~12% in week 31. **The week-31 report is a "clean" report of current flow —
which is precisely why the week-31 cohort's harmonisation backlog is still to come.**
The corroborating consistency check: week 31's 270/540 = 0.500 deaths/cases sits
right on the de-batched week-30 ratio of 0.522, not on the dump-inflated 0.560.

### 3.4 Right-truncation of the current week

- **WHO marks the most recent epidemiological week of its curve as incomplete
  because of reporting delays**, in every weekly report through 26 July. INSP
  repeats in **every report published 21 July – 2 August** that "the fluctuations
  of an epidemic curve showing sustained transmission over weeks 26 to 31 must be
  interpreted with caution because of notification delays and the progressive
  consolidation of the data", with **"the most recent week of its symptom-onset
  curve … shaded as potentially incomplete"** (27 July). INSP has carried a
  standing footnote since 25 May that **deaths among confirmed cases are
  underestimated because diagnostic confirmation is late**.
- **Onset-date completeness is directly measured.** For 27 July 2026, INSP's
  published analyses rest on partial DHIS2-tracker extracts: the notification-week
  epidemic curve covers **2,931 of 3,360 confirmed cases (87.2%)**, the
  **symptom-onset curve only 2,567 (76.4%)**, the age-and-sex pyramid 2,837 (84.4%)
  and the **mortality pyramid only 864 of the confirmed deaths (58.1%)**. So even
  among *already reported* cases, roughly a quarter have no onset date and over
  40% of deaths lack a detailed record — the occurrence dimension is systematically
  less complete than the report dimension, and it fills in later.
- **Mechanical truncation is milder than last week.** The anchor is 2026-08-02, the
  last day of the week (SitRep N° 080), so cut₀ = day 6 of 7 rather than day 5 —
  one extra reporting day inside the horizon-0 window.
- **Within-week pending analyses are published.** North Kivu ended the day with
  **26 analyses still under way (30 Jul), 44 (31 Jul), 4 (1 Aug) and 5 (2 Aug)**;
  Haut-Uele received 17 samples on 31 July but analysed only 8, then on 1 August
  received 9 and "analysed 19 **including backlog**"; Tshopo had three Lubunga
  samples awaiting results on 30 July. These are the day-level equivalent of the
  right-truncated triangle cells.

### 3.5 Delay-shape evidence (fast lab catch-up vs long drag)

*Faster — and materially faster than in the 2026-07-28 run:*

- **19 diagnostic laboratories and testing units operational as of 2026-07-29**
  across Ituri, South Kivu, Tshopo, Haut-Uele and North Kivu plus INRB Kinshasa
  and INRB-Goma, up from 16 (19 July), 14 (12 July) and 1 at outbreak start; WHO
  states decentralisation is expanding **"in order to reduce turnaround times"**,
  with the **North Kivu backlog fully cleared and all pending samples processed**.
- **Alert investigation carry-over collapsed inside week 31**: alerts carried over
  from the previous day fell **238 (31 Jul) → 80 (1 Aug) → 15 (2 Aug)**, and the
  national 24-hour investigation rate ran 84.1% (30 Jul), 78.7% (31 Jul),
  **87.2% (1 Aug), 92.0% (2 Aug)** — against 82.0% → 77.8% through week 30. North
  Kivu investigated **728 of 731 alerts (99.6%)** on 2 August after more than
  doubling its alert flow in a day.
- **Ituri apparent test positivity halved** from the outbreak peak of **51.3% on
  25 July (115/224)** to **25.7% (30 Jul), 27.1% (31 Jul), 23.1% (1 Aug), 25.2%
  (2 Aug)** on *higher* sample volumes (241, 238, 290, 210 vs 186–224 in week 30):
  testing is catching up with transmission rather than falling further behind.
- **South Kivu reports 94% of samples analysed within a day of collection**
  (2 August) — a rare explicit turnaround measurement.

*Slower / long tail:*

- WHO still lists **"delayed result reporting, weak data integration and
  information-management systems, limited logistics capacity"** among persistent
  laboratory constraints (26 July).
- STAT/AP (22 July): waits of **more than four days** for some test results;
  patients leaving facilities before being diagnosed.
- **Only 181 of Ituri's 1,170 health facilities (15%) have a functional triage
  unit** (30 Jul – 2 Aug), and installation of proximity laboratories at Rwampara,
  Fataki, Bambu-mine, Boga and Mambasa remains a ranked challenge whose stated
  impact is **"long confirmation delays and undetected transmission"**.
- **The extension provinces got worse, not better.** Haut-Uele has **1 of 13
  planned laboratories** operational (Isiro), presented **no alert-management slide
  at all on 1 and 2 August** (so the national alert total covers only four, then
  three, provinces), and held contact follow-up at an identical 66.7% (375/562) for
  three consecutive days. Tshopo **transmitted no deck at all for 2 August**,
  investigated 33.8% (30 Jul) and 25.0% (1 Aug, on data stopped at 30 July) of its
  alerts, kept reporting non-conforming specimens and samples arriving without
  investigation forms, and had only 4 of 19 points of control activated.
- North Kivu's alert reporting covers **only 25 of its 34 health zones (73.5%)**
  (2 Aug); its bed capacity has been unreported for seven cycles.
- Contact follow-up **75.3% (30 Jul) → 78.0% → 80.1% → 79.2% (2 Aug)** against a
  95% target, with three Ituri health zones (Kambala, Logo, Damas) having **no
  contact listed at all despite carrying cumulative cases**, and three zones
  concentrating 76.5% of the 2,062 contacts not seen. **>80% of new cases arise
  outside known contact lists**, so detection is care-seeking-driven.
- **Insecurity and industrial action.** INSP's **first-ranked** challenge through
  2 August is "reluctance towards post-mortem sampling, community resistance and
  insecurity targeting the burial teams (attack at the Muchanga bridge, paralysis
  of activities at Nyankunde)", with the stated impact **"delayed confirmation,
  under-estimation of cases and disruption of key activities"**. Its
  **second-ranked** challenge is "non-payment of providers (strike in the Bunia and
  Rwampara health zones)", with the stated impact of **interrupting response
  activities including safe and dignified burials** — still listed as unresolved on
  2 August, and escalating: on **3 August** police dispersed responders blocking
  Mongbwalu general referral hospital over three months of unpaid salaries, with the
  daily risk premium reported halved from US$25 to US$12 at Elikya, Rwampara and
  Lita. This is a live downside risk to the **+1** horizon specifically.

*Deaths specifically (structurally different, and now measured):*

- **The death stream is genuinely bimodal, and both modes are quantified.** North
  Kivu, 2 August: of 14 confirmed deaths recorded in 24 hours, **5 were in the
  treatment and transit centres** (deaths of already-confirmed patients — reported
  within a day) and **9 were among newly confirmed cases** (which inherit the whole
  case-confirmation delay). Nationally the treatment-centre share of confirmed
  deaths ran 13/24 (30 Jul), 14/34 (31 Jul), 16/36 (1 Aug) against WHO's 37.2% for
  week 30 — but a large part of those treatment-centre deaths still needed
  post-mortem swabbing (**26 of Ituri's 60 post-mortem swabs on 2 August were in
  treatment centres**), so the genuinely fast channel is smaller than the raw
  treatment-centre share.
- **Post-mortem swab coverage of death alerts is now published**: Ituri performed
  **34 post-mortem swabs against 71 death alerts (47.9%) on 1 August** and **60
  against 99 (60.6%) on 2 August**; North Kivu swabbed **all 33 (1 Aug) and all 42
  (2 Aug)** bodies notified. **Nine burial refusals persisted in Ituri on 2 August**
  (Nia-Nia 5, Mandima 2, Bunia 1, Nyankunde 1).
- **The community-death share of validated suspected cases hit a record**: 123 of
  the 275 suspected cases validated on **2 August (44.7%)** were community deaths,
  against ~31–34% through late July — i.e. an increasing share of the death stream
  is ascertained only post-mortem, which lengthens death backfill.
- Historical analogue in-repo: at Mongbwalu, a retrospective record review surfaced
  **45 previously unnotified community deaths** alongside 57 hospital deaths.
- The 22 July dump was proportionally larger for deaths (WHO 0.370) than for cases
  (0.324), and week 31's own identifiable retrospective additions were 11.5% for
  deaths against ~1% for cases — the death channel drips continuously, the case
  channel fires episodically.

*Confounder — testing scale-up and the apparent flattening.* Week 31's 540 cases
are **below** week 30's 839 but **above** the de-batched week-30 flow of 567 only
if one credits ~0% batch content in week 31; taken at face value the de-batched
series runs 460 (wk29) → 567 (wk30) → ~535 (wk31), i.e. growth ×1.23 then ×0.94.
A scale-up simultaneously **accelerates** catch-up for the current cohort and
**surfaces older backlog**, so part of week 30's level was ascertainment and part
of week 31's apparent flattening is the absence of a dump rather than a fall in
transmission. INSP itself reads the curve as showing **"sustained transmission over
weeks 26 to 31"**. This is why the harmonisation channel is modelled separately
rather than folded into the routine delay, and why the growth prior is wide and
centred low (§4).

### 3.6 Uganda

- 0 new confirmed cases every day 2026-06-22 → 2026-07-28; 20 cumulative confirmed,
  2 deaths, 18 recoveries, **0 contacts under follow-up**, all 831 contacts having
  completed 21 days by 13 July; 2,482 persons tested.
- **Outbreak declared over 2026-07-28** by the Ministry of Health; WHO monitoring
  continues 42 days (DON614, 1 August). Any later confirmed case is a
  **re-introduction**, not continuation.
- Four operational laboratories including mobile laboratories at **Bwera and Arua**
  with a stated **turnaround of under 24 hours**, backed by CPHL Wandegeya and UVRI
  Entebbe and a national integrated sample-transport network.
- Detection-lag evidence from Uganda's own last case: the DRC–Uganda truck driver
  had onset **15 June**, entered Uganda **19 June**, was isolated **20 June** and
  confirmed **21 June** — a **6-day onset → confirmation** interval. The second
  Ugandan case was treated for suspected malaria before deteriorating.
- Classification/consolidation divergences remain: WHO carries **21 cases (20
  confirmed + 1 probable) and 3 deaths** against the national dashboard's 20 and 2;
  the affected-health-worker count was revised 5 → 4; the date of last case was
  reported as 5 June and later corrected to 21 June; the 42-day countdown start
  date is reported inconsistently (16 June per Al Jazeera vs 16 July per Xinhua and
  Matooke Republic) — a small but non-zero consolidation channel.
- With **zero contacts under follow-up**, a new Ugandan occurrence would be found by
  **passive care-seeking or point-of-entry alerting**, which lengthens the front end
  of the delay even though the laboratory back end is fast.

---

## 4. Model and delay PMF

Implemented in `reasoning/2026-08-04_future-underreporting-full_model.py`. Structure
follows the standard nowcasting decomposition (occurrence intensity × reporting-delay
PMF; NobBS / Höhle & an der Heiden), applied **analytically to a single occurrence
week** rather than fitted to a reporting triangle — the in-repo DRC data are national
**cumulative daily totals with no line list**, so no reporting triangle is observable
and the delay PMF must be specified from the evidence in §3 and the cited literature
rather than learned. Parameter uncertainty is propagated by Monte Carlo
(400,000 draws, seed 20260804).

For horizon k with cut-off `cut_k` days after Monday 2026-07-27
(`cut_0` = anchor day index; `cut_k = 6 + 7k` for k = 1…4):

```
p_k = alpha * [ (1 - q) * E_u[ F_routine(cut_k - u + 0.5) ] + q * H_k ]
unreported_this_week    = 1 - p_0
late_report_fraction_+k = p_k - p_{k-1}
still_unreported_+k     = 1 - p_k
```

- **`alpha`** — fraction of true occurrences **ever** captured. This is the
  *permanent* ascertainment level and is deliberately **imported from the
  separately-estimated permanent undercount** so that the `+4` residual is a genuine
  bridge rather than a second, independent claim.
  `forecasts/underreporting/2026-08-04_full.csv` — the **same-day** estimate, whose
  anchors (DRC 2026-08-02, Uganda 2026-07-28) **match this run's exactly**, so no
  staleness adjustment is needed — gives DRC cases reporting_rate **0.434**
  (90% 0.325–0.569; factor 2.30), DRC deaths **0.621** (0.515–0.723; factor 1.61),
  Uganda cases **0.845** (0.599–0.938; factor 1.18), Uganda deaths **0.637**
  (0.434–0.780; factor 1.57). Implemented as Beta draws whose **median** and 5%/95%
  points reproduce those quantiles (the Beta mean is solved for numerically, since a
  Beta is skewed and the imported figure is a median), with the concentration divided
  by **1.06** as a small allowance for the fact that the imported figure is a
  *cumulative-outbreak* ascertainment applied here to a single recent week's cohort.
  Drawn medians α = **0.434 / 0.621 / 0.845 / 0.637**. The DRC case value sits inside
  WHO's independently stated **2–4×** true-to-official multiplier (STAT/AP 22 July;
  DG's "more than double", Al Jazeera 25 July), so the external anchor and the
  in-repo estimate agree. DRC deaths are better ascertained than DRC cases
  (community-death alert stream, safe-burial swabbing, reported CFR already
  44.9% = 1,707/3,802), consistent with Atkins et al.'s finding that case and death
  completeness differ — and note that the same-day estimate reverses that ordering
  for **Uganda** (deaths 0.637 below cases 0.845), which is exactly the
  setting-dependent direction Atkins et al. document; it is imported as given.

- **`q`** — share of ever-reported occurrences that arrive **only** via database
  harmonisation / batch reporting. Now calibrated on **two authoritative
  measurements** divided by the accumulation window since the previous national
  consolidation (28 May, 16 June and 22 July harmonisations ⇒ a 4–6 week window;
  INSP also noted on 12 July that Ituri's zone table still reflected "the last
  consolidated distribution of 10 July"):

  | window | cases reported | q(cases) from WHO 272 | q(cases) from INSP 369 | deaths reported | q(deaths) from WHO 174 | q(deaths) from INSP 236 |
  |---|---|---|---|---|---|---|
  | 4 wk (06-23→07-21) | 1,418 | 0.161 | 0.206 | 742 | 0.190 | 0.241 |
  | 5 wk (06-14→07-21) | 1,728 | 0.136 | 0.176 | 841 | 0.171 | 0.219 |
  | 6 wk (06-08→07-21) | 1,938 | 0.123 | 0.160 | 918 | 0.159 | 0.205 |

  → priors **q(cases) = 0.16** (Beta, conc 45 ⇒ 90% ≈ 0.08–0.25) and
  **q(deaths) = 0.20** (Beta, conc 42 ⇒ 90% ≈ 0.11–0.30). Using WHO's numbers as
  well as INSP's is the main improvement over the previous run, which had only the
  dump arithmetic.

- **`F_routine`** — routine occurrence → national-report delay.
  - **DRC cases:** single lognormal, median **9.0 d** (draw-level log-sd 0.20,
    clipped 5–18 d), s ~ U(0.65, 1.05) ⇒ mean ≈ 13 d. This sits between the
    NEJM DRC *alert*→confirmed-report median of 6.0 d (IQR 3–9), which excludes the
    onset→alert interval, and the Chowell-family DRC EVD *onset*→report anchors
    (North Kivu Weibull mean **11.7 d**, sd 7.0 d in a mature response; **25.7 d**
    during an active wave, falling to 11.0 d). It is nudged **down** from the
    active-wave value for 19 labs, the cleared North Kivu backlog, the collapse of
    alert carry-over to 15, and 94% same-day analysis in South Kivu; nudged **up**
    from the mature-response value for >4-day result waits, 15% triage coverage,
    Haut-Uele/Tshopo drag and >80% of cases arising outside contact lists.
    A single wide lognormal is a deliberate mixture approximation (documented in §6).
  - **DRC deaths:** explicit **two-component mixture**, which is the second
    substantive change from the previous run.
    - *Fast* (death of an already-confirmed patient in a treatment/transit centre,
      appearing in the same day's patient-movement table): weight
      `w_fast` ~ Beta(mean **0.33**, conc 22 ⇒ 90% ≈ 0.18–0.50), lognormal median
      **1.8 d** (clipped 0.8–4.5), s ~ U(0.45, 0.80). The weight is set below the
      raw 37–54% treatment-centre share because North Kivu's 2 August breakdown
      shows only 5 of 14 confirmed deaths were treatment-centre deaths of existing
      patients (9 were among newly confirmed cases), and because 26 of Ituri's 60
      post-mortem swabs that day were themselves taken in treatment centres.
    - *Slow* (community death → alert → post-mortem swab → laboratory →
      attribution): lognormal median **10.0 d** (clipped 5–22), s ~ U(0.75, 1.20),
      grounded in 47.9%/60.6% same-period swab coverage of Ituri death alerts, nine
      persisting burial refusals, the record 44.7% community-death share, and
      INSP's first-ranked challenge naming "delayed confirmation" as the impact.
  - **Uganda cases:** lognormal median **6.0 d** (the truck driver's observed
    onset→confirmation interval), wide (clipped 2–16), s ~ U(0.55, 1.00) — <24 h
    laboratory turnaround but purely passive detection.
    **Uganda deaths:** median **7.5 d** (clipped 2.5–20), s ~ U(0.60, 1.05).

- **`H_k`** — cumulative harmonisation delivery, Dirichlet (concentration 14) on
  weekly shares:
  - DRC cases **(0.10, 0.16, 0.24, 0.24, 0.26)** for +1, +2, +3, +4, >+4.
    Rationale: the big Ituri + North Kivu integration **fired on 22 July**, and the
    historical cadence (28 May, 16 June, 22 July) puts the next one around
    **19 August – 2 September**, i.e. inside horizons **+3/+4** (weeks ending 08-23
    and 08-30) — a change from the previous run, where the newly-fired channel made
    the +1…+4 window less likely to contain one. Near-term mini-harmonisations are
    already scheduled and keep +1 non-zero: Tshopo's incident-management meeting of
    1 August set a **3 August deadline** to harmonise its diverging surveillance and
    laboratory data, and **Wanie-Rukula's classification is still pending**
    harmonisation with the provincial health division.
  - DRC deaths **(0.14, 0.18, 0.22, 0.20, 0.26)** — more front-loaded, because
    provincial death reclassification is **continuous and already observable inside
    week 31** (North Kivu +11 on 27 July, Haut-Uele +7 integrated 30 July, North
    Kivu +9 earlier deaths and Haut-Uele +4 on 2 August: ~31 of the week's 270).
  - Uganda **(0.45, 0.30, 0.13, 0.07, 0.05)** — fast, small channel.

- **Occurrence-day weights** ∝ exp(r·u), with r ~ N(**0.013**, 0.018)/day for DRC
  (≈ ×1.10/week, 90% ≈ ×0.88 – ×1.36), lower and wider than the previous run's
  N(0.02, 0.015) because the de-batched weekly flow moved 460 → 567 → ~535; flat for
  Uganda.

- **`cut_0`**: DRC = **6** (anchor 2026-08-02, the last day of week 31).
  Uganda = Uniform{1,…,6}: the in-repo Uganda evidence is frozen at 2026-07-28
  (day 1), but a re-introduction inside the 42-day monitoring window would enter the
  public record within a day or two of confirmation. This ambiguity is why the
  Uganda horizon-0 interval is wide (0.765–0.995).

Because `p_k` is monotone in k within every draw, medians of `still_unreported` are
monotone and the coherence identities hold exactly; median `late_report_+k` is set
to the difference of the `still_unreported` medians, and intervals are the empirical
quantiles of the increments, widened where needed to contain that median. All values
clipped to [0.005, 0.995].

### 4.1 Implied conditional weekly delay PMF (share of **eventually-reported** occurrences)

| country / metric | α (ever reported) | lag 0 | +1 | +2 | +3 | +4 | >+4 |
|---|---|---|---|---|---|---|---|
| DRC cases | 0.434 | 0.122 | 0.357 | 0.208 | 0.123 | 0.082 | 0.108 |
| DRC deaths | 0.621 | 0.254 | 0.305 | 0.146 | 0.101 | 0.073 | 0.121 |
| Uganda cases | 0.845 | 0.067 | 0.636 | 0.175 | 0.064 | 0.028 | 0.030 |
| Uganda deaths | 0.637 | 0.048 | 0.562 | 0.206 | 0.087 | 0.042 | 0.055 |

Read as: of every 100 DRC cases from this cohort that will **ever** be reported,
~12 were in the week-31 SitReps, ~36 arrive in week +1, ~21 in +2, ~12 in +3, ~8 in
+4 and ~11 only later. The **deaths PMF is now much more front-loaded at lag 0**
(~25 per 100 rather than ~9 in the previous run) because of the explicit fast
treatment-centre channel, but it also carries the **longer far tail** (~12 per 100
arriving after +4 against ~11 for cases, and a much flatter +1→+4 profile).
Uganda's is the most front-loaded overall: ~56–64 of every 100 arrive in week +1.

---

## 5. Results (medians, fractions of the week-31 TRUE cohort)

| country | metric | unreported_this_week (90%) | late +1 | +2 | +3 | +4 | Σ late | still unreported +4 (90%) |
|---|---|---|---|---|---|---|---|---|
| DRC | cases | **0.947** (0.905–0.976) | 0.155 | 0.090 | 0.054 | 0.035 | 0.334 | **0.613** (0.492–0.725) |
| DRC | deaths | **0.842** (0.770–0.899) | 0.189 | 0.091 | 0.063 | 0.045 | 0.388 | **0.454** (0.352–0.558) |
| Uganda | cases | **0.943** (0.749–0.995) | 0.537 | 0.148 | 0.054 | 0.024 | 0.763 | **0.180** (0.053–0.408) |
| Uganda | deaths | **0.970** (0.851–0.995) | 0.358 | 0.131 | 0.055 | 0.027 | 0.571 | **0.398** (0.233–0.582) |

Recoverable backfill within four weeks (Σ late): DRC cases **0.334**, DRC deaths
**0.388**, Uganda cases **0.763**, Uganda deaths **0.571**. Half-completion of the
recoverable backfill is reached in week **+1** for every series. DRC deaths carry
the longest absolute tail (0.045 still arriving in +4, against 0.035 for cases), and
DRC cases the largest residual (0.613 still missing at +4 against 0.454 for deaths):
the two headline numbers are close for opposite reasons — in DRC roughly
**two-thirds of the case gap and just over half of the death gap is never recovered**,
whereas for a hypothetical Ugandan case **four-fifths of the gap is recovered within
one to two weeks**.

**Change from the 2026-07-28 run, and why.** Three things moved, in decreasing order
of size.
1. **DRC deaths** fell from 0.947 to **0.842** unreported (Σ late 0.463 → 0.388;
   still_+4 0.484 → 0.454). Almost all of that is a **model correction, not new
   transmission signal**: the previous run used a single lognormal (median 8.5 d) for
   deaths and thereby understated the share of confirmed deaths that are deaths of
   *already-confirmed* patients inside treatment centres, reported within a day.
   North Kivu's 2 August breakdown (5 of 14 deaths in treatment/transit centres,
   9 among newly confirmed cases) and WHO's 37.2% treatment-centre share for week 30
   now let that fast channel be modelled explicitly. The residual at +4 barely moved,
   so the revision shifts mass from "recoverable later" to "already captured", not
   from "missing" to "captured".
2. **DRC cases** barely moved on the headline (0.949 → **0.947**) but the split
   changed (Σ late 0.298 → 0.334; still_+4 0.651 → 0.613): a longer routine delay
   (median 6.5 → 9.0 d, from the Chowell-family onset→report anchors) is offset by
   one extra in-week reporting day (cut₀ 5 → 6), while more harmonisation mass now
   falls inside +2…+4 and the imported permanent ascertainment improved
   (0.382 → 0.434) — so more of the same gap is now judged recoverable.
3. **Uganda deaths** rose from 0.956 to **0.970** unreported with Σ late falling
   0.804 → 0.571 and still_+4 rising 0.169 → 0.398. This is entirely inherited from
   the same-day permanent-undercount import, which revised Uganda's death reporting
   rate down from 0.886 to 0.637; the delay *shape* is unchanged. It is flagged
   rather than smoothed, because `alpha` is an input here, not an estimate.

### 5.1 Implied late counts (illustrative context only — not a count forecast)

Under a steady-state convolution with weekly growth ×1.095 and the PMF of §4.1
(computed in `..._check.py`), the week-31 cohort supplies ~14.6% of the cases and
~29.7% of the deaths reported during week 31. Applying that to the **540 cases and
270 deaths** reported in week 31:

- **DRC cases:** ~**79** of week 31's 540 confirmations belong to the week-31
  occurrence cohort ⇒ implied true week-31 cohort ~**1,485**; a further ~**495**
  week-31 cases should surface as late reports over +1…+4 (~**6.3 late reports per
  on-time one**), with ~**910** still missing at +4.
- **DRC deaths:** ~**80** of week 31's 270 belong to the cohort ⇒ implied true
  cohort ~**510**; a further ~**197** should surface over +1…+4 (~**2.5 late per
  on-time**), with ~**230** still missing at +4.
- Implied **true** week-31 CFR = 510/1,485 = **0.34**, against a reported 270/540 =
  0.50 — exactly the reported ratio divided by α_deaths/α_cases = 0.621/0.434 = 1.43,
  an internal consistency check rather than an independent CFR estimate.
- **Uganda:** the week-31 true cohort is **0** (outbreak declared over 2026-07-28),
  so the implied late count is **0**; the fractions describe what would happen
  conditional on a re-introduction occurring in that week.

These counts inherit the growth and steady-state assumptions and the identification
problem in §6; the **fractions in the CSV, not these counts, are the deliverable**.

---

## 6. Main uncertainties

1. **No reporting triangle.** The in-repo DRC data are national *cumulative daily
   totals* without occurrence dates, so the delay PMF cannot be estimated from a
   reporting triangle and is specified from documented delay anchors plus the
   observable batch arithmetic. This remains the dominant structural uncertainty and
   is why intervals are wide rather than nominal. INSP's own onset-date coverage
   (2,567 of 3,360 cases, 76.4%) and mortality-record coverage (864 of 1,487, 58.1%)
   show that even a line-list extract would be materially incomplete.
2. **The routine-delay median is the largest single lever, and it moved.** Switching
   the anchor from the NEJM *alert*→report median (6.0 d) to the Chowell-family
   *onset*→report distributions (11.0–11.7 d mature, 25.7 d in an active wave) raised
   the DRC case median from 6.5 to 9.0 d. If the true onset→report median is nearer
   6 d, `unreported_this_week` for cases falls by roughly 0.01–0.02 and Σ late rises;
   if it is nearer 12 d, the reverse. The prior spans 5–18 d.
3. **Timing of the next harmonisation.** The channel fired on 22 July; the +3/+4
   placement rests on a 4–6 week cadence observed only three times. If the next
   integration comes earlier (plausible: continuous DHIS2 cleaning, Africa CDC data
   management, the Tshopo 3-August deadline), the +1/+2 late-report shares rise and
   the +4 residual falls; if the responder strikes or insecurity delay it, the
   opposite.
4. **The +1 horizon carries a specific live downside risk.** Responder pay disputes
   escalated on **3 August** (Mongbwalu hospital blockade dispersed with tear gas;
   risk premium reported halved US$25 → US$12), and non-payment is INSP's
   second-ranked challenge with the stated impact of interrupting **safe and
   dignified burials** — the exact activity that produces death confirmations. A
   sustained stoppage in Bunia/Rwampara/Mongbwalu would push the death backfill from
   +1 into +2/+3 and raise the +4 residual.
5. **Testing scale-up cuts both ways.** 19 labs, a cleared North Kivu backlog and
   Ituri positivity halved from 51.3% to ~25% shorten the routine delay *and* surface
   older backlog. The apparent week-31 flattening (540 vs 839) is largely the absence
   of a dump rather than a fall in transmission — INSP still reads the curve as
   "sustained transmission over weeks 26 to 31". Not resolvable from the repo.
6. **Ultimate ascertainment is an imported input, and it dominates the +4 row.**
   `alpha` comes from the same-day `forecasts/underreporting/2026-08-04_full.csv`
   (anchors matching exactly), which rests substantially on WHO's 2–4× statement as
   relayed by two news outlets — a *cumulative* figure applied here to a single
   recent week. Its concentration was widened by 1.06 but its **median was not
   shifted**, because re-estimating the permanent undercount is not this note's job.
   The sensitivity is large and visible: that file's revision of DRC case
   ascertainment from 0.382 to 0.434 alone moved this note's `still_unreported_+4`
   for cases from 0.659 to 0.613, and its revision of Uganda death reporting from
   0.886 to 0.637 moved Uganda's death residual from 0.169 to 0.398, without any
   change to the delay shape. If current-week ascertainment is better than the
   outbreak average (labs 1 → 19; Ituri positivity halved), the +4 residual is
   **overstated** and the recoverable share understated. Only the
   `late_report_fraction` rows and the shape of the delay PMF are this model's own
   contribution.
7. **Deaths are the softer metric, and negative revisions happen.** Death
   attribution needs post-mortem swabbing that reached only 47.9–60.6% of Ituri's
   death alerts in week 31, with nine refusals persisting. On 2 August North Kivu's
   cumulative fell by one case at Butembo while gaining 14 deaths at Katwa, and
   Ituri's frontline-personnel cumulative **fell** 142 → 140 — a regression INSP
   itself says breaches the non-regression rule. The 2014 ECDC/WHO precedent includes
   a **−299-case** week. The model has no negative-increment channel.
8. **The single lognormal for cases is a mixture approximation.** Ituri's own lab
   breakdown shows post-mortem swabs supplying roughly 11–36% of daily positives
   (16/87 on 27 Jul, 7/62 on 30 Jul, 14/39 on 2 Aug) and re-samplings inflating
   published positive counts (11 on 31 Jul, 18 on 1 Aug, 18 on 2 Aug, with INSP's
   own totals failing to tally). A two-component case PMF was not fitted because the
   contact-derived share is not measured weekly; the wide log-sd absorbs it but the
   shape is approximate.
9. **Newly affected provinces are getting worse.** Haut-Uele (1 of 13 labs, no
   alert slide on 1–2 August, follow-up frozen at 66.7% for three days) and Tshopo
   (no deck at all for 2 August, 25–34% alert investigation, 4 of 19 points of
   control) report far worse than Ituri/North Kivu. The national estimate is a
   burden-weighted average dominated by Ituri (~89% of cases); if the epidemic's
   centre of gravity shifts toward the extension provinces, both the delay and the
   residual worsen.
10. **Uganda is conditional, and now post-declaration.** With the outbreak declared
    over on 2026-07-28 and a zero week-31 cohort, the Uganda rows are a
    re-introduction-detection completeness profile, not an estimate about observed
    cases; and the horizon-0 cut-off is ambiguous between the frozen 28 July snapshot
    and a live, heightened-surveillance reporting system (§4). Its `alpha` is also
    imported from a file anchored before the declaration.

---

## 7. Relation to permanent underreporting

`unreported_this_week` = recoverable backfill + permanent miss, both expressed
against the same TRUE cohort. Only the `late_report_fraction` rows are
**recoverable** delay: DRC 0.334 (cases) / 0.388 (deaths), Uganda 0.763 / 0.571.

The `still_unreported_fraction` at **+4** is the residual expected to remain missing
once backfill has run out. It exceeds the separately estimated permanent undercount
by exactly the not-yet-arrived >4-week tail of the delay PMF:

| country / metric | still_unreported at +4 (this file) | permanent undercount `underreporting_rate` (`forecasts/underreporting/2026-08-04_full.csv`) | difference = >4-week tail |
|---|---|---|---|
| DRC cases | 0.613 | 0.566 | 0.047 |
| DRC deaths | 0.454 | 0.379 | 0.075 |
| Uganda cases | 0.180 | 0.155 | 0.025 |
| Uganda deaths | 0.398 | 0.363 | 0.035 |

This is the intended hand-off, not a second independent estimate: the permanent
undercount is an **input** to `alpha` here (§4), so the two are consistent by
construction and the difference is purely the slow tail of harmonisation and
retrospective death attribution that will still be in flight at 2026-08-30. DRC
deaths show the larger gap of the two DRC metrics because retrospective attribution
of community deaths runs longer than laboratory confirmation of living cases.
