# Reporting-delay / backfill nowcast — most recent reporting week
## 2026 Bundibugyo virus disease outbreak, Democratic Republic of the Congo

| | |
|---|---|
| **forecast_date** | **2026-12-15** (Tuesday) |
| **information cutoff** | 2026-12-15T01:07:00Z |
| **current_week_ending** | **2026-12-13** (Sunday) — ISO week **2026-W50**, Mon 2026-12-07 → Sun 2026-12-13 |
| **anchor_date** | **2026-12-12** (**Saturday — the cohort week's sixth day**) — INSP SitRep **N°212**, cumulative **13 210** confirmed cases / **6 598** confirmed deaths |
| **country** | DRC only |
| **output** | `forecasts/future_underreporting/2026-12-15_full.csv` — 18 rows (2 metrics × (1 + 4 + 4)) |

> **Headline.** Of the week-50 cohort that will eventually be reported as confirmed,
> **90.2 %** of cases (90 % interval 0.822–0.951) and **62.3 %** of deaths (0.473–0.752) were
> **not yet** in the national totals at the end of that week. Four weeks of backfill recover
> 0.902 − 0.078 = **0.824** of the cases (**91 %** of everything the delay will ever return) and
> 0.623 − 0.088 = **0.535** of the deaths (**86 %**).

> **The frame is confirmed from the files, and this time it needs no caveat.** The launching
> message said the series runs through 2026-12-12 at 13 210 / 6 598 and asked for that to be
> verified. It is exact: `data/processed/DRC_numerical_data_daily.csv` ends at **2026-12-12** with
> those two values, so `anchor_date` = **2026-12-12** by the spec's own definition, and
> `current_week_ending` = **2026-12-13**, the latest Sunday on or before `forecast_date`. Unlike
> the 2026-12-08 vintage there is no divergence between the caller's frame and the data-faithful
> one (`frame.frame.caller_frame_note`).

> **What changed this week.** (1) **A batch reconciliation has been ANNOUNCED.** On every data day
> from 2026-12-06 to 2026-12-12 INSP reports that a *harmonisation and reconciliation of the data*
> is under way between its Data Management pillar and the provinces of **Ituri and Tshopo**, with a
> validation meeting pending, that **493 Ituri confirmed deaths** sit on a separate "to be
> allocated" line, and — explicitly — that **the figures currently published for those two
> provinces may still be revised** (§3.10). This is the first announced reconciliation since the
> Ituri exercise of 29 October that was published and withdrawn within a day; it is the batch
> channel `q` in INSP's own words, and it moves `q_cases` 0.165 → 0.175, `q_deaths` 0.214 → 0.230
> and both `H` vectors earlier. (2) **The burial channel deteriorated sharply.** The two-province
> Little's-law queue went **0.635 d → 0.907 d**; North Kivu swabbed **two** bodies on 8 December
> against 69 burials carried out, with eight swab failures; the Bunia safe-burial teams **struck
> on 7–9 December** over unpaid wages, leaving seven bodies unburied; the Beni burial pillar was on
> strike until 14 December; INSP names health-personnel strike movements on **all six** cohort days
> (§3.7, §3.11). (3) **The case mix got faster and the death mix got faster too**: `w_pm` 0.371 →
> **0.361**, `w_cte` 0.376 → **0.400** — and `w_cte` now sits exactly on WHO's own 9 December
> statement that six in ten Ebola deaths occur outside treatment centres (§3.9). (4) **An
> observable was lost**: INSP's national "of N samples analysed, M were positive" line is **not
> published for any cohort day**, so the national laboratory identity that has pinned the case
> channel in every previous vintage cannot be evaluated at all (§3.3). (5) The alert table, the
> transfer cascade and contact follow-up all **improved** (§3.11).

> **Net effect: cases flat, deaths slower.** Like for like at the pure publication cut
> (`cut0_5_pure`, directly comparable with every earlier vintage) cases are **0.907** against last
> week's 0.906 — the faster case mix exactly offset by the slower regime and the widened
> specimen→count dispersion — while deaths rise to **0.635** from 0.627.

> **What this is.** For the cohort of DRC cases whose **symptom onset** (and deaths whose **date of
> death**) falls inside ISO week 50 **and that will eventually be reported as confirmed**, this
> note estimates the fraction **not** yet in the national totals as of the end of that week
> (`unreported_this_week`, horizon 0), the **incremental** fraction arriving as late reports in
> each of the next four reporting weeks (`late_report_fraction`, +1…+4), and the **cumulative**
> fraction still missing at the end of each of those weeks (`still_unreported_fraction`).
>
> **Denominator.** Every fraction is of the **eventually-reported** week-50 cohort. Occurrences that
> are **never** reported are excluded; they are the subject of the separate permanent
> under-reporting task (`forecasts/underreporting/`). `still_unreported_fraction` at **+4** is the
> share of *recoverable* reports still in flight after four weeks — **very late reports, not
> never-reported ones** — and must **not** be read as a permanent undercount. The distinction does
> real work again this week: Reuters' finding that seven Ituri health zones were cut off from
> testing and safe burials for about two weeks is **partly** a never-reported phenomenon, which is
> why it moves `q_cases` by far less than its face value (§5.4 item 13).
>
> **What this is not.** Not a four-week count forecast. The counts in §7 are context only.

---

## 1. Sources

### 1.1 In-repo — every current-outbreak figure in this note traces to one of these

| File | What was used | Coverage used |
|---|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | national cumulative confirmed cases / deaths by INSP SitRep **data day**; every weekly total, every daily increment, the anchor, the backlog-dump screen and the revision check in §2–§3 | 2026-05-14 → **2026-12-12** (13 210 / 6 598), 204 DRC rows |
| `data/processed/DRC_numerical_data_daily_metadata.json` | anchor provenance | — |
| `data/spread-summaries/spread_summary.json` | per-SitRep **national daily line** for N°207–N°212 (data days 2026-12-07 → 2026-12-12) and for N°200–N°206 (the previous, now-complete week): new confirmations, community deaths, treatment-centre deaths, stated day total, stated cumulative totals, affected health zones and areas; `report_history` (publication lag, 81 INSP data days since 2026-09-20) | INSP to **2026-12-12** |
| `data/context-summaries/context_summary.json` | the **Ituri/Tshopo data-harmonisation record** (§3.10); the laboratory-pending and laboratory-functionality statements; the national contact-follow-up series; the alert-table provincial coverage; the investigation→isolation cascade; the burial-backlog narrative; the security, refusal and stoppage items | to **2026-12-12** |
| `data/npi-summaries/npi_summary.json` | provincial samples **received / analysed** on every cohort and previous-week day (the national total is no longer published — §3.3); safe-burial alerts, burials carried out, bodies swabbed, swab failures and burials **postponed** for Ituri, North Kivu, Tshopo and Haut-Uélé on every cohort day and on the previous week's days; the national alert table | to 2026-12-12 |
| `data/pharma-summaries/pharma_summary.json` | **only** the publication convention in INSP's own words — *"INSP reported for D (reported D+1)"* — present on all six cohort data days, which fixes the publication-based cut (§2.3). Nothing else in this file is read or used | to 2026-12-12 |
| `data/web_research/flexible_summary.json` | the delay anchors (Ebengo *et al.*; the pooled EVD onset-to-death estimate); the **epiforecasts BVDOutbreakSize** record; the Preprints.org entry–exit-ratio preprint of 3 December 2026 with its lengthening outcome-recording lag; the genomic-submission-lag record as a qualitative analogue for backfill | to 2026-12-15 |
| `data/web_research/other_findings_summary.json` | the simultaneous-but-differently-dated national tolls of the first and second weeks of December; the community-death-share discrepancy and its 9–10 December resolution; the WHO Director-General's 9 December Security Council briefing; the Beni governance dispute | to 2026-12-15 |
| `data/web_research/effectiveness_summary.json` | **the three load-bearing new records this vintage**: the seven cut-off Ituri health zones (testing and safe burials prevented, 1 000 contacts unmonitored, 18 of Nizi's 20 facilities closed); the **Bunia safe-burial strike of 7–9 December**; the **Beni burial-pillar strike lifted 14 December**; also the Bafwasende restart of 7 December and the Haut-Uélé laboratory-turnaround record | to 2026-12-15 |
| `data/web_research/acceptance_summary.json`, `screened_sources.json`, `flexible_screened_sources.json` | screened; the Mandima community-death record noted, no further reporting-delay content | to 2026-12-15 |
| `data/raw/bdbv2026_mobility_data/` + `data/processed/README_bdbv2026_mobility_data.md` | manifest `checked_at` **2026-07-27T00:18:32Z**, unchanged; the newest component predates the cohort Monday by **19.0 weeks** | — |
| `forecasts/future_underreporting/2026-12-08_full.csv`, `2026-12-01_full.csv` and the matching reasoning and code files | the previous vintages, used as a **prior** and as an **ex-post test** (§8), not copied. **No `prior_forecasts/` mount is present** (checked `prior_forecasts`, `<repo>/prior_forecasts`, `/home/user/prior_forecasts`, `/prior_forecasts` — all absent), so the in-repo copies were used | — |

**Revision check — nothing has been restated.** The processed series is monotone non-decreasing in
both metrics throughout, no row carries one metric only, and **every data day the 2026-12-08
vintage quoted is unchanged**: 2026-12-05 = 12 758 / 6 332 (that vintage's anchor), 2026-12-04 =
12 668 / 6 289, 2026-12-03 = 12 617 / 6 258, 2026-11-30 = 12 426 / 6 122, 2026-11-29 = 12 366 /
6 082, 2026-11-22 = 11 886 / 5 832, 2026-10-31 = 10 467 / 5 103, and the 2026-10-30 death cell still
carries the **pre-harmonisation** 5 058 (`frame.revision_check`, re-asserted independently in the
check script from the raw CSV). That last cell matters this vintage: the 29 October Ituri
harmonisation (+314 deaths) has now gone **forty-four days** without being re-applied, while a
*new* reconciliation has been announced (§3.10).

**Mobility note.** The mirror carries **no cohort-week reporting signal** and contributes nothing
quantitative; it is 19.0 weeks stale at the cohort Monday. Its only bearing is structural: the
corridors it maps are the same peripheral areas (Bas-Uélé, Nord-/Sud-Ubangi, Tshopo) where INSP
reports the weakest upward data flow — a qualitative argument for a fat right tail, not a model
input.

**Safety boundary.** Only population-level surveillance and reporting-delay statistics were taken
from any source. The pharma summary, which is largely clinical, was read **only** for the
publication-date wording. Several items newly added to `flexible_summary.json` at this vintage are
operational biological-methods material (a portable qRT-PCR performance study, a biologically
contained screening platform, nanoantibody work, a clinical case report); **those records were not
opened, summarised, transformed or used**, and nothing in this note or in the code depends on them.
Where any other source also contains laboratory-method, diagnostic, clinical or other
operational-protocol material, those portions were not read or used. The Haut-Uélé item is used
only for its single high-level surveillance-timeliness finding — that night-arriving samples wait
hours for a result — with no procedural content taken.

### 1.2 Web — methods, delay anchors and forecast context (no current-outbreak counts taken from here)

- **epiforecasts, *BVDOutbreakSize*** — <https://epiforecasts.io/BVDOutbreakSize/dev/estimates/summary>,
  **re-fetched 2026-12-15** at this vintage's cut-off. It is **unchanged**: data as of **4 December
  2026**, page last updated **8 December 2026**, latest growth rate **−0.002 to +0.009 per day**
  (30 %; −0.019 to +0.031 at 90 %), latest R 0.98–1.12 (30 %), 12 668 laboratory-confirmed cases at
  the cut-off — which still reproduces this repository's series at data day 2026-12-04 exactly. It
  publishes **no numerical reporting-delay distribution, no nowcast of incomplete recent weeks and
  no backfill or right-truncation estimate** (confirmed again on the fetched page). Its growth
  posterior is one of the two anchors for the occurrence tilt (§5.4 item 3), and it is now **a week
  stale**, which is why it is weighted against the in-repo readings rather than above them.
- **A targeted search for an independent nowcast, backfill or right-truncation analysis of this
  outbreak returned none again** (WebSearch, **2026-12-15**: "Bundibugyo Ebola 2026 DRC nowcast
  reporting delay right-truncation backfill epidemiological week completeness", and a second search
  for WHO AFRO December situation-report timeliness indicators) — the **ninth consecutive** vintage.
  The results were WHO AFRO weekly external situation reports, WHO Disease Outbreak News, ECDC event
  pages, UKHSA "Outbreaks under monitoring" and a CDC MMWR note; none supplies a delay distribution.
  Three qualitative points are corroborative and used as such only: ECDC states that DRC's confirmed
  case and death figures are **under continuous review and harmonisation** (support for the batch
  channel `q`, and now directly corroborated in-repo by §3.10); WHO plots confirmed cases and deaths
  **by date of notification**, i.e. by report date rather than onset (support for §3.3); and WHO
  notes that cases identified in newly reporting health zones **may reflect previously undetected
  transmission rather than recent introduction** (support for the batch channel's timing).
  Representative URLs:
  <https://www.ecdc.europa.eu/en/public-health-events/2026-eip-00026/2026-12-10>,
  <https://www.who.int/emergencies/disease-outbreak-news/item/2026-DON617>,
  <https://www.afro.who.int/countries/democratic-republic-congo/publication/ebola-bundibugyo-virus-disease-outbreak-democratic>,
  <https://www.gov.uk/government/publications/outbreaks-under-monitoring-in-2026/outbreaks-under-monitoring-week-39-week-ending-27-september-2026>.
  **No current-outbreak count was taken from any search result.**
- **Ebengo DM, Akilimali P, Mbala-Kingebeni P, et al.** *Early epidemiological and spatial
  assessment of the Bundibugyo Ebola virus outbreak 2026.* Epidemiological.org, posted 2026-06-12.
  <https://www.epidemiological.org/t/early-epidemiological-and-spatial-assessment-of-the-bundibugyo-ebola-virus-outbreak-2026/15>
  (held in-repo in `flexible_summary.json`; fetched and verified at the 2026-10-13 vintage, carried
  forward unchanged). **The only direct onset-to-REPORT measurement for this outbreak.**
  Onset→sample **Weibull(shape 1.157, scale 4.859), mean 4.6 d, n = 249**; onset→first result
  **Gamma(shape 5.335, rate 0.620), mean 8.605 d, median 8.07 d, n = 313**, on onsets 5–25 May 2026.
- **NEJM correspondence, *Clinical Characteristics of Patients Infected with Bundibugyo Virus,
  DRC*** (held in-repo): onset→sample median **4.8 d** (95 % CrI 3.5–7.8, n = 129), mean 7.4 d —
  the anchor for `case_onset_to_specimen_*`. Only the population-level interval statistics are used.
- **"Entry-Exit Ratio and Reproduction Number…"**, J. G. L. Verheyden, Preprints.org, posted
  **3 December 2026** (single author, not peer reviewed),
  <https://doi.org/10.20944/preprints202612.0389.v1> (in-repo, accessed 2026-12-08). Applying its
  indicator to DRC national surveillance it finds **the lag between case confirmation and recorded
  outcome lengthened from about 20 days to about 41 days between August and mid-November 2026**.
  That is a *different* delay from the one modelled here, so it sets no routine-delay parameter; it
  is used as direct evidence that this system's **administrative** closure of records is slow, which
  is why `H_deaths` still keeps 0.34 of its mass beyond +4 (§5.4 item 16).
- **Reporting-delay / nowcasting method literature** (no outbreak figures taken): Höhle & an der
  Heiden (2014) right-truncated-delay formulation; McGough, Johansson, Lipsitch & Menzies (2020)
  occurrence-intensity × delay-PMF decomposition; van de Kassteele, Eilers & Wallinga (2019) shape
  constraints; Park *et al.* (2024) double-interval-censoring continuity correction.
- **The three cohort-week operational findings taken from the in-repo web record** (each is a
  population-level response/surveillance fact, not an operational protocol):
  Reuters via The Star, 11 December 2026
  (<https://www.thestar.com.my/news/world/2026/12/11/congo039s-ebola-cases-exceed-13000-as-insecurity-hampers-the-response>)
  and Al Jazeera, 11 December 2026
  (<https://www.aljazeera.com/news/2026/12/11/dr-congo-ebola-cases-top-13000-as-insecurity-plagues-affected-areas>)
  — seven Ituri health zones cut off for about two weeks, 1 000 contacts unmonitored, **testing and
  safe burials prevented**; Al Jazeera with Reuters, 8 December 2026
  (<https://www.aljazeera.com/news/2026/12/8/ebola-outbreak-set-to-worsen-in-drc-amid-ongoing-clashes-who-warns>)
  — 18 of Nizi's 20 health facilities closed, about 80 % of the population displaced;
  Tchadinfos republishing TV5MONDE Afrique, 9 December 2026
  (<https://tchadinfos.com/2026/12/09/rdc-une-greve-laisse-sept-corps-de-victimes-debola-sans-etre-enterres-a-bunia/>),
  with the protest date corroborated by an AP photograph carried by CP24 on 11 December
  (<https://www.cp24.com/news/world/2026/12/11/ebola-outbreak-in-congo-tops-13000-confirmed-cases/>)
  — the **Bunia safe-burial strike of 7–9 December**, seven bodies left unburied; ACP, 14 December
  2026 (<https://acp.cd/province/beni-levee-de-la-greve-des-prestataires-du-pilier-enterrements-dignes-et-securises/>)
  — the **Beni burial-pillar strike lifted 14 December** after three months of arrears; and ACP,
  14 December 2026 (<https://acp.cd/science-sante-environnement/ebola-le-fonctionnement-24-24-de-laboratoire-recommande-pour-des-analyses-en-temps-reel/>)
  — Haut-Uélé's provincial health chief stating that samples arriving at night wait hours for a
  result. WHO Director-General, UN Security Council, 9 December 2026, relayed 10 December
  (<https://aljazeera.com/news/2026/12/10/who-calls-for-six-month-truce-to-contain-dr-congo-ebola-outbreak>):
  **six in ten Ebola deaths occurred outside treatment centres** — the external check on `w_cte`
  (§3.9).

### 1.3 Scripts written for this vintage

| Script | What it does |
|---|---|
| `reasoning/code/2026-12-15_future-underreporting-full_frame.py` | **evidence extraction only.** Reads in-repo files and writes every observed current-outbreak quantity used below into `…_frame.json`, with loud assertions wherever a fact the model relies on could silently stop being true |
| `reasoning/code/2026-12-15_future-underreporting-full_model.py` | the nowcast. Every judgement call is a named `PARAMS` entry carrying its justification string and its 2026-12-08 value. **Produces the published CSV.** 400 000 draws, seed 20261215 |
| `reasoning/code/2026-12-15_future-underreporting-full_handcheck.py` | reproduces all ten `p_k` by a different numerical route (log-linear interpolation on the tabulated marginal CDF) and computes the structural right-truncation floor |
| `reasoning/code/2026-12-15_future-underreporting-full_sensitivity.py` | 49 scenarios, each changing ONE named judgement call, plus `ALL_as_prev` as the architecture check |
| `reasoning/code/2026-12-15_future-underreporting-full_implied-counts.py` | the context-only count split of §7 and the burial-queue cross-check |
| `reasoning/code/2026-12-15_future-underreporting-full_check.py` | **1 980 assertions**, all passing: an independent re-derivation of the frame straight from the CSV and the summary JSONs, CSV schema / range / ordering / coherence / monotonicity, fresh-draw re-runs, the NumPy-for-SciPy replacements against closed forms, and every frame fact quoted in this note |

---

## 2. Frame

### 2.1 Country
DRC only. No Uganda or other-country figure enters anything here.

### 2.2 Week and anchor

`forecast_date` 2026-12-15 is a **Tuesday**; the latest Sunday on or before it is **2026-12-13**,
which is `current_week_ending` and the end of **ISO week 2026-W50** (Mon 2026-12-07 → Sun
2026-12-13). The DRC series' last row is **2026-12-12**, carrying both metrics, so
`anchor_date` = **2026-12-12** and `anchor` = **13 210 cases / 6 598 deaths**. The anchor is the
cohort week's **Saturday**, five days after the cohort Monday; **six of the seven cohort data days
are observed and the cohort Sunday is not** (`frame.frame`).

| | cases | deaths |
|---|---|---|
| cohort week Mon–Sat (2026-12-07…12), announced | **370** | **214** |
| previous week Mon–Sat (2026-11-30…12-05), announced | 392 | 250 |
| previous week **complete** (now observable) | **474** | **302** |
| W48 complete (2026-11-23…29) | 480 | 250 |
| W47 complete | 454 | 239 |

### 2.3 Cut convention — `cut_0 = 5`, observed on all three legs again

The cut is the latest information a reader has "by `current_week_ending`". The publication-based
rule used in every vintage of this note puts it at data day **Saturday 2026-12-12**, published
**Sunday 2026-12-13** — five days after the cohort Monday. Three repository facts pin it:

1. the INSP publication lag is **1 day on 80 of the 81 data days since 2026-09-20**, the sole
   exception being data day 2026-10-11 published 2026-10-13 (`frame.insp_publication_lag`);
2. the pharma summary states the convention in INSP's own words on **all six** cohort days —
   *"INSP reported for D (reported D+1)"* (`frame.publication_convention_pharma`, 6/6 at lag 1);
3. the **last INSP report ingested anywhere in this repository** is the one published 2026-12-13
   for data day 2026-12-12, so the corpus boundary **is** the cut
   (`corpus_boundary_equals_week_end = true`), and the cut data day **is** `anchor_date`.

The alternative reading — "as of the week end", i.e. data day 2026-12-13 — is a row the series does
**not** have (`dataday_reading_row_observed = false`), exactly as last week. `cut0_plus1_prob` is
therefore **held at 0.15**. Each draw carries ONE cut sequence, so the coherence identities are
exact on every draw; the mixture only widens the lower tail. Both pure readings are published as
scenarios: `cut0_5_pure` (cases 0.907 / deaths 0.635) and `cut0_6_pure` (0.862 / 0.546).

Two INSP reports **published** before the information cut-off — data days 2026-12-13 and
2026-12-14 — are **not in the corpus**. They are therefore not used; the gap is priced in the
regime scorecard's observability line.

### 2.4 Horizons

| horizon | `horizon_week_ending` = `horizon_date` | cut, days after cohort Monday |
|---|---|---|
| 0 | 2026-12-13 | 5 (6 with prob 0.15) |
| +1 | 2026-12-20 | 12 |
| +2 | 2026-12-27 | 19 |
| +3 | 2027-01-03 | 26 |
| +4 | 2027-01-10 | 33 |

---

## 3. Evidence

### 3.1 Daily reconstruction of the cohort week (SitReps N°207–N°212) — six of seven days

| data day | SitRep | new cases | community deaths | treatment-centre deaths | stated day deaths | series Δcases | series Δdeaths |
|---|---|---|---|---|---|---|---|
| Mon 2026-12-07 | N°207 | 48 | 15 | 17 | 32 | 48 | 32 |
| Tue 2026-12-08 | N°208 | 68 | 15 | 14 | 29 | 68 | 29 |
| Wed 2026-12-09 | N°209 | 81 | 35 | 15 | 50 | 81 | 50 |
| Thu 2026-12-10 | N°210 | 68 | 27 | 23 | 50 | 68 | 50 |
| Fri 2026-12-11 | N°211 | 53 | 15 | 15 | 30 | 53 | 30 |
| Sat 2026-12-12 | N°212 | 52 | 14 | 9 | 23 | 52 | 23 |
| **Mon–Sat** | | **370** | **121** | **93** | **214** | **370** | **214** |
| Sun 2026-12-13 | — | **not published / not ingested** | | | | | |

### 3.2 Corpus completeness

Six of seven cohort data days are present in both the series and the SitRep narrative. The cohort
Sunday is absent from both. The two reports published on 2026-12-14 and 2026-12-15 (for data days
2026-12-13 and 2026-12-14) are outside the corpus. No cohort day is missing a case count, a death
split or a stated cumulative total.

### 3.3 **The case series can no longer be shown to be a laboratory-result-date series**

In every vintage since 2026-10-06 the case channel has rested on a daily identity: the rise in the
national cumulative confirmed total equals **that day's published national positives**, which
establishes that the series is dated by laboratory result and that no national *aggregation* lag
needs pricing. **That identity cannot be evaluated this week.** INSP's national sentence *"of N
samples analysed, M (x %) were positive"* appears in the SitRep narrative for the last time on data
day **2026-12-05** and for no cohort day (`frame.testing.matched_mon_sat_change.national_line_days_in_cohort`
= `[]`; `frame.lab_identity_check` is empty across the cohort). On the previous week's six days it
still held 6/6, with positives 60, 58, 66, 67, 51, 90.

What survives is weaker but real:

- INSP's own **stated cumulative totals** reconcile to the series with a gap of **zero on all six**
  cohort days (`frame.cum_stated_vs_series`), which rules out a lag between INSP's narrative and
  the series — but not between the laboratory and INSP;
- the community / treatment-centre **death split** closes exactly against INSP's stated day total
  and that total equals the series increment on **all six** days (`frame.death_split_check`, 6/6
  and 6/6). This is now the only daily identity the cohort week supplies.

The consequence is handled in two places and nowhere else: `case_specimen_to_count_sdlog` is widened
(level unchanged — §5.4 item 10) and the regime scorecard carries an observability charge (§3.11 f).

### 3.4 Magnitude of right-truncation

Under the publication cut the cohort **Sunday has −0.5 days of delay available**, so its occurrences
cannot be reported at horizon 0 under *any* delay shape. With the model's occurrence weights that
alone bounds `unreported_this_week` from below by **0.1433** (`handcheck.structural_floor…cut0_5`).
Under the data-day cut (weight 0.15) every occurrence day has positive delay available and the
floor is 0. Both published headlines sit well above their own floor (asserted in the check script).

The **ex-post** reading of the previous cohort week says the floor is not an artefact of a quiet
seventh day: complete W49 is now observable, and its Sunday carried **82 of 474 cases (17.3 %)** and
**52 of 302 deaths (17.2 %)**, both **above** the uniform 14.3 % (`frame.expost.test_6…`).

### 3.5 Is the week faster or slower on the laboratory side? — **flat throughput at a falling yield**

With the national line gone, the like-for-like measure is the two main provinces' own **received**
counts on the days **both** published (Ituri + North Kivu carry ~94 % of confirmations):

| | days both published | samples received / day | positivity proxy (national confirmations ÷ two-province receipts) |
|---|---|---|---|
| previous week Mon–Sat | 30 Nov, 1, 4, 5 Dec | **499.0** | **12.98 %** |
| cohort week Mon–Sat | 7, 8, 9, 11 Dec | **506.8** (+1.55 %) | **12.33 %** (−0.64 pt) |

Flat throughput at a falling yield is more screening per confirmation — the same small credit as
last week. The proxy's numerator is national and its denominator two-province, so it is used only
for the week-over-week **direction** (`frame.provincial_testing.change.note`).

### 3.6 Direct measurement of specimen-side right-truncation — **clear at the cut, less observed**

Pending share (received − analysed, as % of received), by day
(`frame.provincial_testing.pending_pct_by_day`):

| | 7 Dec | 8 Dec | 9 Dec | 10 Dec | 11 Dec | **12 Dec (cut)** |
|---|---|---|---|---|---|---|
| North Kivu | 0.0 | 0.0 | 0.66 | 3.23 | **11.60** | **1.96** (6 of 306) |
| Ituri | 0.0 | 0.0 | 0.0 | **not published** | 0.0 | **not published** |

Previous week for comparison: North Kivu 0.41, 0.73, **31.39**, **35.05**, 2.23, 1.02, 4.17 %;
Ituri 0.0 on every day it published. So the epicentre's laboratory step is **clear at the cut
again**, and North Kivu's mid-week bulge is much smaller than last week's. But Ituri published no
laboratory line on **2026-12-10 and on the cut day itself**, where last week both provinces
published at the cut. That is why the credit is **−0.006** rather than last week's −0.009.

Three smaller provinces are explicitly backlogged: Bas-Uélé carried **36 samples in report between
its health-zone offices and its laboratory**, analysing none on 11 December; **Tshopo collected and
received 46 samples over 7–11 December for ONE sample analysed with a valid result**; Haut-Uélé
remained at **three of 13 laboratories (23 %)** with a point-of-entry report completeness of
**23.5 %** on 9 December.

### 3.7 Delay-shape evidence on the death channel — **the queue deepened sharply**

Little's-law depth = (end-of-day postponed burial alerts) ÷ (bodies swabbed that day). INSP states
the queue two ways — explicitly ("N alerts postponed at the end of the day") and from the other
side in the next day's sentence ("including N postponed from the previous day"). The **augmented**
reading uses both, with the **same rule on both weeks** (`frame.burial_queue_summary`,
`MANUAL_QUEUE` carries each wording).

**Ituri** — previous week 14/65, 14/14, 7/71, 3/47, 12/48, 7/63 → **57/308 = 0.185 d**;
cohort week 8/35, 14/59, 27/79, 8/61, 8/52 → **65/286 = 0.227 d**.

**North Kivu** — previous week 65/75, 86/76, 87/78, 90/69 → **328/298 = 1.101 d**;
cohort week 99/77, **89/2**, 76/83, 89/57, 76/68, 78/58 → **507/345 = 1.470 d**.

The 8 December North Kivu row is not a parsing artefact: INSP states *"62 death alerts were
received, 69 safe and dignified burials were carried out and **two bodies were swabbed with eight
swab failures**, 89 alerts being postponed and two bodies at Musienene remaining neither swabbed nor
secured."*

**Three like-for-like readings of the week-over-week change:**

| reading | previous | cohort | change |
|---|---|---|---|
| (i) Ituri only, augmented on both weeks | 0.185 d | 0.227 d | **+0.042 d** |
| (ii) two provinces, strict parse on both weeks | 0.573 d | 0.972 d | **+0.399 d** |
| (iii) two provinces, augmented on both weeks | 0.635 d | 0.907 d | **+0.271 d** |
| **median** | | | **+0.271 d** |

The 2026-12-08 vintage's third reading ("two-province cohort against Ituri-only previous") is
**dropped**: North Kivu now has qualifying readings in both weeks, so that comparison is no longer
like for like. Robustness: removing the extreme 8 December North Kivu row still leaves the
two-province change at **+0.163 d** (`two_province_change_excl_NK_8Dec`), so the direction does not
depend on it.

**The cross-current.** Swab **throughput** rose: matched Mon–Sat, Ituri + North Kivu went from a
mean of **86.7 to 105.2 bodies a day (+21.3 %)** (`frame.swab_throughput_matched_mon_sat`: 134, 58,
146, 11, 123, 48 → 112, 61, 162, 57, 129, 110). The teams are swabbing *more* bodies than last week;
the alert inflow rose faster still. That is why the applied move is the median (+0.271 d) rather
than reading (ii).

**Tshopo and Haut-Uélé remain outside the channel.** Tshopo swabbed 1, 1, 1, 0, 1 and 3 bodies
against 11, 12, 8, 13, 17 and 12 death alerts across the cohort week, with no complete safe burial
on three of those days.

### 3.8 Backlog-dump screen — **no flag in either metric**

On 1-day increments since 2026-08-01 (n = 129): cases mean 71.4, sd 16.3, threshold mean + 2 sd =
**104.1**; the cohort's largest increment is **81** (9 December). Deaths mean 37.2, sd 9.4,
threshold **56.0**; largest cohort increment **50**. No cohort day is flagged
(`frame.backlog_dump_screen`). Neither is any health-zone event: INSP states **no new health zone
was affected** on each of the six cohort days and the national count stands unchanged at **69 of
178 zones and 249 of 3 104 areas** on all six (`frame.health_zone_events`).

### 3.9 Composition of the cohort week — **both shares moved towards faster reporting**

| | cohort raw | correction applied | corrected | pooled with complete W49 | **70/30 value** |
|---|---|---|---|---|---|
| `w_pm` = community post-mortem ÷ cases | 121/370 = **0.3270** | +0.0031 | 0.3301 | 0.3746 (844 cases) | **0.3613** |
| `w_cte` = treatment-centre deaths ÷ day deaths | 93/214 = **0.4346** | −0.0052 | 0.4294 | 0.3874 (516 deaths) | **0.4000** |

Weekly `w_pm` readings: W46 0.3213 (7 narrative days), W47 0.3112 (only 3 narrative days parse —
a corpus gap, not a surveillance one), W48 0.3271 (7), **W49 0.4093** (7), cohort 0.3270 (6) — last
week's spike has unwound. Daily cohort `w_pm`: 0.313, 0.221, 0.432, 0.397, 0.283, 0.269.
Daily cohort `w_cte`: 0.531, 0.483, 0.300, 0.460, 0.500, 0.391.

**The correction is applied at half strength, because it has just failed its first ex-post test.**
The 2026-12-08 vintage measured the Mon-Sat→complete correction on W48 (`w_pm` −0.0039, `w_cte`
+0.0104) and applied it to its cohort reading. Complete W49 is now observable and the realised
corrections are **+0.0062** and **−0.0104** — **opposite in sign on both shares**
(`frame.composition.derivation.expost_correction_test`). Treating it as half signal and half noise
is the minimal response; the Beta concentrations are also loosened (§5.4 items 8 and 12).

**External check on `w_cte`.** WHO's Director-General told the UN Security Council on 9 December
2026 that **six in ten** Ebola deaths occurred outside treatment centres, i.e. `w_cte` ≈ **0.40**.
That is exactly where the 70/30 rule lands this week — the first vintage in which INSP's own split
and WHO's framing agree (WHO's November framing was two thirds outside, `w_cte` ≈ 0.33). The
agreement is why the parameter is allowed to move 0.024 in one week. Against it, Mandima's
provincial reporting (ACP, 14 December) puts more than 300 of 511 local deaths in the community, a
reminder that the national two-way split hides large geographical spread.

### 3.10 **The batch channel, named by INSP** — a live Ituri/Tshopo reconciliation

`frame.data_harmonisation_exercise`, built from `context_summary.json` (record starting
2026-12-06, category `surveillance_data_quality`, location `national`):

- stated on **7 of 7** data days from **2026-12-06 to 2026-12-12**, i.e. on every cohort data day;
- a *"work of harmonisation and reconciliation of the data … between the team of the Data
  Management pillar and the provinces of **Ituri and Tshopo**"*, with *"a harmonisation meeting with
  the stakeholders … held for validation"*;
- the pillar is *"consolidating and updating the national MVE-17 database, verifying the consistency
  of the data on confirmed cases, deaths and recoveries between the provincial bases, the national
  base and the situation reports, identifying the discordances and the missing data requiring
  correction or validation by the provincial teams"*;
- *"continuing the process of allocating to health zones the deaths that are not attributed to them,
  particularly in Ituri, where **493 confirmed deaths** are still carried on a separate 'to be
  allocated' line"* (repeated on 8, 10, 11 and 12 December);
- and explicitly: *"the figures currently published for Ituri and Tshopo **may still be revised**"*.

This is the `q` channel in INSP's own words, and the first announced reconciliation since the
29 October Ituri exercise (+314 deaths, SitRep N°169, withdrawn the next day). **It is not treated
as a committed addition**: much of what it would deliver is re-attribution of deaths already counted
nationally to health zones, and the one previous exercise was withdrawn within a day. It is treated
as a **live delivery mechanism**, which is what `q` and `H` price — raising both `q` means and moving
both `H` vectors earlier, with the concentrations left wide (§5.4 items 13–16).

### 3.11 The reporting environment — alerts, contacts, stoppage

**(a) Alert table — complete, and the cascade improved.** Seven provinces transmitted alert data on
**all six** cohort days (last week: seven on 1–5 December, six on 30 November). Daily alert volume
4 400, 5 944, 4 955, 4 593, 4 849, 4 787. The transfer share of investigated suspects recovered to
**52.5 % (262/499)** and **68.0 % (385/566)** on the two days the table states it, against a falling
51.5 → 45.3 % line a week ago. A **new** gap opened one step earlier, though: only **370 of 439**
validated alerts were investigated on 10 December (84.3 %), **439 of 510** on 11 December (86.1 %)
and **374 of 447** on 12 December (83.7 %), where a week ago every validated alert was recorded as
investigated.

**(b) Contact follow-up — the collapse stopped.** National denominator across the cohort days
31 581, 30 215, 30 309, 30 877, 31 420, 31 353 — against a fall from 39 496 to 28 319 in the four
days before. Rate 81.2, 81.6, 83.8, 80.0, 82.8, 82.0 % (mean **81.9 %** against 81.5 %). Still far
below the 95 % threshold; Haut-Uélé at 63.9 % and North Kivu at 76.5 % on 10 December; three
provinces with no contact under follow-up at all; Africa CDC's framing unchanged (about 27 % of
expected contacts identified, 11 % of new cases from people already on contact lists).

**(c) Security and stoppage — now stoppage as much as violence.** Seven Ituri health zones cut off
from humanitarian aid for about two weeks with **testing and safe burials prevented** and 1 000
contacts unmonitored (Reuters, 10 December; Al Jazeera, 11 December); 18 of Nizi's 20 health
facilities closed and about 80 % of its population displaced, with more than 30 responders
relocated or evacuated (WHO's Catherine Smallwood, 8 December). INSP names **strike movements of
health personnel** among its coordination challenges on **all six** cohort days and on 12 December
gives them an explicit operational effect on the functioning of health areas and facilities; the
Masereka transit-centre providers were on strike on 8–9 December. The **Bunia safe-burial teams and
their drivers struck on 7–9 December** over more than two months of unpaid wages, leaving seven
bodies unburied; the **Beni burial pillar** was on strike over three months of arrears until
14 December. A **pay commission was sequestered** at the Ganga health-zone office in Bas-Uélé on
11–12 December. The Butuhe point of control remains closed since 26 September. Security constraints
kept community relays out of villages in Pawa and Boma Mangbetu on 12 December. Bodies escaping
post-mortem ascertainment are recorded on four separate cohort days: two bodies linked to an attack
in Mandima (7 December), five bodies intercepted at Ituri points of control without any swab
(8 December), a Haut-Uélé body taken away before the burial team arrived (11 December), and a
Tshopo body that could not be intercepted because the taxi drivers refused to collaborate plus
three bodies not secured at Musienene and Kalunguta because the body bag was refused (12 December).

**Against all that:** no new mass-displacement event is recorded *inside* the cohort week (the
114 000 newly displaced belong to the previous week); **Bafwasende's health and response activities
restarted on 7 December** after about six weeks; and North Kivu's ambulances completed all 38 and
all 40 journeys requested on 11 and 12 December.

---

## 4. What the permitted evidence does **not** let me assess

1. **No reporting triangle.** The repository carries cumulative totals by **report date** only. No
   onset dates, no dates of death, no delay distribution by occurrence week. The delay distribution
   is therefore *constructed* from component anchors, not fitted to this outbreak's own triangle.
   This is the single largest limitation and it is unchanged across every vintage.
2. **Horizon 0 can never be scored directly.** Without onset dates, the fraction of an occurrence
   cohort reported by a given date is unobservable in this repository. Only the cut, the publication
   lag, the absence of restatement, the announced weekly volumes and the composition corrections are
   testable ex post (§8).
3. **The onset-to-report gap for the CURRENT week is unmeasured.** Ebengo *et al.* measured it on
   May onsets; nothing in the cohort week measures it. Whether the 8.6-day onset→result interval of
   May still holds in December is an assumption carried by the regime factor.
4. **National laboratory throughput is no longer published**, so the national testing-scale-up
   signal that previous vintages used is replaced by a two-province proxy on four matched days
   (§3.5). Ituri's own laboratory line is missing on two of six cohort days, including the cut day.
5. **The batch channel's SIZE is announced but not quantified.** INSP says the Ituri/Tshopo figures
   may be revised; it does not say by how much, in which direction, or when. The 493 unattributed
   Ituri deaths are already in the national total, so they are not a stock of unreported deaths.
6. **Never-reported versus very-late cannot be separated** in the cut-off zones. Of the cases and
   deaths occurring in seven Ituri health zones where testing and safe burials were prevented, some
   will be found retrospectively and some never. Only the first belongs here.
7. **No independent nowcast exists** for this outbreak (ninth consecutive negative search), so there
   is no external estimate of these quantities to calibrate against.
8. **Mobility data is 19 weeks stale** and contributes nothing quantitative.

---

## 5. Model

### 5.1 Why an analytic single-week nowcast rather than a fitted triangle

Because no triangle exists (§4.1). The estimator follows the Höhle / an der Heiden formulation —
treat `p_k` as a **right-truncated delay CDF** evaluated at the cut, not as an empirical completion
ratio — with the McGough *et al.* decomposition of occurrence intensity × delay PMF, and the
van de Kassteele shape constraints (unimodal in delay, effectively zero beyond a maximum delay),
which the lognormal components satisfy by construction.

### 5.2 Estimator

Per metric and per Monte-Carlo draw (400 000 draws, seed 20261215):

```
cut_0 ~ 5 with prob 0.85, 6 with prob 0.15        (one cut sequence per draw)
p_k   = (1 - q) * E_u[ F_routine(cut_0 + 7k - u + 0.5) ]  +  q * Hcum_k

unreported_this_week    = 1 - p_0
late_report_fraction_+k = p_k - p_{k-1}
still_unreported_+k     = 1 - p_k
```

with `u = 0 (Mon 2026-12-07) … 6 (Sun 2026-12-13)`, occurrence-day weights `w_u ∝ exp(r u)`, and the
+0.5-day double-interval-censoring continuity correction of Park *et al.* The coherence identities
hold **exactly on every draw** (asserted at `atol = 1e-9` inside the model); the published numbers
are **marginal quantiles** of that joint distribution.

Two channels are mixed. `F_routine` is the routine surveillance pathway. `q` is the share of the
eventually-reported cohort that reaches the national total only through database cleaning /
provincial reconciliation — a **batch** channel with no mass at lag 0 and its own weekly timing `H`
over (+1, +2, +3, +4, >+4). This week that channel is not an inference: INSP has announced it
(§3.10).

### 5.3 Routine delay distributions

**Cases** — a mixture of a living channel and a post-mortem channel, weighted by `w_pm` = 0.361:

- living: onset → specimen (lognormal, median anchored at **4.4 d**, log-sd 0.19, clipped to the
  NEJM 95 % CrI on the median **[3.0, 7.8]**, component sd-log U(0.72, 1.05)), convolved
  (Fenton–Wilkinson) with specimen → national count (median U(0.55, 1.80) d, sd-log **U(0.55,
  1.15)**);
- post-mortem: onset → death (median U(7.2, 9.6) d, sd-log U(0.45, 0.75) — **biological, and the one
  component NOT scaled by the regime factor**), convolved with death → post-mortem result.

**Deaths** — a mixture weighted by `w_cte` = 0.400:

- intra-treatment-centre: death → report, median U(0.35, 1.00) d — same-day to next-day, because the
  community / intra-CTE split closes against INSP's own stated day total on **6 of 6** cohort days
  and matches the series increment on all six;
- community: death → post-mortem result, median **U(2.12, 6.12) d** (centre **4.12 d**), sd-log
  **U(0.80, 1.38)** — the shared physical channel, slowed by the median queue reading (§3.7).

All reporting-side medians are multiplied by a **system-wide timeliness regime factor**
`g ~ LogNormal(0.021, 0.160)` clipped to [0.68, 1.50] (realised median **1.021**, 90 %
0.785–1.328). The onset→death component is excluded from `g` because it is biology, not reporting.

### 5.4 The judgement calls, and what each rests on

Every entry below is a named `PARAMS` key in the model script carrying its justification string and
its 2026-12-08 value; the isolated effect of each is the corresponding scenario in §9.

| # | parameter | 12-08 → **12-15** | rests on | isolated effect (median, cases / deaths) |
|---|---|---|---|---|
| 1 | `cut0_offset_days` | 5 → **5** | §2.3. The publication cut is observed on **all three** of its legs again — the 1-day lag on 80 of 81 data days, INSP's own "reported D+1" wording 6/6, and the corpus boundary being exactly 2026-12-13 — and the cut data day **is** `anchor_date` | — |
| 2 | `cut0_plus1_prob` | 0.15 → **0.15** | §2.3. The observational situation is identical to last vintage's: the cohort Sunday row is absent and the publication reading is exactly what the repository holds. **Still the largest single judgement of the vintage** | base 0.902 / 0.623 against pure-5 0.907 / 0.635 and pure-6 0.862 / 0.546 |
| 3 | `occurrence_tilt_r_mean` | +0.003 → **+0.001** | four matched report-date readings: W50/W49 Mon–Sat cases **−0.00825**/day and deaths **−0.02221**/day; W49/W48 complete cases **−0.00180** and deaths **+0.02699**. Mean **−0.00132**/day. epiforecasts' growth posterior is **unchanged and a week stale** (re-fetched 2026-12-15; data to 4 December), midpoint **+0.0035**. +0.001 is roughly the midpoint and inside both | 0.900/0.620 at the cases reading, 0.897/0.614 at the deaths reading, 0.902/0.625 at epiforecasts |
| 4 | `occurrence_tilt_r_sd` | 0.024 → **unchanged** | the four readings span −0.022 to +0.027/day; the cohort's daily case line swings 48, 68, 81, 68, 53, 52 and its death line 32, 29, 50, 50, 30, 23; epiforecasts' 90 % interval alone spans −0.019 to +0.031 | — |
| 5 | `regime_log_mean` | +0.018 → **+0.021** | a named **scorecard** that sums exactly to the value (asserted in the check script). **(a) testing −0.002** (two-province receipts 499.0 → 506.8/day, +1.55 %, at a positivity proxy of 12.98 % → 12.33 %, −0.64 pt; §3.5). **(b) measured specimen pending −0.006** (North Kivu 6 of 306 = 2.0 % at the cut and ≤3.2 % on four of six days, Ituri 0 % on all four days it published — but Ituri silent at the cut and on 10 December; §3.6). **(c) laboratory and sampling network +0.004** (Haut-Uélé 3 of 13 laboratories and 23.5 % report completeness; Tshopo one valid result from 46 samples over five days; Bas-Uélé 36 samples in transit, none analysed on 11 December; Haut-Uélé's health chief publicly asking for round-the-clock laboratory staffing because night samples wait hours). **(d) alert table and investigation +0.002** (seven provinces 6/6 and transfer share up to 52.5–68.0 %, against a new investigation gap of 83.7–86.1 %; §3.11a). **(e) contact follow-up +0.003** (denominator recovered to ~31 400 from 28 319, rate mean 81.9 %, still far below 95 %; §3.11b). **(f) publication and observability +0.004** (cohort Sunday absent; two published reports not ingested; **the national laboratory identity check lost entirely**; §3.3). **(g) security and stoppage +0.016** (seven cut-off Ituri zones with testing and safe burials prevented; Nizi 18 of 20 facilities closed; strike movements named 6/6 with an explicit operational effect on 12 December; the Bunia and Beni burial strikes; the sequestered pay commission; against: no new displacement event inside the week, Bafwasende restarting, ambulances at full service; §3.11c). **Sum = +0.021** | 0.899/0.620 at `regime_at_zero`; 0.901/0.623 at last week's +0.018 |
| 6 | `regime_log_sd` | 0.150 → 0.155 → **0.160** | widened a second notch: the indicators still disagree (laboratory, alerts and contacts better; burials, stoppage and cut-off zones worse) **and** this vintage loses an observable | negligible on the medians; widens both tails |
| 7 | `w_pm_mean` | 0.371 → **0.361** | §3.9. Cohort raw **0.3270**, corrected (half-strength) 0.3301, pooled with complete W49 0.3746, 70/30 → **0.3613**. A **faster** setting for cases | 0.903 at the previous value; 0.898 at the cohort raw; 0.903 at the pooled; 0.907 at complete W49 |
| 8 | `w_pm_conc` | 22 → **20** | loosened on the **ex-post failure** of the partial-window correction (§3.9) and on five weekly readings spanning 0.311–0.409 | widens the case band slightly |
| 9 | `case_specimen_to_count_median` | [0.55, 1.80] → **unchanged** | §3.3. The identity that pinned this level is unobservable this week; the weaker aggregation check (stated cumulative = series, 6/6) still holds. Moving the level with no positive evidence would be guessing | 0.915 at the `slow_aggregation` scenario [0.80, 2.40] |
| 10 | **`case_specimen_to_count_sdlog`** | [0.55, 1.05] → **[0.55, 1.15]** | **this is where the lost identity check is priced.** A step that can no longer be verified daily, and whose provincial readings range 0 %–11.6 % carry-over inside one week, needs more dispersion, not a different centre | small upward effect on the case headline and on `still_+4` |
| 11 | `death_to_pm_result_median` | U(2.05,5.65) → **U(2.12,6.12)** | central anchor 3.850 → **4.121 d (+0.271)**, the **median of the three like-for-like queue readings** (+0.042 / +0.399 / +0.271; §3.7), applied as an absolute move because that is what Little's law delivers. The half-width is widened 1.80 → 2.00 d on the demonstrated instability of the level | deaths 0.616 at the previous value; 0.617 at the Ituri-only reading; 0.628 at the strict two-province reading; 0.620 excluding the 8 December North Kivu row |
| 12 | `w_cte_mean` | 0.376 → **0.400** | §3.9. Cohort raw **0.4346**, corrected (half-strength) 0.4294, pooled 0.3874, 70/30 → **0.4000** — and exactly WHO's own 9 December "six in ten outside treatment centres". A **faster** setting for deaths | deaths 0.631 at the previous value; 0.612 at the cohort raw; 0.628 at the pooled; 0.646 at WHO's November two-thirds |
| 13 | `w_cte_conc` | 16 → **15** | loosened for the same ex-post reason as `w_pm_conc`, and on a +0.024 one-week move | — |
| 14 | `q_cases_mean` | 0.158 → 0.165 → **0.175** | **+0.012 for the announced Ituri/Tshopo reconciliation** (§3.10: stated 7/7 days, validation meeting pending, INSP's own "may still be revised"); **−0.002** for no new or reactivated health zone 6/6, stated cumulative reconciling 6/6, no dump-screen exceedance, a complete alert table and Bafwasende **reconnecting**. Held to +0.010 net because much of the reconciliation is re-attribution rather than new national totals, and because an unknown and probably large part of the cut-off-zone loss is **never**-reported. Upper anchor unchanged (WHO 26 July: 272 of 839 cases = 32.4 %) | cases `still_+4` 0.077 at the previous value; 0.092 at the WHO upper anchor; 0.059 with no batch channel at all |
| 15 | `q_deaths_mean` | 0.214 → **0.230** | both legs moved the same way for the first time. **SIZE**: queue 0.635 → 0.907 d, North Kivu two bodies swabbed on 8 December, the Bunia strike's seven unburied bodies, safe burials prevented in seven zones, and four separate cohort days with bodies escaping post-mortem ascertainment. **DELIVERY**: the announced reconciliation, with 493 Ituri deaths on a "to be allocated" line. **Against**: swab throughput +21.3 % and `w_cte` up to 0.400. Upper anchor unchanged (WHO 26 July: 174 of 470 deaths = 37.0 %) | deaths `still_+4` 0.084 at the previous value; 0.132 at the WHO upper anchor; 0.042 at the 493/6 598 share; 0.019 with no batch channel |
| 16 | `H_cases` | (0.27,0.27,0.17,0.10,0.19) → **(0.28,0.27,0.17,0.11,0.17)** | 0.02 out of >+4 into +1 and +4: an announced, daily-worked exercise with a pending validation meeting is far more likely to land inside four weeks than the dormant channel of the last six weeks. Only 0.02, because the same week supplies the opposite argument (seven zones without testing for two weeks, Haut-Uélé at 3 of 13, Tshopo and Bas-Uélé backlogged) | cases `still_+4` 0.082 at the previous `H` |
| 17 | `H_deaths` | (0.13,0.17,0.19,0.14,0.37) → **(0.15,0.18,0.19,0.14,0.34)** | 0.03 out of >+4 into +1 and +2. The announced reconciliation is specifically about **deaths**, and swabbing throughput rose 21.3 %. The mass stays heavily beyond +4 (0.34 against 0.17 for cases) because an unswabbed death can only enter by administrative reconciliation, the one previous exercise was withdrawn within a day, and the lengthening-outcome-lag finding points the other way | deaths `still_+4` 0.095 at the previous `H` |
| — | `case_onset_to_specimen_*`, `onset_to_death_*`, `cte_death_to_report_*`, `death_to_pm_result_sdlog`, `regime_clip`, `q_cases_conc`, `q_deaths_conc` | **unchanged** | their anchors (NEJM, Ebengo, WHO) did not move; the death split still closes 6/6 and 6/6, which is now the only daily identity the week supplies, so `cte_death_to_report_median` is deliberately left alone; the batch concentrations stay wide because nothing has been **delivered** | — |

### 5.5 Calibration

**(a) Against the NEJM onset→sample statistic.** The living channel's onset→specimen median draws
to **4.49 d** (NEJM point 4.8, 95 % CrI 3.5–7.8) — up from 4.48 last week, purely the regime factor.
The *pooled* case-side onset→specimen quantity, which mixes in the post-mortem channel's whole
onset-to-death interval, is necessarily longer and must not be compared with 4.8 directly.

**(b) Against this outbreak's own direct onset→REPORT measurement.** Ebengo *et al.*'s
Gamma(5.335, 0.620) has mean **8.605 d**, median **8.074 d**. The model's marginal case delay has
median **8.46 d** — **0.38 d slower**, close to the 0.34 d of last week, although the inputs have
moved in opposite directions (a faster case mix against a slower regime and wider aggregation
dispersion). The check script asserts that the model is slower than the Ebengo median and within
1 d of its mean. The two still differ in shape: the model's body is slower in the first days (CDF at
3.5 d: 0.161 vs 0.049) and its tail fatter (at 14.5 d: 0.737 vs 0.928). Taking the gamma literally
is the **`ebengo_shape`** scenario of §9 (headline **0.953**, `still_+4` **0.024**): more missing
now, recovered faster.

**(c) Against the external delay range.** The model's case marginal (median 8.46 d) sits between
epiforecasts' Isiro-based ~4 d prior and Akhmetzhanov *et al.*'s 11.6 d mean for North Kivu 2018–19
/ Tariq *et al.*'s terminal 11.9 d — inside the DRC-EVD literature range, nearer its slow end, which
is where a system finding nine confirmations in ten outside its contact lists belongs.

**(d) Deaths.** Marginal median **1.86 d** (last week 2.10, then 1.89) — same-day/next-day
treatment-centre deaths mixed with a community post-mortem channel whose central anchor is now
4.12 d. Of the deaths announced in the cohort week, the model implies about **39 %** occurred in
that same week (97 of the 251-death central cohort in §7 = 38.7 %), against 39.3 % a week ago.

**(e) Order-of-magnitude check on the >+4 death mass.** The model puts **8.8 %** of a week's eventual
deaths beyond four weeks. Applied to the 6 598 confirmed deaths accumulated over the epidemic's
~30.4 weeks, that is ≈ **583** deaths nationally arriving after four weeks. The withdrawn Ituri
exercise alone would have delivered **314**, and the newly announced reconciliation is working on a
file that carries **493** unattributed Ituri deaths. So the >+4 mass remains of the same order as
what the observed exercises imply — which is why §11 again ranks the batch channel high and why
`big_batch` (`still_+4` = 0.141) remains the relevant upside scenario.

**(f) Burial-queue cross-check on the death channel.** On the cut day INSP states 8 postponed
alerts in Ituri and 78 in North Kivu — **86 bodies in the visible end-of-day queue**. The cohort
week's own yield was 121 community post-mortem confirmations per 631 bodies swabbed = **0.192
confirmations per body**, so the visible queue alone carries about **16.5 confirmed deaths** that
cannot have been reported by the cut — **6.6 %** of the week's completed announced deaths. That is
a *floor* on the death channel's carry-over from one directly observed stock, and it is comfortably
inside the model's 62.3 % headline, most of which is the onset/death-to-result interval rather than
a visible queue.

### 5.6 An independent hand-check of the headline

`_handcheck.py` reproduces every `p_k` from three quantities only — the tabulated marginal delay
CDF, the cut, and `q`/`H` — using **log-linear interpolation** rather than the model's own lognormal
evaluation, i.e. a different numerical route. Because `cut_0` is a mixture, the comparison is
against the model's **pure-cut re-runs**. Every one of the **twenty** `p_k` values (two metrics ×
five horizons × two cut readings) reproduces within **0.0083**, and the check script asserts it:

| | `p_0` | `p_1` | `p_2` | `p_3` | `p_4` |
|---|---|---|---|---|---|
| cases, hand-check (cut 5) | 0.0972 | 0.4961 | 0.7384 | 0.8549 | 0.9165 |
| cases, model (cut 5) | 0.0934 | 0.4962 | 0.7421 | 0.8606 | 0.9213 |
| deaths, hand-check (cut 5) | 0.3675 | 0.6959 | 0.7947 | 0.8602 | 0.9031 |
| deaths, model (cut 5) | 0.3653 | 0.7000 | 0.8022 | 0.8683 | 0.9111 |

The residual is a Jensen gap (the model's median of a non-linear function of the draws against the
function evaluated at the mean CDF), so a small positive bias is expected.

---

## 6. Results

### 6.1 Cumulative reported share of the week-50 cohort, `p_k` (medians, cut mixture)

| horizon | week ending | cases `p_k` | deaths `p_k` |
|---|---|---|---|
| 0 | 2026-12-13 | **0.098** | **0.377** |
| +1 | 2026-12-20 | 0.501 | 0.703 |
| +2 | 2026-12-27 | 0.745 | 0.803 |
| +3 | 2027-01-03 | 0.862 | 0.869 |
| +4 | 2027-01-10 | 0.922 | 0.912 |

### 6.2 The conditional weekly delay PMF (this *is* the delay distribution)

| | lag 0 | +1 | +2 | +3 | +4 | >+4 |
|---|---|---|---|---|---|---|
| **cases** | 0.098 | **0.399** | 0.239 | 0.114 | 0.057 | 0.078 |
| **deaths** | **0.377** | 0.320 | 0.094 | 0.059 | 0.036 | 0.088 |

Read: a week-50 case that is ever confirmed has about a 1-in-10 chance of being in the national
total by the end of its own week and a 1-in-2.5 chance of arriving in the single following week;
a week-50 death that is ever confirmed is nearly four times as likely to be in-week, because
two fifths of deaths occur inside treatment centres and enter the same day's table.

### 6.3 Deliverable fractions — medians and 90 % intervals (full 10 %…90 % bands in the CSV)

**Cases**

| quantity | horizon | week ending | median | 90 % interval |
|---|---|---|---|---|
| `unreported_this_week` | 0 | 2026-12-13 | **0.902** | 0.822 – 0.951 |
| `late_report_fraction` | +1 | 2026-12-20 | 0.399 | 0.319 – 0.476 |
| `late_report_fraction` | +2 | 2026-12-27 | 0.239 | 0.179 – 0.303 |
| `late_report_fraction` | +3 | 2027-01-03 | 0.114 | 0.074 – 0.166 |
| `late_report_fraction` | +4 | 2027-01-10 | 0.057 | 0.032 – 0.097 |
| `still_unreported_fraction` | +1 | 2026-12-20 | 0.499 | 0.370 – 0.622 |
| `still_unreported_fraction` | +2 | 2026-12-27 | 0.255 | 0.165 – 0.360 |
| `still_unreported_fraction` | +3 | 2027-01-03 | 0.138 | 0.076 – 0.220 |
| `still_unreported_fraction` | +4 | 2027-01-10 | **0.078** | 0.035 – 0.142 |

**Deaths**

| quantity | horizon | week ending | median | 90 % interval |
|---|---|---|---|---|
| `unreported_this_week` | 0 | 2026-12-13 | **0.623** | 0.473 – 0.752 |
| `late_report_fraction` | +1 | 2026-12-20 | 0.320 | 0.224 – 0.401 |
| `late_report_fraction` | +2 | 2026-12-27 | 0.094 | 0.048 – 0.162 |
| `late_report_fraction` | +3 | 2027-01-03 | 0.059 | 0.024 – 0.129 |
| `late_report_fraction` | +4 | 2027-01-10 | 0.036 | 0.012 – 0.097 |
| `still_unreported_fraction` | +1 | 2026-12-20 | 0.297 | 0.163 – 0.457 |
| `still_unreported_fraction` | +2 | 2026-12-27 | 0.197 | 0.095 – 0.339 |
| `still_unreported_fraction` | +3 | 2027-01-03 | 0.131 | 0.057 – 0.250 |
| `still_unreported_fraction` | +4 | 2027-01-10 | **0.088** | 0.034 – 0.187 |

**How fast it backfills.** Cases: four fifths of everything the delay will ever return arrives in the
first two weeks (0.399 + 0.239 = 0.638 of 0.824 recovered in four weeks = 77 %). Deaths: the first
week does most of the work (0.320 of 0.535 = 60 %), but the tail is proportionally fatter — the
`still_+4` share of what is missing at horizon 0 is 0.078/0.902 = **8.7 %** for cases against
0.088/0.623 = **14.1 %** for deaths.

---

## 7. Implied late counts (context only — the deliverable is fractions)

Nothing in the published CSV depends on anything in this section. The cohort week is incomplete in
the series (six of seven data days), so the announced volume is completed with an explicit rule:
the **Sunday share of a complete reporting week**, averaged over the two weeks where both windows
exist in the frame (W48 0.100 cases / 0.104 deaths, W49 **0.173** / **0.172**), mean **0.1365** and
**0.1381**. Applied to the observed Mon–Sat totals: announced 7-day ≈ **428.5 cases** and
**248.3 deaths**.

The volume ANNOUNCED in a reporting week draws on several occurrence weeks, so with a weekly cohort
`C` growing at log rate ρ per week and the conditional weekly delay PMF `f_j` (the >+4 mass placed
at 5.5 weeks), `announced_W = C_W · Σ_j f_j e^{−ρ j}`, hence `C_W = announced_W / S`.

At the model tilt (ρ = 7 × 0.001 = 0.007/week):

| | cohort | in-week | +1 | +2 | +3 | +4 | >+4 | **late total +1…+4** |
|---|---|---|---|---|---|---|---|---|
| cases | 434 | 43 | 176 | 105 | 50 | 25 | 34 | **356** |
| deaths | 251 | 97 | 82 | 24 | 15 | 9 | 23 | **131** |

At the metric-specific W50/W49 Mon–Sat tilts the cohorts are 382 cases / 194 deaths with late totals
314 and 101; flat growth gives 428 / 248 and 352 / 130. These are **context**: a reader should take
from them that roughly **350 week-50 cases and 130 week-50 deaths are expected to arrive as late
reports over the next four weeks**, with another ~34 cases and ~23 deaths arriving after that.

---

## 8. Comparison with the 2026-12-08 vintage, and what changed

**No `prior_forecasts/` mount is present** (four candidate paths checked, all absent), so the
in-repo copies of the previous vintages were used as prior and as ex-post test.

### 8.1 What the series has since revealed — six ex-post tests

1. **No restatement.** Every data day the 2026-12-08 vintage quoted is unchanged (§1.1). The
   pre-harmonisation 2026-10-30 death cell still reads 5 058, so the 29 October exercise is now
   **forty-four days** un-applied. **PASS** (the vintage assumed no restatement).
2. **The assumed +1 cut existed and was published as assumed.** Data day 2026-12-12 is in the
   series (SitRep N°212) and was published 2026-12-13. **PASS.**
3. **The previous cohort Sunday is now observable.** 2026-12-06 = 12 840 / 6 384, i.e. **+82 cases
   and +52 deaths** — the one direct test of that vintage's cut mixture, and it confirms that the
   Sunday report existed with substantial content. **PASS.**
4. **The publication lag held.** All seven new data days (2026-12-06 … 2026-12-12) were published at
   a one-day lag. **PASS.**
5. **The partial-window correction FAILED in sign — on both shares.** The 2026-12-08 vintage
   measured the Mon-Sat→complete correction on W48 (`w_pm` −0.0039, `w_cte` +0.0104) and used it to
   "correct" its cohort readings to 0.3991 and 0.3784. Complete W49 is now observable: the realised
   corrections are **+0.0062** and **−0.0104**, opposite in sign and about 0.010–0.021 away from the
   corrected values. **FAIL**, and this is the one place where the ex-post record changes the method
   rather than the inputs.
6. **The one-week burial-queue move did not persist.** The 2026-12-08 vintage read the queue as
   −0.256 d (an improvement) and applied it in full. This week the same rule reads **+0.271 d**.
   Nothing in that vintage predicted persistence, so this is not a scoring failure, but it is direct
   evidence that this measurement is volatile at the ±0.3 d scale.

### 8.2 What I changed as a result

- **The partial-window correction is halved** (`PARTIAL_WINDOW_CORRECTION_SHRINK = 0.5`) and both
  Beta concentrations are loosened (`w_pm_conc` 22 → 20, `w_cte_conc` 16 → 15). Taking the
  correction at face value would have given `w_pm` 0.359 and `w_cte` 0.403 — a difference of about
  0.004 on the case headline (`composition_full_correction`: 0.898 / 0.615), so the honest change is
  in the **uncertainty**, not the point.
- **The queue rule is kept but its reading set is corrected.** The median-of-three rule is
  unchanged; the reading that is no longer like for like (two-province cohort against Ituri-only
  previous) is dropped and replaced by a two-province strict-parse reading on both weeks. The extra
  uncertainty is placed in the half-width of the median's uniform (1.80 → 2.00 d), not in a
  shrinkage factor — so the rule stays stable across vintages while the band widens.
- **`regime_log_sd` widened a second notch** (0.155 → 0.160), for the lost observable.
- **`case_specimen_to_count_sdlog` widened** (1.05 → 1.15), for the lost identity check.

### 8.3 Side by side

| | 2026-12-08 | **2026-12-15** | like-for-like at pure cut 5 |
|---|---|---|---|
| cases `unreported_this_week` | 0.901 (0.821–0.950) | **0.902** (0.822–0.951) | 0.906 → **0.907** |
| cases `still_+4` | 0.078 | **0.078** | 0.079 → **0.079** |
| deaths `unreported_this_week` | 0.616 (0.468–0.743) | **0.623** (0.473–0.752) | 0.627 → **0.635** |
| deaths `still_+4` | 0.088 | **0.088** | 0.089 → **0.089** |

**Architecture check.** Re-running this vintage's machine with the **entire** 2026-12-08 parameter
set (`ALL_as_prev`, §9) gives cases **0.900 / 0.078** and deaths **0.616 / 0.088** against that
vintage's published 0.901 / 0.078 and 0.616 / 0.088 — reproduction to 0.001, i.e. the model has not
changed, only its inputs. The check script asserts this to 0.004.

**Why the case headline barely moved although four inputs did.** `w_pm` 0.371 → 0.361 is worth
−0.001, the tilt −0.002 is worth −0.001, `regime` +0.003 is worth +0.001, the wider
`case_specimen_to_count_sdlog` and `q_cases` +0.010 are worth about +0.002 between them. They very
nearly cancel. **Why the death headline rose.** The queue (+0.271 d) and `q_deaths` (+0.016) add
about +0.015, against `w_cte` (+0.024) which takes off about −0.008.

---

## 9. Sensitivity (`…_sensitivity.json`, 49 scenarios, 120 000 draws each)

Selected rows (`unreported_this_week` / `still_+4` medians):

| scenario | cases | deaths |
|---|---|---|
| **base** | **0.902 / 0.078** | **0.624 / 0.089** |
| `cut0_5_pure` (comparable with every earlier vintage) | 0.907 / 0.079 | 0.634 / 0.089 |
| `cut0_6_pure` | 0.862 / 0.075 | 0.546 / 0.088 |
| `cut0_plus1_prob_half` | 0.886 / 0.077 | 0.593 / 0.088 |
| `no_batch` (`q` = 0) | 0.881 / 0.059 | 0.508 / 0.019 |
| `big_batch` (`q` = 0.300 / 0.400) | 0.917 / 0.090 | 0.709 / 0.141 |
| `q_deaths_at_who_upper_anchor` (0.370) | — | 0.694 / 0.132 |
| `q_deaths_at_unattributed_ituri_share` (493/6 598) | — | 0.546 / 0.042 |
| `q_cases_at_who_upper_anchor` (0.324) | 0.920 / 0.092 | — |
| `fast_cases` / `slow_cases` (±25 % on the onset→specimen median) | 0.877 / 0.921 | — |
| `slow_aggregation` ([0.80, 2.40] d) | 0.915 / 0.080 | — |
| `death_pm_queue_ituri_only` (+0.042 d) | — | 0.617 / 0.087 |
| `death_pm_queue_two_province_strict` (+0.399 d) | — | 0.628 / 0.089 |
| `death_pm_queue_excl_NK_8Dec` (+0.163 d) | — | 0.620 / 0.087 |
| `death_pm_queue_unchanged_from_prev` (+0.000 d) | — | 0.616 / 0.086 |
| `w_pm_at_cohort_raw` (0.327) / `w_pm_at_complete_prev_week` (0.409) | 0.898 / 0.907 | — |
| `w_cte_at_cohort_raw` (0.435) / `w_cte_at_who_two_thirds` (0.333) | — | 0.612 / 0.646 |
| `composition_full_correction` (correction at full strength) | 0.898 / 0.076 | 0.615 / 0.088 |
| `regime_at_zero` | 0.899 / 0.076 | 0.620 / 0.088 |
| `flat_growth` | 0.901 / 0.078 | 0.623 / 0.089 |
| `tilt_W50_vs_W49_deaths` (−0.0222/day) | 0.897 / 0.078 | 0.614 / 0.088 |
| `ebengo_shape` (this outbreak's own onset→report gamma) | **0.953 / 0.024** | — |
| `ALL_as_prev` (architecture check) | 0.900 / 0.078 | 0.616 / 0.088 |

**What the scenario set says.** The case headline is robust: every scenario except the cut
convention and `ebengo_shape` keeps it inside 0.877–0.921. The death headline spans 0.508–0.709,
and almost all of that range is the **batch channel** — the single quantity this repository measures
least well and the one INSP has just announced it is working on. The `still_+4` values are even more
batch-dominated: 0.019 with no batch channel against 0.141 with a large one.

---

## 10. Self-check

`reasoning/code/2026-12-15_future-underreporting-full_check.py` — **1 980 assertions, 0 failures.**

- **Frame re-derived independently** of the frame builder, straight from
  `DRC_numerical_data_daily.csv` and the summary JSONs: `current_week_ending` 2026-12-13 (a Sunday,
  ISO week 50), cohort Monday 2026-12-07, `anchor_date` 2026-12-12 at 13 210 / 6 598, the anchor is
  the cohort Saturday, the only missing cohort data day is the Sunday, cohort Mon–Sat 370 / 214,
  complete W49 474 / 302 with a Sunday increment of 82 / 52, series monotone throughout, no
  half-populated row, no restatement of any quoted data day.
- **Cut**: data day 2026-12-12 published 2026-12-13, observed in the series, equal to `anchor_date`,
  corpus boundary equal to the week end, cohort-Sunday row absent, publication lag 1 day on 80 of 81
  data days with the single 2026-10-11 exception, INSP's own "reported D+1" wording on 6/6 cohort
  days, the two published-but-not-ingested reports exactly as named.
- **Right-truncation**: the cohort Sunday is the only occurrence day excluded at cut 5 and none is
  excluded at cut 6; the structural floor is 0.143 and **both** pure-cut-5 headlines exceed it.
- **Reconciliations**: the national laboratory identity is **absent** for the cohort (asserted
  absent, never present-and-broken) and still holds 6/6 on the previous week's days with positives
  60, 58, 66, 67, 51, 90; the death split closes 6/6 and matches the series 6/6; INSP's stated
  cumulative reconciles with gap zero on every cohort day.
- **Composition**: cohort raw shares equal 121/370 and 93/214 exactly; the realised W49 corrections
  are +0.0062 and −0.0104; the ex-post sign reversal is asserted on both shares; the shrink is 0.5;
  both means equal the frame's 70/30 derivation to 0.002; `w_pm` fell and `w_cte` rose; `w_cte` sits
  within 0.005 of WHO's 0.40.
- **Testing, pending, queue, swabs**: the national line is absent for every cohort day; the
  two-province receipt change is +1.55 % at −0.64 pt; North Kivu is 6 of 306 at the cut and Ituri
  published no line at the cut or on 10 December; the Ituri and North Kivu queue ratios reproduce
  57/308, 65/286 and 507/345; the two-province queue deepened; the median reading is +0.271 d and
  equals the applied move to 0.02 d; the deterioration survives removing the 8 December row; the
  North Kivu 8 December reading (89 postponed, two bodies swabbed) is as quoted; matched Mon–Sat
  swab throughput is +21.3 % on six days each side.
- **Regime**: the scorecard sums exactly to +0.021; the two laboratory lines are credits; security
  is the largest line; the realised multiplier matches exp(0.021).
- **Batch channel**: the reconciliation is stated on every cohort data day, starts 2026-12-06,
  carries 493 unattributed Ituri deaths and the "may still be revised" wording; both `q` means rose;
  both `H` >+4 masses fell; both `H` vectors sum to 1.
- **Alerts, contacts, zones, dump screen**: seven provinces on all six days; transfer shares
  262/499 and 385/566, both above the previous week's 45.3 % low; contact denominator recovered and
  never below 28 319; no new health zone; 69 of 178 throughout; no dump-screen flag in either metric.
- **CSV**: header matches the specification byte for byte; **19 lines = header + 18 rows**; the 18
  metric × quantity × horizon combinations are present exactly once each; `country` = DRC;
  `horizon` = 0 exactly on the `unreported_this_week` rows; every `horizon_week_ending` equals
  `current_week_ending` + 7k; every value matches `\d\.\d{3}`, lies in [0, 1] and is weakly
  ascending across `lo90 … hi90`.
- **Coherence**: at **every** quantile level and for both metrics, `still_unreported` is
  non-increasing in k and never exceeds `unreported_this_week`; the median identity residual is
  −0.015 (cases) and −0.027 (deaths), both inside the 0.05 tolerance and of the expected sign
  (quantiles do not add).
- **Per draw**: a fresh 40 000-draw re-run re-asserts `unreported = Σ late + still_+4` and
  `still_+k = unreported − Σ_{j≤k} late_j` at `atol = 1e-9`, `still` non-increasing, every fraction
  in [0, 1], and reproduces both published headlines to within 0.01.
- **Numerics**: the NumPy replacements for SciPy (normal CDF, regularised lower incomplete gamma)
  check against closed forms at 1e-9 or better; the hand-check's maximum residual across all twenty
  `p_k` is 0.0083.
- **Architecture**: `ALL_as_prev` reproduces the 2026-12-08 published medians to 0.004.
- **Calibration**: case marginal delay median 8.46 d, death 1.86 d, living-channel onset→specimen
  median inside the NEJM credible interval, model slower than Ebengo's median and within a day of
  its mean.
- **Implied counts**: every split sums to its cohort.

---

## 11. Main uncertainties, ranked

1. **The batch channel `q`, and now its timing.** It drives almost the whole death range
   (0.508 with no batch, 0.709 with a large one) and most of `still_+4` in both metrics. This week
   it stopped being an inference and became an announcement — but an announcement is not a delivery,
   and the one previous delivery was withdrawn within a day. Whether the Ituri/Tshopo validation
   meeting produces a revision inside four weeks is the single largest open question in this note.
2. **The cut convention.** `cut0_plus1_prob` alone moves the case headline 0.862–0.907 and the death
   headline 0.546–0.635. It is a definitional choice about what "reported by `current_week_ending`"
   means, not an empirical one, and the repository cannot settle it because the cohort Sunday row
   does not exist.
3. **The loss of the national laboratory identity.** Eight vintages of case-channel confidence
   rested on a daily check that is simply not published any more. The response here is wider
   dispersion, not a different centre — but if the line does not come back, the case channel will be
   progressively less anchored, and a silent change in how the series is dated would not be visible.
4. **The absence of a reporting triangle.** The delay distribution is constructed from component
   anchors measured in May (Ebengo, NEJM) and from this week's composition and queue readings. It is
   not fitted to this outbreak's own onset-to-report data, because that data is not in the
   repository.
5. **The burial-queue reading's volatility.** The same rule gave −0.256 d last week and +0.271 d
   this week, and the three defensible readings of this week alone span +0.042 to +0.399 d. North
   Kivu's 8 December row (two bodies swabbed) is genuine but extreme; the week's direction survives
   its removal, but the magnitude does not.
6. **Never-reported versus very-late in the cut-off zones.** Seven Ituri health zones went about two
   weeks without testing or safe burials. Some of those occurrences will be recovered
   retrospectively (this task) and some never (the under-reporting task). Nothing in the repository
   separates them, and `q_cases` was deliberately moved less than the face value of the disruption
   because of it.
7. **Composition volatility.** `w_pm` moved +0.08 and then −0.08 in two weeks; `w_cte` moved +0.024
   in one. The partial-window correction that is supposed to tame the six-day window has now been
   shown to be unreliable in sign. The concentrations are loosened, but the shares remain the
   noisiest inputs after `q`.
8. **A stale external anchor.** epiforecasts has not updated since 4 December, so the only
   independent growth estimate is a week behind the cohort it is being used on.
9. **Strike dynamics.** Three separate responder-pay stoppages touched the burial pillar inside or
   adjacent to the cohort week. One was resolved on 14 December, after the cut. If the resolutions
   hold, next week's queue should recover; if they recur, the death channel's tail will fatten
   further. Nothing in the repository forecasts that.
