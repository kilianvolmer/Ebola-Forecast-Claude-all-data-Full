# Reporting-delay / backfill nowcast — most recent reporting week
## 2026 Bundibugyo virus disease outbreak, DR Congo (+ cross-border Uganda)

- **forecast_date:** 2026-07-28
- **current_week_ending:** 2026-07-26 (ISO week 30; Mon 2026-07-20 – Sun 2026-07-26)
- **anchor_date:** DRC **2026-07-25**; Uganda **2026-07-21** (per-country, see §2)
- **Countries:** DRC, Uganda
- **Output CSV:** `/home/user/Ebola-Forecast-Claude-all-data-Full/forecasts/future_underreporting/2026-07-28_full.csv`
- **Model script:** `/home/user/Ebola-Forecast-Claude-all-data-Full/reasoning/2026-07-28_future-underreporting-full_model.py`
  (numpy/scipy Monte-Carlo, seed 20260728, N = 400,000 parameter draws)

**What this is.** For the cohort of *true* cases (resp. deaths) whose **occurrence**
(symptom onset; for deaths, date of death) falls in week ending 2026-07-26, this estimates
(a) the fraction **not** in that week's report, (b) the **incremental** fraction that arrives
as **late reports** in each of the four following weeks, and (c) the **cumulative** fraction
still unreported at the end of each of those weeks. All quantities are fractions of the
week's TRUE occurrences, in [0,1].

**What this is not.** It is not a four-week forecast of counts, and it is not the permanent
undercount. Recoverable backfill and permanent undercount are separated explicitly: the
`still_unreported_fraction` at **+4** is the residual expected to remain missing after
backfill has run its course — the *bridge* to the separately-estimated permanent
under-ascertainment, not a restatement of it.

---

## 1. Sources

### 1.1 In-repo numerical time series (primary; all outbreak figures trace here)

| File | Content used | As-of |
|---|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | INSP national daily cumulative confirmed cases / confirmed deaths / suspected cases / suspects in isolation / suspects under investigation, 2026-05-14 → 2026-07-25 (68 rows) | 2026-07-25 |
| `data/processed/DRC_numerical_data_daily_metadata.json` | Provenance: INRB-UMIE/BDBV2026-Data GitHub mirror of INSP SitReps; latest = **SitRep N° 72, 2026-07-25** (`https://insp.cd/sitrep-n072-mvb_25-07-2026/`), latest values 3200 cases / 1405 deaths; gap-fallback records for SitRep N° 71 (07-24), N° 68 (07-21), N° 61 (07-14), N° 59 (07-12) | 2026-07-25 |
| `data/processed/uganda/numerical_data_uganda_cases.csv` | Uganda daily new/cumulative confirmed cases, 2026-05-15 → 2026-07-21 (last non-zero increment **2026-06-21**) | 2026-07-21 |
| `data/processed/uganda/numerical_data_uganda_numerical_values.csv` + `..._metadata.json` | Uganda dashboard snapshot: 20 cumulative confirmed, 2 deaths, 18 recoveries, 0 contacts under follow-up, 831 contacts listed, 2,482 persons tested, 604 total alerts / 594 verified. Metadata: `dashboard_as_of_date: 2026-07-21`, `dashboard_updated_relative: "Updated 7 days ago"` | 2026-07-21 |
| `data/processed/outdated_INSP_reports.csv` | Log of superseded INSP SitRep PDFs (evidence that published reports are revised/replaced) | 2026-07-28 |

### 1.2 In-repo qualitative summaries (reporting-dynamics signal)

- `data/context-summaries/context_summary.json` — 22 entries with
  `category: surveillance_data_quality`, latest report dates 2026-07-26. Entries used:
  data-provisionality/harmonisation (n = 73 reports), contact tracing (n = 88),
  laboratory backlog and turnaround (n = 92), alert investigation in Ituri (n = 79),
  post-mortem ascertainment (n = 25), North Kivu reporting gaps (n = 14),
  Haut-Uele (n = 18), Tshopo (n = 6), Uganda (n = 17).
- `data/spread-summaries/spread_summary.json` — country status records:
  DRC `active` (last confirmed 2026-07-25); Uganda `silent` (last confirmed **2026-06-21**,
  42-day countdown started 2026-07-16); France `silent` (single imported case 2026-06-24,
  recovered/discharged 2026-07-04); Germany, single US humanitarian worker medevac to
  Frankfurt (WHO data as of 2026-07-12), not in WHO's country summary table.
- `data/npi-summaries/npi_summary.json` — laboratory decentralisation and testing scale-up
  chronology; safe-and-dignified-burial capacity; Uganda mobile labs (<24 h turnaround).
- `data/pharma-summaries/pharma_summary.json` — response/report chronology (no delay signal used).
- `data/web_research/other_findings_summary.json` — "gap between reported and estimated true
  burden": WHO estimating true scale at **2–4×** official
  ([STAT News/AP, 2026-07-22](https://www.statnews.com/2026/07/22/congo-ebola-outbreak-1000-deaths/));
  WHO DG warning actual cases could be **more than double** government figures
  ([Al Jazeera, 2026-07-25](https://www.aljazeera.com/news/2026/7/25/ebola-deaths-in-drc-surge-past-1300-as-virus-spreading-like-a-wildfire)).
  Also the contact-tracing denominator discrepancy (Africa CDC via
  [Xinhua, 2026-07-22](https://english.news.cn/africa/20260722/1e1c7cc985844e3a90afd90dca1eaa7a/c.html):
  ~97,000 contacts should have been traced, ~10,000 identified, 8,500 followed).
- `data/web_research/effectiveness_summary.json` — "testing turnaround and patient transfer
  delays": waits of **more than four days** for some Ebola test results, patients leaving
  facilities before diagnosis (STAT/AP 2026-07-22); "sample transport and laboratory access":
  UNHAS flying samples, improved detection identifying additional cases
  ([Al Jazeera, 2026-07-27](https://www.aljazeera.com/news/2026/7/27/ebola-infections-in-dr-congo-surge-to-3200-with-1405-deaths)).
- `data/web_research/flexible_summary.json` — WHO AFRO two-month statement
  ([2026-07-17](https://www.afro.who.int/media-centre/statements-commentaries/virus-will-not-wait-neither-can-we-two-months-ebola-emergency)):
  labs increased **1 → 16**, >80% of new cases identified outside known contact lists,
  **~two-thirds of deaths occurring in communities** among people who never reached a health
  facility; WHO EUL of first BDBV molecular test
  ([2026-07-02](https://www.who.int/news/item/02-07-2026-who-adds-first-diagnostic-test-for-ebola-bundibugyo-virus-to-its-emergency-use-listing)):
  testing capacity ~200–400/day at 2 sites → network of 10 labs with >2,000 tests/day;
  INRB phylodynamic doubling time 11.7 d (95% HPD 6.8–17.5)
  ([Virological.org, 2026-07-09](https://virological.org/t/genomic-epidemiology-of-the-ongoing-2026-bundibugyo-virus-disease-outbreak-in-the-democratic-republic-of-the-congo/1045));
  "detection ceiling" preprint (Bouhentala, medRxiv 2026-07-17, `10.64898/2026.07.16.26358218`)
  arguing flat case counts with a rising death-to-case ratio indicate saturated detection.
- `data/raw/bdbv2026_mobility_data/README_bdbv2026_mobility_data.md` and
  `manifest.json` (`checked_at: 2026-07-27`) — mirror of INRB-UMIE mobility folders.
  Reviewed for truncation signal: **none of the mobility series reaches the current week**
  (OSRM static 2026-03; cross-border PoE static, source report 2026-05-18; IOM DTM weekly ends
  2025-12-22; Flowminder relocations end 2026-04; short-trip cohorts end 2026-06-08).
  Used only qualitatively: high cross-border passenger volumes (Kamango/Busunga 1,308/day,
  Mutwanga/Mpondwe 1,047/day, Mahagi/Goli 593/day, Aru/Vurra 566/day) and highly mobile
  artisanal-mining populations support a longer delay tail in border/insecure zones and
  sustain the Uganda re-importation risk that makes the Uganda estimate non-vacuous.

### 1.3 Method and delay-parameter sources from the web (methods only, no current-outbreak figures)

| Source | Used for |
|---|---|
| McGough, Johansson, Lipsitch, Menzies, **NobBS: Nowcasting by Bayesian Smoothing**, PLOS Comput Biol 2020 — https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1007735 | Model skeleton: occurrence-time intensity × Dirichlet-multinomial reporting-delay PMF over delays 0…D; "occurred-but-not-yet-reported" framing; D set from domain knowledge. Also cites Höhle & an der Heiden (2014) two-part nowcasting structure. |
| Charniga et al., **Best practices for estimating and reporting epidemiological delay distributions**, PMC11516000 / arXiv:2405.08841 — https://pmc.ncbi.nlm.nih.gov/articles/PMC11516000/ | Right-truncation handling: analyse delays as *forward* distributions and adjust for truncation; do not adjust for right truncation and dynamical bias simultaneously; treat discretised (daily) reporting as interval-censored. Implemented via the +0.5-day continuity correction and by applying the growth tilt only to the occurrence-day weights. |
| Ilunga Kalenga et al., **The Ongoing Ebola Epidemic in the DRC, 2018–2019**, NEJM (NEJMsr1904253) — https://www.nejm.org/doi/full/10.1056/NEJMsr1904253 | EVD-specific delay anchor: **median 6.0 days (IQR 3.0–9.0)** from alert of onset of illness to official report as a confirmed EVD case, in a DRC outbreak. Sets the routine-channel median and log-sd. |
| ECDC, **Epidemiological update: Ebola virus disease in West Africa, 18 December 2014** — https://www.ecdc.europa.eu/en/news-events/epidemiological-update-outbreak-ebola-virus-disease-west-africa-18-december-2014 | Precedent for the episodic "harmonisation dump" channel: "the marked increase in the cumulative total number of cases in week 43 is due to a more comprehensive assessment of patient databases leading to 3 792 additional reported cases"; "In week 45/2014, the WHO carried-out a retrospective correction … reporting 299 fewer cases". Establishes that EVD database consolidation adds cases that occurred *throughout* the preceding period, i.e. a multi-week delay tail, and that corrections can be negative. |
| Atkins et al., **Under-reporting and case fatality estimates for emerging epidemics**, PMC4707560 — https://pmc.ncbi.nlm.nih.gov/articles/PMC4707560/ | Evidence that EVD case and death reporting completeness differ, and differ in *direction* by setting (Sierra Leone cases 72–95% more likely reported than deaths; Liberia deaths 55–64% more likely reported than cases). Justifies estimating cases and deaths separately rather than reusing one PMF. |
| Evaluation of EWARS for EVD, DRC 2018–2020, PMC8632192 — https://pmc.ncbi.nlm.nih.gov/articles/PMC8632192/ | Alert-system context: ~92% of alerts fail the suspected-case definition partly because of "a time lag of days between symptom onset … and the symptoms actually present at investigation"; community-death reports are a distinct alert stream; delays longer in rural zones. Supports the long right tail and the case/death asymmetry. |

No delay distribution or parameter in this note is remembered or invented; each is either
computed from an in-repo file (§3) or taken from a cited source above.

---

## 2. Frame

**Affected countries with active/ongoing reported transmission: DRC and Uganda.**

- **DRC** — `active`, last confirmed case 2026-07-25, 47–48 affected health zones across
  Ituri, North Kivu, South Kivu (silent), Haut-Uele and Tshopo.
- **Uganda** — retained as instructed as the cross-border affected country, but its status in
  `spread_summary.json` is **`silent`**: last confirmed case **2026-06-21**, all 831 contacts
  completed 21-day follow-up by 2026-07-13, last patient discharged 2026-07-16 starting the
  42-day countdown, and the in-repo case series records **0 new confirmed cases on every day
  from 2026-06-22 to 2026-07-21**. Its week-30 true cohort is therefore expected to be **zero
  or near-zero**; the Uganda rows are a **conditional / prospective** completeness profile —
  *if* an occurrence happened in week 30 under the current enhanced-surveillance regime, this
  is how it would be reported. That conditionality is the main caveat on the Uganda rows.
- **Excluded:** **France** (a single imported, laboratory-confirmed case notified 2026-06-24 in
  a returning physician, discharged 2026-07-04, no secondary transmission; `silent`) and
  **Germany** (a single US humanitarian worker medically evacuated to Frankfurt; not in WHO's
  country summary table). Both are single imported/medevac events with no local transmission.

**Current week.** ISO week 30 = Mon 2026-07-20 → Sun 2026-07-26; `current_week_ending = 2026-07-26`.
This is the most recent reporting week: the following week (ISO 31) began on 2026-07-27 and has
essentially no data at the forecast date (2026-07-28, a Tuesday).

**Anchors.** DRC `anchor_date = 2026-07-25` (INSP SitRep N° 72, day 5 of 7 of the week — the
2026-07-26 SitRep is not yet in the repo, so one full week-day of reporting is itself missing).
Uganda `anchor_date = 2026-07-21` (dashboard as-of, day 1 of 7; also the date of the last
Uganda-specific Africa CDC tabulation recorded in the repo). Anchors are per-row in the CSV.

**Horizons.** `+1 … +4` are weekly steps from `current_week_ending`:
2026-08-02, 2026-08-09, 2026-08-16, 2026-08-23. Reports dated 2026-07-26 fall into horizon +1.
Horizon `0` = as reported within the current week itself (i.e. up to the anchor).

---

## 3. Evidence and arithmetic

### 3.1 Weekly reported increments (computed from `DRC_numerical_data_daily.csv`)

Cumulative at the last report of each ISO week, differenced:

| ISO week | span | last report (days present) | new confirmed cases | new confirmed deaths | deaths/cases |
|---|---|---|---|---|---|
| 26 | 06-22 … 06-28 | 06-27 (5) | 226 | 93 | 0.41 |
| 27 | 06-29 … 07-05 | 07-05 (7) | 350 | 161 | 0.46 |
| 28 | 07-06 … 07-12 | 07-12 (7) | 339 | 198 | 0.58 |
| 29 | 07-13 … 07-19 | 07-19 (6) | 460 | 248 | 0.54 |
| **30** | **07-20 … 07-26** | **07-25 (6)** | **777** | **438** | **0.56** |

### 3.2 The 2026-07-22 harmonisation dump — the key measurement of recoverable backfill

Daily increments jump from ~50–80 cases and ~30–45 deaths to **+369 cases and +236 deaths on a
single day**, 2026-07-22 (2,536 → 2,905 cases; 1,033 → 1,269 deaths). INSP footnotes explicitly
that the large increases "result mainly from the integration of the harmonised provincial
databases [of Ituri and North Kivu] and do not reflect only the notifications of the last 24
hours", and redistributes zones accordingly: Mongbwalu 364 → 482, Nizi 224 → 308, Mangala
61 → 86, Lita 79 → 101, Tchomia 23 → 39, Nyankunde 99 → 114 (+280 of the +369 in six zones);
zone CFRs move correspondingly (Bunia 33.5% → 25.1%, Rwampara 32.2% → 48.0%).
[`context_summary.json`, surveillance_data_quality, latest report 2026-07-26]

**Backfill share `q` (share of ultimately-reported occurrences that arrive only via database
harmonisation).** The dump is dated against the accumulation window since the previous national
consolidation (16 June: Africa CDC records 1 case and 25 deaths added as backlog; INSP notes on
12 July that Ituri's zone table still reflected "the last consolidated distribution of 10 July"):

| assumed window | cases reported in window | q(cases) = 369/(reported+369) | deaths reported | q(deaths) = 236/(reported+236) |
|---|---|---|---|---|
| 4 wk (06-23 → 07-21) | 1,418 | 0.206 | 742 | 0.241 |
| 5 wk (06-14 → 07-21) | 1,728 | **0.176** | 841 | **0.219** |
| 6 wk (06-08 → 07-21) | 1,938 | 0.160 | 918 | 0.205 |

→ prior means **q(cases) = 0.18**, **q(deaths) = 0.22** (Beta, concentration 40 ⇒ 90% ≈ 0.09–0.29
and 0.12–0.34). The same INSP record shows the channel is genuinely episodic and multi-week:
77 previously unallocated confirmed cases and 10 deaths retrospectively reallocated in the period
to 2026-07-05; Haut-Uele revised 7 → 14 → 22 → 16 → 38 cases between 12 and 25 July; a further
Wamba case added after harmonisation on 25 July; two Kisangani PCR-positives held out of totals
pending Altona validation (7 July); Haut-Uele suspects uncounted pending INRB certification (10 July).
The ECDC/WHO 2014 precedent (3,792 cases added in week 43 from a database assessment) is the same
mechanism at larger scale.

### 3.3 Right-truncation of the current week

- **WHO marks the most recent epidemiological week in its curve as incomplete because of
  reporting delays**; INSP repeats in **every report published 13–26 July** that "recent
  fluctuations must be interpreted with caution because of notification delays and the
  progressive consolidation of the data". INSP has carried a standing footnote since 25 May
  that **deaths among confirmed cases are underestimated because diagnostic confirmation is late**.
- The week-30 report series stops at **2026-07-25**: the 2026-07-26 SitRep (1 of the week's 7
  days) is not yet available — a mechanical 1-day truncation on top of the delay.
- Dump size vs weekly incidence: **369/777 = 47% of all cases reported during week 30 were
  retrospective**, and **236/438 = 54% of the deaths** — i.e. roughly half of a typical week's
  "new" reports currently describe earlier occurrences.

### 3.4 Delay-shape evidence (fast lab catch-up vs long drag)

*Faster:*
- Laboratory decentralisation 1 → **16** operational diagnostic labs/testing units across Ituri
  and North Kivu plus INRB Kinshasa and INRB-Goma (WHO, data as of 19 July); capacity from
  ~200–400 tests/day at 2 sites to >2,000/day (WHO EUL announcement 2 July); North Kivu backlog
  reported **fully cleared** (WHO, 5, 12 and 19 July); new labs at Logo (20–21 July), Haut-Uele
  testing started 21 July, Kasenyi/Tchomia cross-border lab launched 23 July and inaugurated
  24 July; UNHAS flying samples.
- National alert-investigation coverage recovered over week 30 (84.1% on 20 July → 85.1% on
  25 July) as investigation carry-overs were reduced.

*Slower / long tail:*
- WHO still lists "delayed result reporting, weak data integration and information-management
  systems, limited logistics capacity" as persistent laboratory constraints (5, 12, 19 July).
- STAT/AP (22 July): waits of **more than four days** for some test results; patients leaving
  facilities before being diagnosed.
- Ituri's 24-hour alert-investigation rate fell for four consecutive days inside week 30
  (72.8% → 66.7% → 64.0% → 53.8% on 20–23 July) before recovering (74.0%, 81.9%), with up to
  **161 uninvestigated alerts carried over** to the next day.
- Ituri apparent test positivity rose to **51.3% on 25 July (115/224)** — the highest of the
  outbreak — against 5.2–12.5% in North Kivu: a strong signal that testing is not keeping up
  with transmission, so a substantial share of week-30 occurrences is never swabbed at all.
- Contact follow-up 74–78% in week 30 against a 95% target, with **8 health zones missing on
  24 July and 10 on 25 July**; Haut-Uele reported no follow-up data 20–23 July and investigated
  8.9% (24 July) and 11.5% (25 July) of alerts; Tshopo investigated 18.2% on 25 July.
- >80% of new cases arise outside known contact lists (WHO AFRO, 17 July); only ~15–20% of cases
  are linked to a registered contact (INSP/Africa CDC, 12–14 July).
- Insecurity: the Makeke point of control ceased functioning (17 July); Haut-Uele/Tshopo PoE
  coverage 20–27%; active conflict in Ituri and North Kivu limits access.

*Deaths specifically (longer, and structurally different backfill):*
- ~**two-thirds of deaths occur in the community** among people who never reached a health
  facility (WHO AFRO, 17 July); Africa CDC (22 July) puts >60% of new deaths as community deaths.
- Community deaths make up 18–42% of validated suspected cases on individual days through July,
  and are ascertained post-mortem, requiring a swab plus laboratory confirmation plus
  attribution — swabbing of intercepted bodies at points of control was 0% on 14, 15, 19, 20 and
  (in Ituri) 24 July; burial-supply stock-outs and refusal of post-mortem sampling are the
  leading reported burial-pillar challenge.
- Historical analogue: at Mongbwalu, a retrospective record review surfaced 45 previously
  unnotified community deaths alongside 57 hospital deaths — death ascertainment is heavily
  retrospective.
- The 22 July dump was proportionally larger for deaths (q = 0.22) than cases (q = 0.18), and the
  weekly deaths/cases ratio rose from 0.41 (wk 26) to 0.56–0.58 (wk 28–30), consistent with death
  reports lagging case reports and then catching up.

*Confounder — testing scale-up.* Al Jazeera (27 July) reports improved detection and testing
identifying additional cases, i.e. part of the recent rise is ascertainment, not transmission.
A scale-up simultaneously **accelerates** catch-up for the current cohort and **surfaces older
backlog**, inflating the apparent recent increments. This is why the dump is modelled as a
separate channel rather than folded into the routine delay, and why the intervals on the
`+1` late-report share are wide.

### 3.5 Uganda

- 0 new confirmed cases every day 2026-06-22 → 2026-07-21; 20 cumulative confirmed, 2 deaths,
  18 recoveries, **0 contacts under follow-up**, 831 contacts all completed 21 days by 13 July;
  2,482 persons tested (cumulative positivity 0.89% at 2,242 samples on 11 July).
- Four operational laboratories including mobile labs at **Bwera and Arua** with a stated
  **turnaround of under 24 hours**, backed by CPHL Wandegeya and UVRI Entebbe and a national
  integrated sample-transport network.
- Detection-lag evidence from Uganda's own last case: the DRC–Uganda truck driver had onset
  **15 June**, crossed into Uganda **19 June**, was isolated **20 June** and confirmed
  **21 June** — a **6-day onset → confirmation** interval. Uganda's second case was treated for
  suspected malaria before her condition worsened (misdiagnosis delay).
- Classification/reporting divergences remain: WHO carries 21 cases (20 confirmed + 1 probable)
  and 3 deaths for Kampala against the national dashboard's 20 and 2; contact-tracing
  percentages diverged sharply between Africa CDC and WHO through May–June; the affected health
  worker count was revised 5 → 4 on 14 June; the date of last case was reported as 5 June on
  14 June and later corrected to 21 June. → a small but non-zero consolidation channel.
- With zero contacts under follow-up, a new Ugandan occurrence would be found by **passive
  care-seeking / PoE alerting**, not by contact monitoring, which lengthens the front end of the
  delay even though the laboratory back end is fast.

---

## 4. Model and delay PMF

Implemented in `reasoning/2026-07-28_future-underreporting-full_model.py`. Structure follows the
standard nowcasting decomposition (occurrence intensity × reporting-delay PMF; NobBS / Höhle &
an der Heiden), applied **analytically to a single occurrence week** rather than fitted to a
reporting triangle — the in-repo data are national **cumulative daily totals with no line list**,
so no reporting triangle is observable and the delay PMF must be specified from the evidence in
§3 and the cited literature rather than learned. Parameter uncertainty is propagated by
Monte-Carlo (400,000 draws).

For horizon k with cut-off `cut_k` days after Monday 2026-07-20
(`cut_0` = anchor day index, `cut_k = 6 + 7k` for k = 1…4):

```
p_k = alpha_inf * [ (1 - q) * E_u[ F_lognorm(cut_k - u + 0.5 ; m, s) ] + q * H_k ]
unreported_this_week    = 1 - p_0
late_report_fraction_+k = p_k - p_{k-1}
still_unreported_+k     = 1 - p_k
```

- `alpha_inf` — fraction of true occurrences **ever** captured. This is the *permanent*
  ascertainment level and is deliberately **taken from the separately-estimated permanent
  undercount** so that the `+4` residual is a genuine bridge rather than a second, independent
  claim: `forecasts/underreporting/2026-07-28_full.csv` (same anchors, 2026-07-25 DRC /
  2026-07-21 Uganda) gives DRC cases `underreporting_factor` **2.62** (90% 1.97–3.53),
  DRC deaths **1.68** (90% 1.39–2.15), Uganda cases `reporting_rate` **0.775** (90% 0.566–0.896),
  Uganda deaths **0.886** (90% 0.753–0.954). Implemented as `M` lognormal (DRC cases median 2.62,
  log-sd 0.19, clipped [1.5, 5.0]; DRC deaths median 1.68, log-sd 0.14, clipped [1.1, 3.2]) and
  Beta (Uganda cases mean 0.775 conc 16; deaths mean 0.886 conc 26), giving drawn medians
  α = 0.381 / 0.595 / 0.786 / 0.896. The DRC case value sits inside WHO's independently stated
  **2–4×** true-to-official multiplier (STAT/AP 22 July; DG's "more than double", Al Jazeera
  25 July), so the external anchor and the in-repo estimate agree. Deaths are better ascertained
  than cases (community-death alert stream, safe-burial swabbing, reported CFR already 43.9% =
  1,405/3,200), consistent with Atkins et al.'s finding that case and death completeness differ.
- `q` — harmonisation-channel share; DRC 0.18 / 0.22 from §3.2; Uganda 0.10 / 0.12 from §3.5.
- `m, s` — routine onset → national-report delay (lognormal). DRC cases median **6.5 d**
  (draw-level log-sd 0.22, clipped 3.5–13 d), s ~ U(0.65, 1.10): the NEJM DRC anchor of 6.0 d
  (IQR 3–9) nudged up for the >4-day result waits and alert carry-overs, nudged down for 16 labs.
  DRC deaths median **8.5 d** (s ~ U(0.65, 1.15)) for post-mortem swab + confirmation +
  attribution. Uganda cases median **6.0 d** (wide, log-sd 0.35) — 24-h lab turnaround but
  passive detection; deaths **8.0 d**.
- `H_k` — cumulative harmonisation delivery, Dirichlet (concentration 14) on weekly shares
  DRC cases (0.08, 0.18, 0.24, 0.22, 0.28 for +1, +2, +3, +4, >+4) and deaths
  (0.07, 0.16, 0.23, 0.22, 0.32): national harmonisations have occurred roughly every 4–6 weeks
  (28 May, 16 June, 22 July), and because the channel **just fired on 22 July** the week-30 cohort
  is unlikely to be consolidated before late August. Uganda: fast (0.45, 0.30, 0.13, 0.07, 0.05).
- Occurrence-day weights ∝ exp(r·u), r ~ N(0.02, 0.015)/day for DRC (≈ ×1.15/week, consistent
  with reported weekly increments 350 → 339 → 460 and slower than the 11.7-day phylodynamic
  doubling time), flat for Uganda.
- `cut_0`: DRC = 5 (anchor 2026-07-25). Uganda = uniform on {1,…,5} — the in-repo evidence is
  frozen at 2026-07-21 (day 1), but a newly confirmed Ugandan case would enter the public record
  within a day or two of confirmation, so the effective in-week window is between day 1 and the
  DRC-equivalent day 5. This ambiguity is the reason the Uganda horizon-0 interval is wide
  (0.817–0.995).

Because `p_k` is monotone in k within every draw, medians of `still_unreported` are monotone and
the coherence identities hold exactly; median `late_report_+k` is set to the difference of the
`still_unreported` medians and intervals are the empirical quantiles of the increments, widened
where needed to contain that median. All values clipped to [0.005, 0.995].

### 4.1 Implied conditional weekly delay PMF (share of **eventually-reported** occurrences)

| country / metric | α (ever reported) | lag 0 | +1 | +2 | +3 | +4 | >+4 |
|---|---|---|---|---|---|---|---|
| DRC cases | 0.381 | 0.134 | 0.446 | 0.173 | 0.097 | 0.066 | 0.084 |
| DRC deaths | 0.595 | 0.089 | 0.375 | 0.193 | 0.124 | 0.086 | 0.133 |
| Uganda cases | 0.786 | 0.053 | 0.631 | 0.174 | 0.069 | 0.033 | 0.039 |
| Uganda deaths | 0.896 | 0.032 | 0.545 | 0.208 | 0.094 | 0.049 | 0.073 |

Read as: of every 100 DRC cases from this cohort that will **ever** be reported, ~13 were in the
week-30 SitReps, ~45 arrive in week +1, ~17 in +2, ~10 in +3, ~7 in +4 and ~8 only later. The
deaths PMF is shifted right (only ~9 in-week, ~13 arriving after +4) — the "retrospective
attribution" effect. Uganda's is far more front-loaded: ~63 of every 100 arrive in week +1.

Multiplying these by α and mapping to fractions of TRUE occurrences gives the CSV rows.

---

## 5. Results (medians, fractions of the week-30 TRUE cohort)

| country | metric | unreported_this_week (90%) | late +1 | +2 | +3 | +4 | still unreported +4 (90%) |
|---|---|---|---|---|---|---|---|
| DRC | cases | **0.949** (0.911–0.975) | 0.170 | 0.066 | 0.037 | 0.025 | **0.651** (0.520–0.747) |
| DRC | deaths | **0.947** (0.900–0.979) | 0.223 | 0.115 | 0.074 | 0.051 | **0.484** (0.341–0.600) |
| Uganda | cases | **0.958** (0.817–0.995) | 0.496 | 0.137 | 0.054 | 0.026 | **0.245** (0.107–0.438) |
| Uganda | deaths | **0.971** (0.846–0.995) | 0.488 | 0.186 | 0.084 | 0.044 | **0.169** (0.071–0.320) |

Recoverable backfill within four weeks (Σ late): DRC cases **0.298**, DRC deaths **0.463**,
Uganda cases **0.713**, Uganda deaths **0.802**. The headline `unreported_this_week` values are
similar across all four series (0.95–0.97) for opposite reasons: in DRC roughly two-thirds
(cases) / half (deaths) of it is *never* recovered, whereas in Uganda three-quarters or more of
it *is* recovered within one to two weeks. Half-completion of the recoverable backfill is reached
in week **+1** for every series; DRC deaths carry the longest tail (0.051 still arriving in +4,
against 0.025 for DRC cases).

### 5.1 Implied late counts (illustrative context only — not a count forecast)

Under a steady-state convolution with weekly growth ×1.15 and the PMF of §4.1, the current-week
cohort supplies ~17.0% of the cases and ~11.8% of the deaths reported during week 30. Applying
this to the 777 cases and 438 deaths reported in week 30 (or to the de-dumped, amortised weekly
flow of ~577 cases / ~300 deaths) gives roughly:

- **DRC cases:** ~100–130 of week 30's confirmations belong to the week-30 occurrence cohort;
  a further **~570–770** week-30 cases should surface as late reports over weeks +1…+4
  (~5.8 late reports for every on-time one), with ~12.3 per on-time case still missing at +4.
- **DRC deaths:** ~35–52 belong to the cohort; a further **~310–455** week-30 deaths should
  surface over +1…+4 (~8.7 late per on-time).
- **Uganda:** the week-30 true cohort is expected to be **zero**, so the implied late count is
  **0**; the fractions describe what would happen conditional on an occurrence.

These counts inherit the growth and steady-state assumptions and the identification problem
noted in §6; the fractions in the CSV, not these counts, are the deliverable.

---

## 6. Main uncertainties

1. **No reporting triangle.** The in-repo DRC data are national *cumulative daily totals*
   without occurrence dates, so the delay PMF cannot be estimated from a reporting triangle and
   is specified from documented delay anchors plus the observable dump arithmetic. This is the
   dominant structural uncertainty, and it is why intervals are wide rather than nominal.
2. **Accumulation window of the 22 July dump.** `q` moves 0.16 → 0.21 (cases) and 0.21 → 0.24
   (deaths) as the assumed window moves 6 → 4 weeks. The Beta priors span this.
3. **Timing of the next harmonisation.** The channel fired on 22 July; if the next integration
   comes earlier than the historical 4–6-week cadence (plausible given DHIS2 rollout, Africa CDC
   data-management deployments and the Bambu DHIS2-tracker briefing of 18 July), the +2/+3
   late-report shares would be larger and the +4 residual smaller.
4. **Testing scale-up cuts both ways.** 16 labs and >2,000 tests/day shorten the routine delay
   *and* surface older backlog. Ituri positivity of 51.3% on 25 July argues the surge is
   outrunning testing, which raises the permanent residual; UNHAS sample flights and the new
   Kasenyi/Logo labs argue the opposite. Not resolvable from the repo.
5. **Ultimate ascertainment is an imported input.** `alpha_inf` is taken from the separately
   estimated permanent undercount (`forecasts/underreporting/2026-07-28_full.csv`), which in turn
   rests substantially on WHO's 2–4× statement as relayed by two news outlets (STAT/AP,
   Al Jazeera) — medium confidence in the repo's own grading, and a *cumulative* figure applied
   here to a single recent week. The `+4` residual therefore inherits that estimate's uncertainty
   and is **not** independent evidence about permanent under-ascertainment. If current-week
   ascertainment is better than the outbreak average (labs 1 → 16), the +4 residual is overstated
   and the recoverable share understated. Only the `late_report_fraction` rows and the shape of
   the delay PMF are this model's own contribution.
6. **Deaths are the softer metric.** Death attribution requires post-mortem swabbing that failed
   entirely on several days of week 30, and the outbreak-average CFR is itself moving with
   harmonisation (Bunia 33.5% → 25.1%, Rwampara 32.2% → 48.0% in one day). Negative revisions
   are possible: the 2014 precedent includes a −299-case week, and INSP has revised suspected
   cases and North Kivu confirmed cases downward before.
7. **Uganda is conditional.** With zero incident cases, the Uganda rows are a completeness
   profile for a hypothetical week-30 occurrence, not an estimate about observed cases; and the
   horizon-0 cut-off is ambiguous between the frozen 21 July snapshot and a live reporting
   system (§4).
8. **Newly affected provinces.** Haut-Uele and Tshopo have far weaker reporting than Ituri/North
   Kivu (alert investigation 8.9–11.5% and 18.2% on 25 July; 20–27% of PoEs activated). The
   national estimate is a burden-weighted average dominated by Ituri (~90% of cases); if the
   epidemic's centre of gravity shifts toward the extension provinces, both the delay and the
   residual worsen.

## 7. Relation to permanent underreporting

`unreported_this_week` = recoverable backfill + permanent miss, both expressed against the same
TRUE cohort. Only the `late_report_fraction` rows are **recoverable** delay:
DRC 0.298 (cases) / 0.463 (deaths), Uganda 0.713 / 0.802.

The `still_unreported_fraction` at **+4** is the residual expected to remain missing once backfill
has run out. It exceeds the separately estimated permanent undercount by exactly the
not-yet-arrived >4-week tail of the delay PMF:

| country / metric | still_unreported at +4 (this file) | permanent undercount (`forecasts/underreporting/2026-07-28_full.csv`) | difference = >4-week tail |
|---|---|---|---|
| DRC cases | 0.651 | 0.618 | 0.033 |
| DRC deaths | 0.484 | 0.406 | 0.078 |
| Uganda cases | 0.245 | 0.225 | 0.020 |
| Uganda deaths | 0.169 | 0.114 | 0.055 |

This is the intended hand-off, not a second independent estimate: the permanent undercount is an
*input* to `alpha_inf` here (§4), so the two are consistent by construction and the difference is
purely the slow tail of harmonisation and retrospective death attribution that will still be in
flight at 2026-08-23. Deaths show the larger gap because retrospective attribution of community
deaths runs longer than laboratory confirmation of living cases.
