# Reporting-delay / backfill nowcast — most recent reporting week
## 2026 Bundibugyo virus disease outbreak, Democratic Republic of the Congo

| | |
|---|---|
| **forecast_date** | **2026-12-08** (Tuesday) |
| **information cutoff** | 2026-12-08T01:00:00Z |
| **current_week_ending** | **2026-12-06** (Sunday) — ISO week **2026-W49**, Mon 2026-11-30 → Sun 2026-12-06 |
| **anchor_date** | **2026-12-05** (**Saturday — the cohort week's sixth day**) — INSP SitRep **N°205**, cumulative **12 758** confirmed cases / **6 332** confirmed deaths |
| **country** | DRC only |
| **output** | `forecasts/future_underreporting/2026-12-08_full.csv` — 18 rows (2 metrics × (1 + 4 + 4)) |

> **Headline.** Of the week-49 cohort that will eventually be reported as confirmed,
> **90.1 %** of cases (90 % interval 0.821–0.950) and **61.6 %** of deaths (0.468–0.743) were **not
> yet** in the national totals at the end of that week. Four weeks of backfill recover
> 0.901 − 0.078 = **0.823** of the cases (**91 %** of everything the delay will ever return) and
> 0.616 − 0.088 = **0.528** of the deaths (**86 %**).

> **A note on `anchor_date`.** The message that launched this run named `anchor_date` = 2026-12-06.
> The agent specification defines it as *"the latest date on or before the cutoff on which the DRC
> series reports either cumulative confirmed cases or deaths"*, and
> `data/processed/DRC_numerical_data_daily.csv` ends at **2026-12-05**. The data-faithful value
> **2026-12-05** is therefore used and written into every CSV row; `current_week_ending` is
> 2026-12-06 as instructed, and so are the four horizon week endings. The divergence is a label on
> one column, not a change of frame: §2.3 shows that the **publication cut this nowcast uses is the
> 2026-12-05 data day either way**. This is the pipeline's own long-standing convention — the
> 2026-11-24 vintage likewise carried `anchor_date` 2026-11-20 against `current_week_ending`
> 2026-11-22.

> **What changed this week: the laboratory got better, the security situation got worse, and the
> case mix got slower.** (1) **Specimen-side right-truncation is essentially gone at the cut.** On
> the cut data day Ituri received 253 samples and tested **all** of them and North Kivu analysed
> **291 of 294** (1.0 % pending), against **65 of 231 still under analysis in Ituri (28.1 %)** at
> last week's cut (§3.6). (2) **Post-mortem swab throughput nearly doubled**: Ituri + North Kivu
> went from a mean of **47.7** to **86.7** bodies a day on matched windows (+81.8 %), and Ituri's
> Little's-law burial queue fell from **0.805 d to 0.179 d** (§3.7). (3) Against that, **North
> Kivu's own burial queue is deep and growing** — 87 alerts postponed at the end of the cut day
> with 86 carried into it — so the national queue move is only **−0.256 d**, not Ituri's −0.625 d.
> (4) **The community post-mortem share of confirmations jumped from 0.327 to 0.403**
> (corrected 0.399), on five of six days above 0.39 (§3.9) — a *slower* case mix, because a
> post-mortem confirmation carries the whole onset-to-death interval first. (5) **Security
> deteriorated sharply and now bites the reporting functions directly**: fresh clashes displaced
> 74 000 people in North Kivu and 40 000 in Ituri, 31 WHO staff were evacuated or moved from
> **seven** Ituri health zones, contact tracing and **safe burials** are named as disrupted, and two
> drivers carrying response supplies were killed on the night of **5–6 December**, at the cut
> itself (§3.10). The timeliness regime therefore falls from **+0.054 to +0.018**.

> **Net effect: the case headline barely moves, the death headline improves.** Like for like at the
> pure publication cut (`cut0_5_pure`, directly comparable with every earlier vintage) cases are
> **0.906** against last week's 0.905 — the laboratory improvement and the regime unwind are almost
> exactly cancelled by the jump in the post-mortem share — while deaths fall to **0.627** from
> 0.645.

> **What this is.** For the cohort of DRC cases whose **symptom onset** (and deaths whose **date of
> death**) falls inside ISO week 49 **and that will eventually be reported as confirmed**, this note
> estimates the fraction **not** yet in the national totals as of the end of that week
> (`unreported_this_week`, horizon 0), the **incremental** fraction arriving as late reports in each
> of the next four reporting weeks (`late_report_fraction`, +1…+4), and the **cumulative** fraction
> still missing at the end of each of those weeks (`still_unreported_fraction`).
>
> **Denominator.** Every fraction is of the **eventually-reported** week-49 cohort. Occurrences that
> are **never** reported are excluded; they are the subject of the separate permanent
> under-reporting task (`forecasts/underreporting/`). `still_unreported_fraction` at **+4** is the
> share of *recoverable* reports still in flight after four weeks — **very late reports, not
> never-reported ones** — and must **not** be read as a permanent undercount. The distinction does
> real work this week: the largest new signal of the week, the loss of physical reach of 114 000
> newly displaced people and seven evacuated Ituri health zones, is **partly** a never-reported
> phenomenon, which is why it moves `q_cases` by only +0.007 (§5.4 item 11).
>
> **What this is not.** Not a four-week count forecast. The counts in §7 are context only.

---

## 1. Sources

### 1.1 In-repo — every current-outbreak figure in this note traces to one of these

| File | What was used | Coverage used |
|---|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | national cumulative confirmed cases / deaths by INSP SitRep **data day**; every weekly total, every daily increment, the anchor, the backlog-dump screen and the revision check in §2–§3 | 2026-05-14 → **2026-12-05** (12 758 / 6 332), 197 DRC rows |
| `data/processed/DRC_numerical_data_daily_metadata.json` | anchor provenance: the GitHub mirror (`INRB-UMIE/BDBV2026-Data`) runs to **2026-12-05 at 12 758 / 6 332** on both the cases and the deaths file, so mirror and series agree at the anchor | — |
| `data/spread-summaries/spread_summary.json` | per-SitRep **national daily line** for N°200–N°205 (data days 2026-11-30 → 2026-12-05) and for N°193–N°199 (the previous, complete week): new confirmations, community post-mortem deaths, intra-treatment-centre deaths, stated day total, samples analysed and positives, stated cumulative totals, affected health zones and areas; `report_history` (publication lag, 74 INSP data days since 2026-09-20) | INSP to **2026-12-05** |
| `data/context-summaries/context_summary.json` | the explicit laboratory-pending counts, laboratory-functionality counts, the national contact-follow-up series and its collapsing denominator, the alert-table provincial coverage, the investigation→isolation cascade, the post-mortem-positivity series, the Tshopo sampling collapse, the security and stoppage items | to **2026-12-05** |
| `data/npi-summaries/npi_summary.json` | national samples analysed and positives for every cohort data day and the provincial received/analysed split; safe-burial alerts, burials carried out, bodies swabbed, swab failures and burials **postponed** for Ituri, North Kivu and Tshopo on every cohort day, and the same for the two previous weeks so the queue is read like-for-like; the national alert table | to 2026-12-05 |
| `data/pharma-summaries/pharma_summary.json` | **only** the publication convention in INSP's own words — *"INSP reported for D (reported D+1)"* — present on all six cohort data days, which fixes the publication-based cut (§2.3). Nothing else in this file is read or used | to 2026-12-05 |
| `data/web_research/flexible_summary.json` | the delay anchors (Ebengo *et al.*; the pooled EVD onset-to-death estimate; Nyman's data-date-to-public-availability median); the **epiforecasts BVDOutbreakSize development build retrieved 2026-12-08** (data as of 4 December, page last updated 8 December); the **Preprints.org entry–exit-ratio preprint of 3 December 2026** with its lengthening outcome-recording lag; the Research Square preprint on surveillance under epidemic load | to 2026-12-08 |
| `data/web_research/other_findings_summary.json` | the incompatible national tolls of early December (three of which reproduce the series to the unit at known data days); the contact-tracing denominator dispute; the 5–6 December killing of two response drivers and the WHO Director-General's own 6 December account of displacement, evacuations and disrupted burials; the still-pending data standardisation | to 2026-12-08 |
| `data/web_research/{acceptance,effectiveness}_summary.json`, `screened_sources.json`, `flexible_screened_sources.json` | screened; no further reporting-delay content | to 2026-12-08 |
| `data/raw/bdbv2026_mobility_data/` + `data/processed/README_bdbv2026_mobility_data.md` | manifest `checked_at` **2026-07-27T00:18:32Z**, unchanged; the newest component predates the cohort Monday by **18.0 weeks** | — |
| `forecasts/future_underreporting/2026-12-01_full.csv`, `2026-11-24_full.csv` and the matching reasoning and code files | the previous vintages, used as a **prior** and as an **ex-post test** (§8), not copied. **No `prior_forecasts/` mount is present** (checked `prior_forecasts`, `<repo>/prior_forecasts`, `/home/user/prior_forecasts`, `/prior_forecasts` — all absent), so the in-repo copies were used | — |

**Revision check — nothing has been restated.** The processed series is monotone non-decreasing in
both metrics throughout, no row carries one metric only, and **every data day the 2026-12-01
vintage quoted is unchanged**: 2026-11-22 = 11 886 / 5 832, 2026-11-24 = 12 021 / 5 904,
2026-11-28 = 12 318 / 6 056, 2026-11-29 = 12 366 / 6 082 (that vintage's anchor),
2026-11-20 = 11 762 / 5 775, 2026-10-31 = 10 467 / 5 103, and the 2026-10-30 death cell still
carries the **pre-harmonisation** 5 058 (`frame.revision_check`, re-asserted independently in the
check script from the raw CSV).

**Mobility note.** The mirror carries **no cohort-week reporting signal** and contributes nothing
quantitative; it is 18 weeks stale. Its only bearing is structural: the corridors it maps are the
same peripheral areas (Bas-Uélé, Nord-/Sud-Ubangi, Tshopo) where INSP reports the weakest upward
data flow — a qualitative argument for a fat right tail, not a model input.

**Safety boundary.** Only population-level surveillance and reporting-delay statistics were taken
from any source. The pharma summary, which is largely clinical, was read **only** for the
publication-date wording. Where any source also contains laboratory-method, diagnostic, clinical or
other operational-protocol material, those portions were not read, extracted, summarised or used,
and nothing in this note or in the code depends on them.

### 1.2 Web — methods, delay anchors and forecast context (no current-outbreak counts taken from here)

- **epiforecasts, *BVDOutbreakSize*** — <https://epiforecasts.io/BVDOutbreakSize/dev/estimates/summary>
  (in-repo record of the **development** build retrieved **2026-12-08**: data as of **4 December
  2026**, page last updated **8 December 2026**; the stable build was unchanged, still carrying data
  to 24 November). It publishes **no numerical reporting-delay distribution, no nowcast of
  incomplete recent weeks and no backfill or right-truncation estimate.** Its latest growth-rate
  posterior (**−0.002 to +0.009 per day** at 30 %, −0.019 to +0.031 at 90 %) is one of the two
  anchors for the occurrence tilt (§5.4 item 3); it has moved **up** from last week's −0.006 to
  +0.003. Its stated **12 668** laboratory-confirmed cases at a 4 December cut-off reproduces this
  repository's series at data day 2026-12-04 **exactly**. The joint fit passes with warnings (worst
  R-hat 1.02, lowest bulk ESS 58, no divergences) but the exports fit is poor (R-hat 1.75, bulk ESS
  6) and the isolation and deaths fits show divergences, so the page is treated as provisional.
- **"Entry-Exit Ratio and Reproduction Number: What Stock-Flow Indicators of an Infectious
  Population can and Cannot Tell Outbreak Responders"**, J. G. L. Verheyden, Preprints.org, posted
  **3 December 2026** (single author, not peer reviewed), DOI
  <https://doi.org/10.20944/preprints202612.0389.v1> (held in-repo in `flexible_summary.json`,
  accessed 2026-12-08). **New citation this vintage, and the only new quantified statement about
  this outbreak's own reporting lags.** Applying its indicator to DRC national surveillance, it
  finds **the lag between case confirmation and recorded outcome lengthened from about 20 days to
  about 41 days between August and mid-November 2026**. That is a *different* delay from the one
  modelled here (confirmation → outcome, not onset → confirmation), so it is **not** used to set any
  routine-delay parameter; it is used as direct evidence that this system's **administrative**
  closure of records is getting slower, which is why `q_deaths` is trimmed only 0.004 and
  `H_deaths` keeps 0.37 of its mass beyond +4 (§5.4 items 12 and 14).
- **A targeted search for an independent nowcast, backfill or right-truncation analysis of this
  outbreak returned none again** (WebSearch, **2026-12-08**: "Bundibugyo Ebola 2026 DRC nowcast
  reporting delay right-truncation backfill estimate epidemiological week completeness") — the
  **eighth consecutive** vintage. The results were WHO AFRO weekly external situation reports, WHO
  Disease Outbreak News, ECDC event pages, UKHSA "Outbreaks under monitoring" and a CDC MMWR note;
  none supplies a delay distribution. Three qualitative points are corroborative and are used as
  such only: ECDC states that DRC's confirmed case and death figures are **under continuous review
  and harmonisation** (support for the batch channel `q`); WHO plots confirmed cases and deaths **by
  date of notification**, i.e. by report date rather than onset (support for §3.3); and WHO notes
  that cases identified in newly reporting health zones **may reflect previously undetected
  transmission rather than recent introduction** (support for the batch channel's timing).
  Representative URLs:
  <https://www.ecdc.europa.eu/en/public-health-events/2026-EIP-00026>,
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
- **NEJM correspondence, *Clinical Characteristics of Patients Infected with Bundibugyo Virus, DRC
  2026*** — <https://www.nejm.org/doi/full/10.1056/NEJMc2608070> (verified at the 2026-10-06
  vintage from the indexed abstract text; the full text returns HTTP 403; carried forward). Among
  **129** patients with both dates recorded, **symptom onset to sample collection** had **mean
  7.4 d (95 % CrI 5.3–13.5)** and **median 4.8 d (95 % CrI 3.5–7.8)**. Only this population-level
  interval is used; no clinical content from that source enters anywhere.
- **Nash RK, Bhatia S, Morgenstern C, et al.** *Ebola virus disease mathematical models and
  epidemiological parameters: a systematic review.* Lancet Infect Dis, 7 August 2024
  (PROSPERO CRD42023393345; held in-repo in `flexible_summary.json`). Random-effect pooled
  **symptom-onset-to-death 9.3 d (95 % CI 8.5–10.1)** — the biological anchor for
  `onset_to_death_median`, with the authors' caveat that most included studies concern *Zaire*
  ebolavirus.
- **Nyman R.** *Nowcasting outbreak case and death counts from open-source reporting: a validation
  on the 2026 Ebola (Bundibugyo) outbreak in the DRC.* medRxiv, 8 September 2026 (held in-repo in
  `flexible_summary.json`). Estimates that the compiled official figure becomes public a **median of
  two days** after its data date — slower than INSP's own 1-day lag, so a cross-check that
  `cut_0 = 5` is, if anything, generous (§2.3). This vintage supplies three further illustrations
  from the news record (§3.11).
- **WHO Member State information session deck, 20 October 2026** —
  <https://apps.who.int/gb/MSPI/pdf_files/2026/10/Item1_20-10.pdf> (fetched and text-extracted at
  the 2026-12-01 vintage; carried forward). Its surveillance-timeliness slide is titled, in full,
  **"No improvement in delay between symptom onset and notification"** — a dated, population-level
  statement that the onset→notification delay was not shortening as of epi week 42. Used in §5.4 as
  the reason the onset→specimen *anchors* are held fixed and the week's movement is carried by the
  regime factor and the composition shares.
- **"Working harder, losing ground: surveillance under epidemic load in the first three months of
  the 2026 Bundibugyo outbreak in the DR Congo"**, Research Square preprint, posted 10 November 2026
  (not peer reviewed), DOI <https://doi.org/10.21203/rs.3.rs-11498099/v1> (held in-repo in
  `flexible_summary.json`). **Sixteen multi-day reporting intervals contained 42 % of cumulative
  reported case growth**; laboratory throughput IRR **1.56 per 30 days**; alert-investigation
  coverage falling (OR 0.50, 0.34–0.73). Independent, quantified support for treating the published
  series as a **report-date** series and for the batch channel `q` (§5.2).
- **Akhmetzhanov AR, Lee H, Jung S, et al.** *Analyzing and forecasting the Ebola incidence in North
  Kivu, DRC, 2018–19 in real time.* Epidemics 2019;27:123–131, DOI 10.1016/j.epidem.2019.05.002.
  Mean reporting delay **11.6 d (95 % CI 11.3–11.9)** — the slow external anchor.
- **Tariq A, Roosa K, Mizumoto K, Chowell G.** *Assessing reporting delays and the effective
  reproduction number: the Ebola epidemic in DRC, May 2018–January 2019.* Epidemics
  2019;26:128–133, DOI 10.1016/j.epidem.2019.01.003. Mean reporting delay falling to **1.7 weeks ≈
  11.9 d**. Plausibility context, not a model parameter.
- **Method references.** McGough SF, Johansson MA, Lipsitch M, Menzies NA, *Nowcasting by Bayesian
  Smoothing*, PLOS Comput Biol 2020;16(4):e1007735,
  <https://doi.org/10.1371/journal.pcbi.1007735> (occurrence-intensity × delay-PMF decomposition).
  Höhle M, an der Heiden M, *Bayesian nowcasting during the STEC O104:H4 outbreak*, Biometrics
  2014;70(4):993–1002, <https://doi.org/10.1111/biom.12194> (treating `p_k` as a right-truncated
  delay CDF rather than an empirical completion ratio). van de Kassteele J, Eilers PHC, Wallinga J,
  *Nowcasting … constrained P-spline smoothing*, Epidemiology 2019;30(5):737–745,
  <https://doi.org/10.1097/EDE.0000000000001050> (unimodal-in-delay, near-zero-at-a-maximum-delay
  shape constraints — satisfied by construction by the lognormal components). Park SW,
  Akhmetzhanov AR, Charniga K, et al., *Best practices for estimating and reporting epidemiological
  delay distributions*, <https://arxiv.org/pdf/2405.08841> (the +0.5-day double-interval-censoring
  continuity correction; the rule that the growth tilt applies to the occurrence-day weights only).
  All accessed 2026-12-08 or earlier in this pipeline.

**No remembered or invented delay distribution is used.** Every delay parameter in §5 is either
computed from an in-repo file or pinned to a citation above, and each is a named entry of `PARAMS`
in the model script carrying its own justification string **and its 2026-12-01 value**.

### 1.3 Scripts written for this vintage

| Script | What it does | Output |
|---|---|---|
| `reasoning/code/2026-12-08_late-reporting-frame.py` | reads the six in-repo files above and writes every observed quantity used here; 19 loud assertions | `…-frame.json` |
| `reasoning/code/2026-12-08_late-reporting-model.py` | 400 000-draw Monte Carlo, seed 20261208; **writes the deliverable CSV** | `forecasts/future_underreporting/2026-12-08_full.csv`, `…-diagnostics.json` |
| `reasoning/code/2026-12-08_late-reporting-handcheck.py` | reproduces all twenty `p_k` by a different numerical route (log-linear interpolation of the tabulated marginal CDF) | `…-handcheck.json` |
| `reasoning/code/2026-12-08_late-reporting-sensitivity.py` | 41 scenarios × 120 000 draws, including the `ALL_as_prev` architecture check | `…-sensitivity.json` |
| `reasoning/code/2026-12-08_late-reporting-implied-counts.py` | §7 context counts and the burial-queue cross-check | `…-implied-counts.json` |
| `reasoning/code/2026-12-08_late-reporting-check.py` | **1 938** independent checks: re-derives the frame from the raw CSV, validates the CSV schema/ranges/ordering/identities, re-runs the model's per-draw coherence proof on fresh draws, re-checks the NumPy replacements for SciPy against closed forms | `PASSED (0 failures)` |

Run order: frame → model → handcheck → sensitivity → implied-counts → check.
NumPy 2.5.3; **SciPy is absent on this image**, so the normal CDF (Hart/West) and the regularised
lower incomplete gamma (Numerical-Recipes series / continued fraction) are implemented in the model
script and checked against closed-form values in the check script.

---

## 2. Frame

### 2.1 Country

**DRC only.** `spread_summary.json` country record: status `active`, most recent confirmed case
date advancing daily to **2026-12-05**; **69** of 178 health zones across **eight** provinces
affected and **249** of 3 104 health areas, both stated unchanged on every one of the six published
cohort days. Other countries enter only through the separate spillover forecast.

### 2.2 Week and anchor

`current_week_ending` is the latest Sunday on or before `forecast_date`: **2026-12-06** (recomputed
independently in the check script and asserted to be a Sunday and to fall in ISO week 49). The
cohort is therefore **Mon 2026-11-30 → Sun 2026-12-06**, ISO week **2026-W49**.

`anchor_date` is the latest date on or before the cutoff on which the series reports either
cumulative metric: **2026-12-05**, carrying **12 758 / 6 332** (SitRep **N°205**). Both are
reproduced from the processed CSV by the frame builder and, independently, by the check script, and
the GitHub mirror recorded in the metadata JSON carries the same pair at the same date.

**The cohort week is INCOMPLETE: six of seven data days are observed.** SitReps N°200–N°205 cover
Mon 2026-11-30 → Sat 2026-12-05. The cohort **Sunday 2026-12-06** has no series row and no SitRep
in the corpus. This reverses last week's unique situation (a complete cohort week) and returns the
note to the regime of the seventeen vintages before it, with one important difference described
next.

### 2.3 Cut convention — **`cut_0 = 5`, and this week it is observed, not assumed**

```
cut_k = 5 + 7k  days after Monday 2026-11-30
cut_0 =  5  ->  data day Sat 2026-12-05, published Sun 2026-12-06 = current_week_ending
cut_1 = 12  ->  data day Sat 2026-12-12, published Sun 2026-12-13
cut_2 = 19  ->  data day Sat 2026-12-19, published Sun 2026-12-20
cut_3 = 26  ->  data day Sat 2026-12-26, published Sun 2026-12-27
cut_4 = 33  ->  data day Sat 2027-01-02, published Sun 2027-01-03
```

so `p_k` is exactly "everything published up to and including `horizon_week_ending`", and
`horizon_week_ending` at +k equals `current_week_ending + 7k` = **2026-12-13 / 12-20 / 12-27 /
2027-01-03**, matching the four Sundays in the run parameters exactly.

**Three repository facts pin the publication cut, and all three are observed:**

1. **The lag is one day.** INSP publishes the SitRep for data day *D* on *D+1* on **73 of the 74**
   data days from 2026-09-20 to 2026-12-05, the single exception being data day Sunday 2026-10-11,
   published Tuesday 2026-10-13 (`frame.insp_publication_lag`). So the last data day whose report is
   published on or before Sunday 2026-12-06 is **Saturday 2026-12-05**, day **5**.
2. **INSP says so in words, on every cohort day.** The pharma summary carries the formula
   *"INSP reported for D (reported D+1)"* for all six cohort data days
   (`frame.publication_convention_pharma`, six rows, every `lag_days` = 1).
3. **The repository's own corpus boundary IS the cut.** The last INSP report ingested anywhere in
   this repository is the one **published 2026-12-06** for data day 2026-12-05
   (`frame.insp_publication_lag.corpus_boundary_equals_week_end` = true). The corpus therefore
   contains exactly "everything published up to and including `current_week_ending`" — which is the
   definition `p_0` uses.

**The cut data day is also exactly `anchor_date`.** Nothing about the cut has to be assumed, which
is the opposite of the 2026-11-24 vintage (which had to assume its cut data day existed) and
stronger than the 2026-12-01 vintage (where the cut was observed but was *not* the anchor).

**Why the data-day reading keeps only 0.15 of the weight.** The alternative reading — "the national
totals the series states **as of** the week end", i.e. the row labelled 2026-12-06, day 6 — is
**not observable this vintage**: the series has no such row
(`frame.insp_publication_lag.dataday_reading_row_observed` = false). The 2026-12-01 vintage put
**0.25** on that reading explicitly *because* it was, that week, directly observed. On its own
stated logic the weight falls when the observation does, so it is cut to **0.15**. It is not taken
to zero because the question is a definition rather than a fact, the Sunday row certainly exists at
INSP, and the task's anchor definition is framed on data days.

| reading | cases `unreported_this_week` | deaths |
|---|---|---|
| `cut0_5_pure` (publication) — *directly comparable with every earlier vintage* | **0.906** | **0.627** |
| **base (mixture, 0.85 × 5 + 0.15 × 6)** | **0.901** | **0.616** |
| `cut0_plus1_prob_as_prev` (last week's 0.25) | 0.896 | 0.608 |
| `cut0_6_pure` (data-day) | 0.861 | 0.536 |

**A structural floor on the headline.** At `cut_0 = 5` the cohort Sunday has **−0.5 days** of delay
available, so its occurrences cannot be reported at horizon 0 under *any* delay shape. With this
week's occurrence weights that alone bounds `unreported_this_week ≥ 0.1441` on the 0.85 of draws
that use `cut_0 = 5` (`_handcheck.json → structural_floor_on_unreported_this_week`; asserted in the
check script). At `cut_0 = 6` no occurrence day is excluded and the floor is zero. The rest of the
headline is the delay distribution.

### 2.4 Horizons

| horizon | horizon_week_ending | cut data day | published | days from anchor | meaning |
|---|---|---|---|---|---|
| 0 | 2026-12-06 | 2026-12-05 | 2026-12-06 | 0 (**the anchor itself**) | already in the national totals as of the week's end |
| +1 | 2026-12-13 | 2026-12-12 | 2026-12-13 | 7 | late reports arriving in week 50 |
| +2 | 2026-12-20 | 2026-12-19 | 2026-12-20 | 14 | late reports arriving in week 51 |
| +3 | 2026-12-27 | 2026-12-26 | 2026-12-27 | 21 | late reports arriving in week 52 |
| +4 | 2027-01-03 | 2027-01-02 | 2027-01-03 | 28 | late reports arriving in week 53 |

---

## 3. Evidence

All numbers in this section are produced by the frame builder into
`2026-12-08_late-reporting-frame.json`, from in-repo files only.

### 3.1 Daily reconstruction of the cohort week (SitReps N°200–N°205) — six of seven days

| data day | SitRep | new cases | community PM deaths | intra-CTE deaths | day deaths | series Δdeaths | samples analysed | positives | positivity |
|---|---|---|---|---|---|---|---|---|---|
| Mon 2026-11-30 | 200 | 60 | 26 | 14 | 40 | 40 | 514 | 60 | 12.4 % |
| Tue 2026-12-01 | 201 | 58 | 25 | 15 | 40 | 40 | 543 | 58 | 10.7 % |
| Wed 2026-12-02 | 202 | 66 | 27 | 20 | 47 | 47 | 567 | 66 | 11.6 % |
| Thu 2026-12-03 | 203 | 67 | 30 | 19 | 49 | 49 | 491 | 67 | 13.6 % |
| Fri 2026-12-04 | 204 | 51 | 20 | 11 | 31 | 31 | 631 | 51 | 8.1 % |
| **Sat 2026-12-05 (the cut)** | **205** | **90** | **30** | **13** | **43** | **43** | **443** | **90** | **20.3 %** |
| **Total (Mon–Sat)** | | **392** | **158** | **92** | **250** | **250** | **3 189** | **392** | **12.29 %** |
| *Sun 2026-12-06* | *—* | *not published in the corpus* | | | | | | | |

The community / intra-treatment-centre split **closes exactly** against INSP's own stated day total
on **6 of 6** cohort days, and that stated day total equals the series increment on **6 of 6**
(`frame.death_split_check`).

### 3.2 There is a corpus shortfall this week, but it does not touch the cut

Six of seven cohort data days are present in the series **and** in the SitRep record, each published
at a one-day lag. Missing are data day **2026-12-06** (the cohort Sunday, published 2026-12-07) and
data day **2026-12-07** (published 2026-12-08) — both published before the information cutoff and
neither ingested (`frame.insp_publication_lag.published_reports_not_yet_ingested_at_cutoff`).
Consequences: (a) `p_0` at `cut_0 = 5` is **unaffected**, because the cut data day is 2026-12-05 and
it is present; (b) every composition, testing and growth reading is a six-day window, so the
partial-window correction of §3.9 has to be estimated again; (c) the data-day cut reading becomes
unobservable, which is why §2.3 cuts its weight. This is charged **+0.002** on the regime scorecard
(§5.4 item 5f).

### 3.3 The case series is still a **laboratory-result-date** series — the identity is clean 6/6

On **all six** cohort data days the rise in the national cumulative confirmed total equals that day's
published national positives **exactly**: 60, 58, 66, 67, 51, 90 (`frame.lab_identity_check`). The
cumulative totals INSP states in its own narrative reconcile to the series with a gap of **zero** on
all six days (`frame.cum_stated_vs_series`). So the case series is indexed by laboratory **result
date**, there is no national aggregation lag to price separately, and the whole case-side delay is
onset → specimen → result.

### 3.4 Magnitude of right-truncation

At `cut_0 = 5` the seven occurrence days have `5.5, 4.5, 3.5, 2.5, 1.5, 0.5, −0.5` days of delay
available; at `cut_0 = 6`, `6.5 … 0.5`. Against the model's marginal case delay CDF (median
**8.42 d**), even the cohort **Monday** has only **31.4 %** of its eventual confirmations in by the
cut, the Friday **2.6 %**, the Saturday **0.09 %**, and the Sunday none. That is why the case
headline is near 0.90 whatever else moves: the arithmetic is driven by a delay whose median is
longer than the window. On the death side the same days carry `0.768, 0.723, 0.664, 0.580, 0.448,
0.161, 0` — far more of a death cohort is caught inside its own week, which is the whole reason the
two metrics differ.

### 3.5 Is the week faster or slower on the laboratory side? — **flat throughput at a falling yield**

Matched Mon–Sat windows, because the cohort week has six observed days
(`frame.testing.matched_mon_sat_change`):

| | samples | positives | samples/day | pooled positivity |
|---|---|---|---|---|
| W48 Mon–Sat (23–28 Nov) | 3 250 | 432 | 541.7 | 13.29 % |
| **W49 Mon–Sat (30 Nov–5 Dec, cohort)** | **3 189** | **392** | **531.5** | **12.29 %** |
| change | | | **−1.88 %** | **−1.00 pt** |

(For reference, complete W48 — all seven days parsed — was 3 669 samples, 524.1/day, 13.08 %. The
frame's W47 testing line parses only three of seven days, so **no W47 testing figure is used or
quoted here**; the comparison above is the fully parsed one, 6/6 days against 6/6 days.) Flat
throughput at a *falling* yield is more screening per confirmation — the
reverse of last week's fewer-samples-higher-yield reading, which drew a +0.009 charge. The same two
cautions apply and keep the credit small: INSP states the national sample totals cover **only the
laboratories that transmitted their data**, and confirmed cases **fell** (392 against 432), so part
of the positivity fall is a changing case mix rather than a faster laboratory. Within the week the
daily sample count runs 514, 543, 567, 491, 631, 443, and the **5 December** day is the outlier in
the other direction: 90 confirmations on only 443 samples (20.3 % positivity, with Ituri alone at
26.9 % on new samples).

### 3.6 Direct measurement of specimen-side right-truncation — **clear at the cut, with a mid-week bulge**

These are the **only** direct measurements of specimen-side right-truncation in the repository
(`frame.lab_pending_counts`):

| data day | province | received | analysed | still pending at end of day |
|---|---|---|---|---|
| 23 Nov | Ituri / North Kivu | 244 / 240 | 244 / 237 | 0 / 3 (1.3 %) |
| 24 Nov | Ituri / North Kivu | 211 / 251 | 211 / 241 | 0 / 10 (4.0 %) |
| **27 Nov (last week's cut)** | **Ituri** | **231** | **166** | **65 (28.1 %)** |
| 1 Dec | Ituri / North Kivu | 221 / 273 | 221 / 271 | 0 / 2 (0.7 %) |
| **2 Dec** | **North Kivu** | **274** | **188** | **86 (31.4 %)** |
| **3 Dec** | **North Kivu** | **291** | **189** | **102 (35.1 %)** |
| 4 Dec | Ituri / North Kivu | 217 / 269 | 217 / 263 | 0 / 6 (2.2 %) |
| **5 Dec (the cut)** | **Ituri / North Kivu** | **253 / 294** | **253 / 291** | **0 / 3 (1.0 %)** |

Two readings, pulling opposite ways. **At the cut** both provinces are essentially clear — the state
that matters for `p_0`, and a complete reversal of last week's epicentre reading. **Mid-week**,
however, North Kivu — now notifying about half of the day's confirmations — spent two of six days
with roughly a third of its received samples unanalysed, a bulge that has no precedent in this
record. The regime charge is therefore **−0.009**, not the full **−0.013** reversal (§5.4 item 5b).
The laboratory *network* is unchanged or marginally better: no Ituri laboratory was suspended (last
week's Nizi and Lita outage proved transient), a project for three further Ituri laboratories
(Fataki, Bambu-Mine, Mangala) is recorded for 1 December and a GeneXpert instrument reached
Nord-Ubangi on 3 December and was installed at Yakoma on 4 December — but Nord-Ubangi's confirmation
capacity still depends on a pending supply of kits and reagents, and **Haut-Uélé remained at three
of 13 laboratories (23 %)** on 3 December as it has for weeks.

### 3.7 Delay-shape evidence on the death channel — **Ituri's queue collapsed, North Kivu's grew**

**(a) Little's law on the postponed-burial queue.** The measure is end-of-day postponed alerts over
bodies swabbed, built with one identical rule on every week (`frame.burial_queue`).

| province | week | qualifying days | postponed | swabbed | mean of ratios (d) | ratio of sums (d) |
|---|---|---|---|---|---|---|
| **Ituri** | W47 | 5 (16, 17, 19, 20, 21 Nov) | 81 | 223 | 0.790 | 0.363 |
| | W48 | 4 (25, 26, 27, 28 Nov) | 70 | 87 | **1.746** | **0.805** |
| | **W49** | **3 (30 Nov 14/65, 2 Dec 7/71, 5 Dec 12/48)** | **33** | **184** | **0.188** | **0.179** |
| **North Kivu** | W47 | 3 (16, 17, 22 Nov) | 62 | 185 | 0.345 | 0.335 |
| | W48 | 0 strict (one carried-in reading, 28/79 on 27 Nov) | — | — | — | (0.354) |
| | **W49** | **1 strict + 1 manual (2 Dec 65/75, 5 Dec 87/78)** | **152** | **153** | **0.991** | **0.993** |

Ituri's queue fell by **78 %** on the pooled reading and **89 %** on the mean of ratios — both agree
in direction, as they did last week in the other direction. (One wording caveat, carried unchanged
from the previous vintage so that the W48 figure stays exactly comparable: Ituri's 25 November entry
is "74 alerts received *including 28 postponements*", a carried-**in** count rather than an
end-of-day one. It is kept because the 2026-12-01 vintage used it; dropping it would make this
week's improvement look larger, not smaller.) But North Kivu's queue is now **deep and growing** —
against a W47 reading of only 0.335 d: 65 alerts postponed on 2 December, **87 postponed at the end
of the cut day with 86 carried into it**. Three defensible like-for-like readings of the week-over-week change therefore
exist (`frame.burial_queue_summary`):

| reading | W48 | W49 | change |
|---|---|---|---|
| (i) Ituri-only, exactly the 2026-12-01 measure | 0.805 d | 0.179 d | **−0.625 d** |
| (ii) two-province W49 against Ituri-only W48 | 0.805 d | 0.549 d | **−0.256 d** |
| (iii) two-province on both weeks (adds North Kivu's 27 Nov 28/79) | 0.590 d | 0.549 d | **−0.041 d** |

They span a factor of fifteen. The **median, −0.256 d**, is what is applied (§5.4 item 9): taking
reading (i) at face value would be wrong this week precisely because North Kivu, which now notifies
about half the confirmations, went the other way. Two of North Kivu's four queue numbers are read
off INSP's own arithmetic rather than stated as such (the 5 December swab count = 80 burials − 2
stated swab failures); both are recorded explicitly in
`frame.burial_queue_summary.manual_readings` with the wording they rest on, and the strict-parser
variant of the measure is published alongside.

**(b) Swab throughput, Ituri + North Kivu, matched Mon–Sat.**

| | daily values (Ituri + North Kivu, as parsed) | mean |
|---|---|---|
| W48 (23–28 Nov) | 42, 77, 10, 17, 84, 56 | **47.7** |
| **W49 (30 Nov–5 Dec)** | **134, 58, 146, 11, 123, 48** | **86.7** |
| change | | **+81.8 %** |

(The parser counts only swab figures a province states as such on the day; Ituri's "14 bodies to be
secured and swabbed" of 1 December and North Kivu's inferred 78 of 5 December are therefore **not**
in these totals, which makes the +81.8 % an understatement rather than an overstatement.)

The physical post-mortem route nearly doubled its throughput. This is the single strongest piece of
evidence that the death channel got faster, and it is why `H_deaths` moves 0.02 out of >+4 into +1.

**(c) Deaths that can only be attributed retrospectively.** Tshopo recorded **12 safe-burial alerts
on 4 December with no intervention and no swabbing at all**, every case carried over, attributed to
a scarcity of trained mortuary staff, absent incinerators and a need to motivate teams; it recovered
only partly on 5 December (two burials, two swabs, 13 death alerts). On 5 December a Haut-Uélé body
notified at the Aero Matari point of control could not be reached because security services refused
the response team access. On 3 December seven bodies were intercepted at Ituri points of control,
some linked to presumed armed-group attacks, and transferred without immediate swabbing. These are
the deaths that enter, if at all, by administrative reconciliation, and they are priced in
`q_deaths`.

### 3.8 Backlog-dump screen — **no flag in either metric**

The screen takes every 1-day case / death increment since 2026-08-01 and flags any cohort-week value
outside mean ± 2 sd (`frame.backlog_dump_screen`). Cases: mean + 2 sd = **104.67**, and the cohort's
maximum is **90** (5 December). Deaths: mean + 2 sd = **55.73**, and the cohort's maximum is **49**
(3 December). **No new or reactivated health zone** entered the cumulative table on any cohort day —
INSP states "no new health zone was affected" on each of 30 November – 5 December and the national
count stands unchanged at **69 of 178** zones and **249 of 3 104** areas on all six days
(`frame.health_zone_events`).

The 5 December value of 90 deserves a word, since it is the week's largest single-day rise (+76.5 %
on the previous day, by INSP's own statement) and arrives **on the cut day**. It is not a dump by
this screen, and it is not accompanied by a new zone. It is, however, consistent with a one-day
clearance: North Kivu's mid-week pending bulge (86 and 102 samples) had gone by 4–5 December, and
Ituri returned 26.9 % positivity on new samples that day. If any of that is within-week backlog
clearance, the week's *own* in-week reporting is slightly better than the delay model credits, which
pushes `unreported_this_week` a little high rather than low.

### 3.9 Composition of the cohort week — **the post-mortem share jumped**

| week | cases | community PM deaths | `w_pm` | day-total deaths | intra-CTE deaths | `w_cte` |
|---|---|---|---|---|---|---|
| W45 complete | 384 | 119 | 0.3099 | 190 | 71 | 0.3737 |
| W46 complete | 442 | 142 | 0.3213 | 239 | 97 | 0.4059 |
| W47 complete | 454 | 158 | 0.3480 | 241 | 83 | 0.3444 |
| W48 complete | 480 | 157 | 0.3271 | 250 | 93 | 0.3720 |
| *W48 Mon–Sat* | *432* | *143* | *0.3310* | *224* | *81* | *0.3616* |
| **W49 Mon–Sat (cohort, raw)** | **392** | **158** | **0.4031** | **250** | **92** | **0.3680** |

**The partial-window correction is measured, not assumed.** Complete W48 is the one week where both
windows exist, and it says a Mon–Sat window reads `w_pm` **+0.0039 too high** and `w_cte` **−0.0104
too low**. Correcting the cohort: `w_pm` = **0.3991**, `w_cte` = **0.3784**. Pooling complete W48
with the corrected cohort gives **0.3595** (872 cases) and **0.3752** (500 deaths). The parameters
are then `0.7 × pooled + 0.3 × cohort`, the same 70/30 rule the 2026-12-01 vintage used, giving
**`w_pm_mean` = 0.3714** and **`w_cte_mean` = 0.3762** (`frame.composition.derivation`; the check
script asserts both to 0.002).

**The `w_pm` jump is not one odd day.** The daily ratio runs 0.433, 0.431, 0.409, 0.448, 0.392,
0.333 — above 0.39 on five of six days, the exception being the 5 December spike day whose large
case count dilutes it. The mechanism is in the laboratory line all week: North Kivu's samples taken
from the dead returned **28–42 %** positive against **10–20 %** on new samples from the living, and
on 30 November INSP recorded 26 of the day's 40 confirmed deaths (65.0 %) as community deaths with
seven of Ituri's 81 admissions already in an advanced phase. Africa CDC's statement that **only
11 % of newly detected cases come from people already on contact lists** (3 December briefing,
relayed 6 December) says the same thing from the other end: nearly nine confirmations in ten are
found outside the traced population, which is the slow route.

**Cross-check and disagreement.** North Kivu's own 5 December breakdown splits its deaths three
ways — community **35 (39.8 %)**, health-care establishments **41 (46.6 %)**, treatment centres
**11 (12.5 %)** — a reminder that the national two-way split hides an intermediate channel, and one
reason `w_cte_conc` is not tightened. WHO's week-45 split (149/79, `w_cte` = 0.3465) still disagrees
with INSP's 0.3737; WHO's week-46 split reproduces INSP's 0.4059 exactly. **Noted, not resolved.**

### 3.10 The reporting environment — alerts, contacts, security

- **Alert table — better.** Seven provinces transmitted alert data on each of **1–5 December**
  (six on 30 November, with Sud-Ubangi's row carrying no alert and South Kivu absent), against a
  cohort week in which North Kivu was off the table entirely on one day. Alert volume ran
  **5 323, 5 347, 5 728, 4 487, 5 651, 4 625** a day against 2 380–3 492 a week earlier
  (`frame.alert_table`).
- **Isolation cascade — worse.** The share of investigated suspects transferred to a transit or
  treatment centre ran **51.5, 52.7, 49.3, 50.8, 46.6, 45.3 %** across the six cohort days, a
  falling line ending below last week's 50.2 %. Bas-Uélé transferred **none** of its investigated
  suspects on any of those days, and Tshopo carried a validated alert from 3 December into 4 December
  untransferred "because of the delay of the investigation team".
- **Contact follow-up — the rate rose on a collapsing base.** The national rate ran **81.3, 81.2,
  80.3, 82.6, 82.4, 81.0 %**, a cohort mean of **81.5 %** against **79.1 %** the previous week — but
  the denominator fell **28 % in four days**, from **39 496** contacts under follow-up on 1 December
  to **28 319** on 5 December, concentrated in Ituri (17 568 → 6 756, **−62 %**, its rate rising
  from 84.4 % to 93.3 % as it shrank) and Nord-Ubangi (47 → zero), with Sud-Ubangi's and Bas-Uélé's
  indicators carried as "not available" on every day (`frame.contact_followup_series`). Africa CDC
  puts the wider denominator at roughly **750 000** expected contacts against about **200 000**
  identified (**27 %**).
- **Security and stoppage — materially worse, and now explicitly about the reporting functions.**
  The WHO Director-General's post of **6 December 2026**, read in full in the repository's web
  record, states that fighting is disrupting the response in Ituri, Haut-Uélé and North Kivu; that
  fresh clashes displaced **74 000** people in North Kivu and **40 000** in Ituri; that **contact
  tracing, patient care, decontamination and safe burials** are being disrupted; and that WHO
  evacuated or moved **31 staff cut off from seven Ituri health zones**, with further evacuations at
  Wamba and Uvira. **Two drivers transporting response supplies were killed on the night of
  5–6 December** — at the cut. INSP adds that an armed incursion on **1 December** emptied the
  Mambunga and Vube health areas of the Rungu health zone (Haut-Uélé), the response searching for
  where its community relays and listed contacts had gone; that on **5 December** a response team
  was refused access by security services to the military camp at the Aero Matari point of control
  (Isiro) where a body had been notified, so that alert could be neither investigated nor sampled;
  and that the Iga-Barrière and Avakubi points of control remain closed for insecurity.

### 3.11 Independent cross-checks on the series — and three more illustrations of the publication lag

- **The Spokesman-Review carrying Bloomberg (7 December 2026)** reports **12 668 confirmed
  infections and 6 289 deaths** across 69 health zones in eight provinces, "from the situation
  report published on the Saturday". That pair is the series' **data day 4 December** exactly.
- **ABC News (7 December 2026)** gives **12 617 confirmed cases and 6 258 deaths** "as of
  3 December". That pair is the series' **data day 3 December** exactly.
- **MediaCongo (4 December 2026)** gives **12 484 confirmed cases, 6 162 deaths and 3 474
  recoveries** "as of 1 December". That triple is the series' **data day 1 December** exactly,
  recoveries included.
- **epiforecasts** (development build retrieved 8 December) states **12 668** laboratory-confirmed
  cases at a **4 December** cut-off — the same pair, correctly dated.

So four independent reproductions match the series **to the unit** at three different data days. At
the same time, Radio Okapi (2 December) and CongoQuotidien (6 December) both carried **12 254 /
6 025** — the series' data day **27 November** — and Arab News carrying AFP (8 December) still cited
"more than 6 000 deaths out of 12 254 cases". The spread between the lowest and highest cumulative
death figure in simultaneous early-December coverage is **more than 260**, almost entirely stale
republication rather than disagreement. That is exactly the phenomenon Nyman (2026) measured, and it
is why the publication reading of the cut is, if anything, generous rather than conservative.

- **A disagreement with the series, noted and not resolved.** The WHO Director-General's 6 December
  post describes North Kivu as "the epicentre reporting over 95 percent of new cases". INSP's own
  provincial attribution in the same week does not support that share: on the cut day Ituri notified
  **43** of the 90 confirmations against North Kivu's 42, and across the six cohort days the two
  provinces are close to even. The statement is recorded here because it bears on which province's
  queue should dominate §3.7, and it pushes in the direction already taken (weighting North Kivu's
  worsening queue heavily rather than Ituri's improving one); no count is taken from it.
- **A pending reconciliation is still pending.** *Contagion Live* (22 November 2026), reporting US
  CDC figures as of 17 November, states that DRC **suspected** cases and deaths are "temporarily
  excluded from the official counts pending data standardisation" and that "the totals are therefore
  expected to change". **Sixteen days** later there is still no revised figure, no size and no date.
- **The Ituri harmonisation has still not been re-applied — thirty-seven days on.** SitRep N°169
  stated a national cumulative of **5 372** deaths on 29 October (+314 on Ituri's harmonised
  database) and N°170 withdrew it to **5 103** the next day. The series has run the
  pre-harmonisation path ever since, to **6 332**.
- **Reuters' satellite-cemetery analysis (23 and 29 November 2026)** is again **deliberately not
  used to size anything in this note**: it is evidence about deaths that are probably **never**
  reported, which belongs to the separate permanent under-reporting task.

---

## 4. What the permitted evidence does **not** let me assess

1. **No reporting triangle, and no onset dates at all.** The repository carries cumulative totals by
   report date only. Nothing here lets a delay distribution be *fitted*; it can only be *assembled*
   from cited components and constrained by the reconciliations in §3. **This is also why the
   horizon-0 fraction can never be scored directly** (§8.1).
2. **The onset-vs-report gap cannot be measured on current data.** The only direct measurement is
   Ebengo *et al.*'s, on onsets of 5–25 May 2026 — seven months stale, and from the outbreak's
   early, slower phase. The only current statement about its *trend* is a slide title ("No
   improvement in delay between symptom onset and notification", WHO MSPI deck, epi week 42).
3. **The cut convention cannot be settled by evidence.** The publication reading is observed on all
   three of its legs this week; the data-day reading is not observable at all. Which one answers
   "reported by `current_week_ending`" remains a definition. §2.3 argues for the publication reading
   roughly 6:1 and publishes both.
4. **The missing cohort Sunday has to be corrected for, not observed.** Every composition, testing
   and growth reading is a six-day window. The correction is measured on complete W48 (§3.9) and is
   small (−0.004 on `w_pm`, +0.010 on `w_cte`), but it is an estimate.
5. **Whether the 5 December spike is within-week backlog clearance cannot be determined.** North
   Kivu's 86 and 102 pending samples on 2–3 December do not reappear as an excess of "analysed over
   received" on 4–5 December; they simply stop being reported. If they were cleared, part of the
   week's own confirmations are catch-up and `unreported_this_week` is a little too high.
6. **No province-level or health-zone-level delay split.** The composition shares are national, and
   the evidence that Ituri and North Kivu now differ by a factor of five in burial-queue depth and
   swung by a factor of thirty in specimen carry-over within one week is carried as *dispersion*,
   not as a mixture over provinces.
7. **The batch channel's size and timing are the weakest quantities in the model.** One observed
   exercise (Ituri, +314 deaths, withdrawn, thirty-seven days silent), one dated but sizeless
   statement that a standardisation is pending, and now one quantified but *different* delay (the
   lengthening confirmation→outcome lag). `q` and `H` are priors informed by those, not estimates.
8. **How much of the displacement loss is late rather than never.** 114 000 newly displaced people,
   seven evacuated Ituri health zones and two emptied Haut-Uélé health areas certainly displace some
   detection into later weeks and remove some of it permanently. Nothing in the permitted evidence
   splits the two, so `q_cases` moves only +0.007 and the rest is left to the under-reporting task.
9. **Testing scale-up and scale-down confound the delay signal in both directions.** The published
   denominators mix new suspects with re-samples and post-mortem swabs, and cover only transmitting
   laboratories.
10. **Mobility contributes nothing.** The mirror is 18 weeks stale.

---

## 5. Model

### 5.1 Why an analytic single-week nowcast rather than a fitted triangle

Because no triangle exists (§4.1). The estimator follows the Höhle / an der Heiden formulation —
treat `p_k` as a **right-truncated delay CDF** evaluated at the cut, not as an empirical completion
ratio — with the McGough *et al.* decomposition of occurrence intensity × delay PMF, and the
van de Kassteele shape constraints (unimodal in delay, effectively zero beyond a maximum delay),
which the lognormal components satisfy by construction.

### 5.2 Estimator

Per metric and per Monte-Carlo draw (400 000 draws, seed 20261208):

```
cut_0 ~ 5 with prob 0.85, 6 with prob 0.15        (one cut sequence per draw)
p_k   = (1 - q) * E_u[ F_routine(cut_0 + 7k - u + 0.5) ]  +  q * Hcum_k

unreported_this_week    = 1 - p_0
late_report_fraction_+k = p_k - p_{k-1}
still_unreported_+k     = 1 - p_k
```

with `u = 0 (Mon 2026-11-30) … 6 (Sun 2026-12-06)`, occurrence-day weights `w_u ∝ exp(r u)`, and the
+0.5-day double-interval-censoring continuity correction of Park *et al.* The coherence identities
therefore hold **exactly on every draw** (asserted at `atol = 1e-9` inside the model); the published
numbers are **marginal quantiles** of that joint distribution.

Two channels are mixed. `F_routine` is the routine surveillance pathway. `q` is the share of the
eventually-reported cohort that reaches the national total only through DHIS2 cleaning /
provincial reconciliation — a **batch** channel with no mass at lag 0 and its own weekly timing `H`
over (+1, +2, +3, +4, >+4). The Research Square preprint's finding that sixteen multi-day reporting
intervals carried 42 % of cumulative reported case growth, ECDC's note that DRC's figures are under
continuous review and harmonisation, and WHO's note that cases in newly reporting zones may reflect
previously undetected transmission are the external evidence that such a channel is real at scale.

### 5.3 Routine delay distributions

**Cases** — a mixture of a living channel and a post-mortem channel, weighted by `w_pm` = 0.371:

- living: onset → specimen (lognormal, median anchored at **4.4 d**, log-sd 0.19, clipped to the
  NEJM 95 % CrI on the median **[3.0, 7.8]**, component sd-log U(0.72, 1.05) so the component mean
  sits near the NEJM mean of 7.4 d), convolved (Fenton–Wilkinson) with specimen → national count
  (median U(0.55, 1.80) d, sd-log U(0.55, 1.05));
- post-mortem: onset → death (median U(7.2, 9.6) d, sd-log U(0.45, 0.75) — **biological, and the one
  component NOT scaled by the regime factor**), convolved with death → post-mortem result.

**Deaths** — a mixture weighted by `w_cte` = 0.376:

- intra-treatment-centre: death → report, median U(0.35, 1.00) d — same-day to next-day, because the
  community / intra-CTE split closes against INSP's own stated day total on **6 of 6** cohort days
  and matches the series increment on all six;
- community: death → post-mortem result, median **U(2.05, 5.65) d** (centre **3.85 d**), sd-log
  **U(0.80, 1.38)** — the shared physical channel, sped up by the median queue reading (§3.7a).

All reporting-side medians are multiplied by a **system-wide timeliness regime factor**
`g ~ LogNormal(0.018, 0.155)` clipped to [0.68, 1.50] (realised median **1.018**, 90 %
0.789–1.314). The onset→death component is excluded from `g` because it is biology, not reporting.

### 5.4 The judgement calls, and what each rests on

Every entry below is a named `PARAMS` key in the model script carrying its justification string and
its 2026-12-01 value; the isolated effect of each is the corresponding `*_as_prev` scenario in §9.

| # | parameter | 12-01 → **12-08** | rests on | isolated effect (median) |
|---|---|---|---|---|
| 1 | `cut0_offset_days` | 5 → **5** | §2.3. The publication cut is observed on **all three** of its legs this week — the 1-day lag on 73 of 74 data days, INSP's own "reported D+1" wording on 6 of 6 cohort days, and the repository's corpus boundary being exactly 2026-12-06 — and the cut data day **is** `anchor_date` | — |
| 2 | **`cut0_plus1_prob`** | 0.25 → **0.15** | §2.3. The data-day reading is **unobservable** this vintage (no 2026-12-06 row), where last week it was observed; the previous vintage set 0.25 explicitly *because* it was observed, so the weight falls with the observation. **Still the largest single judgement of the vintage** | base 0.901 / 0.616 against pure-5 0.906 / 0.627 and pure-6 0.861 / 0.536 |
| 3 | `occurrence_tilt_r_mean` | +0.002 → **+0.003** | four matched report-date readings, now straddling zero: W49/W48 Mon–Sat cases **−0.01388**/day and deaths **+0.01569**/day; W48/W47 complete cases **+0.00796** and deaths **+0.00643**. Mean **+0.00405**/day. epiforecasts' latest growth-rate posterior has moved **up** to −0.002 to +0.009/day at 30 %, midpoint **+0.0035**. For once both anchors agree, at about +0.004 | cases 0.897 at the cases reading, 0.903 at the deaths reading |
| 4 | `occurrence_tilt_r_sd` | 0.024 → **unchanged** | the four readings span −0.014 to +0.016/day, the cohort's daily line swings 60, 58, 66, 67, 51, **90**, and epiforecasts' 90 % interval alone spans −0.019 to +0.031 | — |
| 5 | `regime_log_mean` | +0.054 → **+0.018** | a named **scorecard** that sums exactly to the value (asserted in the check script). **(a) testing −0.002** (−1.88 % throughput at −1.00 pt positivity, §3.5; sized as ln(541.7/531.5) = 0.019 × the laboratory step's ~15 % share of the ~8-day case delay ≈ +0.003, turned into a small credit by the positivity fall, and kept small because coverage is partial). **(b) measured specimen pending −0.009** (Ituri 65 of 231 → **0 of 253**, North Kivu 3 of 294 at the cut, §3.6 — not the full −0.013 reversal because of the 86/102 mid-week bulge). **(c) laboratory and sampling network +0.002** (no Ituri suspension and two network additions, against Haut-Uélé still 3 of 13, Nord-Ubangi without kits, and Tshopo's one-day sampling collapse). **(d) alert table and investigation +0.004** (seven provinces on 1–5 December and alert volume up ~70 %, against a transfer share falling to 45.3 % and Bas-Uélé transferring none). **(e) contact follow-up +0.005** (rate up 2.4 pt but the denominator down 28 % in four days; Africa CDC's 27 % and 11 %). **(f) publication and ingestion +0.002** (cohort Sunday absent; two published reports not ingested — §3.2). **(g) security and stoppage +0.016** (§3.10: 114 000 newly displaced, 31 staff evacuated from seven health zones, safe burials named as disrupted, two response drivers killed at the cut, an alert refused access, two health areas emptied). **Sum = +0.018** | cases 0.898 / deaths 0.613 at `regime_at_zero`; 0.905 / 0.622 at last week's +0.054 |
| 6 | `regime_log_sd` | 0.150 → **0.155** | **widened**, for the first time in several vintages, because the indicators now point in **opposite** directions (laboratory much better, security much worse) rather than the same one, and the cohort week has six of seven days | negligible on the medians; widens both tails |
| 7 | `w_pm_mean` | 0.334 → **0.371** | §3.9. Corrected cohort reading **0.3991**, pooled with complete W48 **0.3595**, 70/30 rule → **0.3714**. Robust across five of six days (0.392–0.448). The largest single mover of the case headline, and a **slower** setting | cases 0.896 at the previous value; 0.904 at the cohort reading; 0.899 at the pooled |
| 8 | `w_pm_conc` | 26 → **22** | **loosened**, undoing last week's tightening: a six-day week needing a partial-window correction again, and five weekly readings now spanning 0.3099–0.3991 rather than 0.3099–0.3480 | widens the case band slightly |
| 9 | `death_to_pm_result_median` | U(2.30,5.90) → **U(2.05,5.65)** | central anchor 4.100 → **3.850 d (−6.1 %)**, the **median of the three like-for-like queue readings** (−0.625 / −0.256 / −0.041 d; §3.7a), applied as an absolute move because that is what Little's law delivers. Corroborated by swab throughput **+81.8 %**. Taking Ituri alone would be wrong: North Kivu now notifies about half the confirmations and its queue grew | deaths 0.624 at the previous value; 0.602 at the Ituri-only reading; 0.623 at the two-province-both-weeks reading |
| 10 | `death_to_pm_result_sdlog` | U(0.80,1.38) → **unchanged** | the two provinces that carry the channel now differ by a factor of **five** in queue depth in the same week; Ituri's daily swab count ran 65, 14, 71, 11, 47, 48; Tshopo took none on one day. The level, not the spread, carries this week's news | — |
| 11 | `w_cte_mean` | 0.368 → **0.376** | §3.9. Corrected cohort **0.3784**, pooled **0.3752**, 70/30 rule → **0.3762**. A marginally **faster** setting for deaths | deaths 0.619 at the previous value; 0.630 at WHO's two-thirds reading |
| 12 | `w_cte_conc` | 17 → **16** | loosened one notch for the six-day window; only one notch, because the reading itself barely moved | — |
| 13 | `q_cases_mean` | 0.158 → **0.165** | UP on **displacement**, not backlog: 74 000 + 40 000 newly displaced, 31 WHO staff evacuated from **seven** Ituri health zones, two Haut-Uélé health areas emptied with contacts and relays scattered, Ituri's listed contacts down 62 % in four days, Tshopo's one-day sampling collapse. DOWN, and stronger than last week: no new or reactivated zone 6/6, laboratory identity 6/6, stated cumulative reconciling 6/6, no dump-screen exceedance, alert table back to seven provinces, specimen pending clear at the cut. The move is held to +0.007 because an unknown and probably large part of the displacement loss is **never**-reported. Upper anchor unchanged (WHO 26 July: 272 of 839 cases = 32.4 %) | cases `still_+4` 0.077 at the previous value; 0.096 at the WHO upper anchor |
| 14 | `q_deaths_mean` | 0.218 → **0.214** | **first downward move this parameter has made.** On SIZE: swab throughput +81.8 %, Ituri's queue down four fifths. Against: North Kivu's queue deep and growing, Tshopo swabbing none on 4 December, one Haut-Uélé body unreachable. On DELIVERY: nothing at all has changed — thirty-seven days of silence since the withdrawn Ituri exercise. The trim is only 0.004 because the one **new** quantified finding about this system's administrative lags says they are **lengthening** (confirmation→outcome, ~20 d → ~41 d, Aug→mid-Nov 2026; §1.2). Upper anchor unchanged (WHO 26 July: 174 of 470 deaths = 37.0 %) | deaths 0.618 / `still_+4` 0.089 at the previous value |
| 15 | `H_cases` | (0.26,0.26,0.17,0.11,0.20) → **(0.27,0.27,0.17,0.10,0.19)** | 0.02 moved **back into** +1 and +2, i.e. two thirds of last week's 0.03 move out of them reversed. The epicentre's backlog is empty at the cut again and the alert table is whole. Not reversed in full because the reasons to be slow have **moved** rather than disappeared: Haut-Uélé at 3 of 13, Nord-Ubangi without kits, and cases among the displaced or in the seven evacuated zones cannot reach a laboratory on any timetable | cases `still_+4` 0.079 at the previous value |
| 16 | `H_deaths` | (0.11,0.17,0.19,0.14,0.39) → **(0.13,0.17,0.19,0.14,0.37)** | 0.02 moved **out of** >+4 into +1, reversing last week's move. A body that is swabbed is confirmed on a laboratory's timetable, and 82 % more bodies were swabbed a day. The mass stays heavily beyond +4 (0.37 against 0.19 for cases) because an unswabbed death can only ever enter by administrative reconciliation, the one such exercise is 37 days silent, and the lengthening-outcome-lag finding points the other way | deaths `still_+4` 0.092 at the previous value |
| — | every remaining parameter (`case_onset_to_specimen_*`, `case_specimen_to_count_*`, `onset_to_death_*`, `cte_death_to_report_*`, `regime_clip`, `q_cases_conc`, `q_deaths_conc`) | **unchanged** | their anchors (NEJM, Ebengo, Nash *et al.*, WHO) did not move, and the WHO briefing deck's own slide title says the onset→notification delay showed **no improvement**, so the anchors stay pinned and the week's movement is carried by the regime factor and the composition shares. `case_specimen_to_count_sdlog` is held **deliberately**: last week it was wide because the two provinces disagreed at the cut; this week they agree at the cut but one of them swung from 35 % carry-over to 1 % in two days | — |

### 5.5 Calibration

**(a) Against the NEJM onset→sample statistic.** The living channel's onset→specimen median draws
to **4.48 d** (NEJM point 4.8, 95 % CrI 3.5–7.8) — down from 4.64 last week purely because of the
regime factor. The *pooled* case-side onset→specimen quantity, which mixes in the post-mortem
channel's whole onset-to-death interval, is necessarily longer and must not be compared with 4.8
directly.

**(b) Against this outbreak's own direct onset→REPORT measurement.** Ebengo *et al.*'s
Gamma(5.335, 0.620) has mean **8.605 d**, median **8.074 d**. The model's marginal case delay has
median **8.42 d** — **0.34 d slower**, almost exactly last week's 0.33 d gap, although the two
inputs that produce it have swapped: last week the gap came from the regime factor, this week from
the post-mortem share. The check script asserts that the model is slower than the Ebengo median and
within 1 d of its mean. The two still differ in shape: the model's body is slower in the first days
(CDF at 3.5 d: 0.161 vs 0.049) and its tail fatter (at 14.5 d: 0.741 vs 0.928). Taking the gamma
literally is the **`ebengo_shape`** scenario of §9 (headline **0.953**, `still_+4` **0.026**): more
missing now, recovered faster.

**(c) Against the external delay range.** The model's case marginal (median 8.42 d) sits between
epiforecasts' Isiro-based ~4 d prior and Akhmetzhanov *et al.*'s 11.6 d mean for North Kivu 2018–19 /
Tariq *et al.*'s terminal 11.9 d — inside the DRC-EVD literature range, nearer its slow end, which is
where a system finding nine confirmations in ten outside its contact lists belongs.

**(d) Deaths.** Marginal median **1.89 d** (last week 2.10) — same-day/next-day treatment-centre
deaths mixed with a community post-mortem channel whose central anchor is now 3.85 d. Of the deaths
announced in the cohort week, the model implies about **39 %** occurred in that same week (112 of
the 285-death central cohort in §7 = 39.3 %), against 39.1 % a week ago.

**(e) Order-of-magnitude check on the >+4 death mass.** The model puts **8.8 %** of a week's eventual
deaths beyond four weeks. Applied to the 6 332 confirmed deaths accumulated over the epidemic's
~29.4 weeks, that is ≈ **557** deaths nationally arriving after four weeks. The withdrawn Ituri
exercise alone would have delivered **314**, and Ituri is about two thirds of the burden. So the >+4
mass remains of the same order as what one observed exercise implies — which is why §11 again ranks
the batch channel high and why `big_batch` (`still_+4` = 0.152) remains the relevant upside scenario.

### 5.6 An independent hand-check of the headline

`_handcheck.py` reproduces every `p_k` from three quantities only — the tabulated marginal delay
CDF, the cut, and `q`/`H` — using **log-linear interpolation** rather than the model's own lognormal
evaluation, i.e. a different numerical route. Because `cut_0` is a mixture, the comparison is against
the model's **pure-cut re-runs** (a mixture's median is not the mixture of medians). For
`cut_0 = 5`:

| occurrence day *u* | Mon 0 | Tue 1 | Wed 2 | Thu 3 | Fri 4 | Sat 5 | Sun 6 |
|---|---|---|---|---|---|---|---|
| delay available (d) | 5.5 | 4.5 | 3.5 | 2.5 | 1.5 | 0.5 | **−0.5** |
| `F(t)` cases | 0.3142 | 0.2391 | 0.1610 | 0.0858 | 0.0264 | 0.0009 | **0** |
| `F(t)` deaths | 0.7683 | 0.7233 | 0.6636 | 0.5801 | 0.4483 | 0.1609 | **0** |
| weight `w_u` | 0.1416 | 0.1420 | 0.1424 | 0.1429 | 0.1433 | 0.1437 | 0.1441 |

Cases: weighted sum **0.1175**, × (1 − q = 0.835) = **0.0982** against the model's pure-cut median
`p_0` of **0.0942** — a Jensen gap of 0.004, well inside the 0.02 tolerance. Deaths:
0.4762 × 0.786 = **0.3743** against **0.3727**. Every one of the **twenty** `p_k` values (two metrics
× five horizons × two cut readings) reproduces within **0.0087**
(`2026-12-08_late-reporting-handcheck.json`), and the check script asserts it.

---

## 6. Results

### 6.1 Cumulative reported share of the week-49 cohort, `p_k` (medians)

| series | p_0 | p_+1 | p_+2 | p_+3 | p_+4 |
|---|---|---|---|---|---|
| cases | 0.099 | 0.504 | 0.749 | 0.865 | 0.922 |
| deaths | 0.384 | 0.714 | 0.810 | 0.872 | 0.912 |

### 6.2 The conditional weekly delay PMF (this *is* the delay distribution)

Mass of the eventually-reported cohort by the reporting week in which it arrives:

| metric | in-week (lag 0) | +1 | +2 | +3 | +4 | >+4 |
|---|---|---|---|---|---|---|
| **cases** | 0.099 | **0.400** | 0.240 | 0.113 | 0.055 | 0.078 |
| **deaths** | **0.384** | 0.325 | 0.089 | 0.055 | 0.033 | 0.088 |

Read across: a case cohort is **front-loaded into +1 and +2** (0.640 of everything between them) and
is 92 % complete by +4; a death cohort is **bimodal** — a large same-week mass from treatment-centre
deaths, then a +1 spike from the burial channel, then a long administrative tail that is slightly
**thinner** than last week's (0.088 against 0.097).

### 6.3 Deliverable fractions — medians and 90 % intervals (full 10 %…90 % bands in the CSV)

**Cases**

| quantity | horizon | median | 90 % interval |
|---|---|---|---|
| `unreported_this_week` | 0 | **0.901** | 0.821 – 0.950 |
| `late_report_fraction` | +1 (w/e 2026-12-13) | 0.400 | 0.322 – 0.477 |
| `late_report_fraction` | +2 (w/e 2026-12-20) | 0.240 | 0.181 – 0.304 |
| `late_report_fraction` | +3 (w/e 2026-12-27) | 0.113 | 0.075 – 0.163 |
| `late_report_fraction` | +4 (w/e 2027-01-03) | 0.055 | 0.031 – 0.091 |
| `still_unreported_fraction` | +1 | 0.496 | 0.371 – 0.617 |
| `still_unreported_fraction` | +2 | 0.251 | 0.164 – 0.353 |
| `still_unreported_fraction` | +3 | 0.135 | 0.075 – 0.214 |
| `still_unreported_fraction` | +4 | **0.078** | 0.036 – 0.140 |

**Deaths**

| quantity | horizon | median | 90 % interval |
|---|---|---|---|
| `unreported_this_week` | 0 | **0.616** | 0.468 – 0.743 |
| `late_report_fraction` | +1 (w/e 2026-12-13) | 0.325 | 0.227 – 0.405 |
| `late_report_fraction` | +2 (w/e 2026-12-20) | 0.089 | 0.045 – 0.153 |
| `late_report_fraction` | +3 (w/e 2026-12-27) | 0.055 | 0.023 – 0.122 |
| `late_report_fraction` | +4 (w/e 2027-01-03) | 0.033 | 0.011 – 0.091 |
| `still_unreported_fraction` | +1 | 0.286 | 0.154 – 0.445 |
| `still_unreported_fraction` | +2 | 0.190 | 0.090 – 0.334 |
| `still_unreported_fraction` | +3 | 0.128 | 0.054 – 0.247 |
| `still_unreported_fraction` | +4 | **0.088** | 0.034 – 0.188 |

**How each CSV value is produced.** `unreported_this_week` is the 5th…95th percentile of `1 − p_0`
over the 400 000 draws; `late_report_fraction` at +k of `p_k − p_{k−1}`; `still_unreported_fraction`
at +k of `1 − p_k`. Percentiles are taken marginally and then forced non-decreasing across the 19
levels (`np.maximum.accumulate`), which changes nothing at this sample size but guarantees the
ordering requirement exactly. Written to 3 decimals.

**Median coherence.** Σ late + `still_+4` − `unreported_this_week` = **−0.014** for cases and
**−0.026** for deaths. Quantiles do not add, so a small negative residual is expected and is the
right sign (the sum of marginal medians of positively-dependent positive parts understates the
median of their sum). The identities hold **exactly on every draw** (§5.2) and `still_unreported` is
non-increasing in k and ≤ `unreported_this_week` at **every one of the 19 quantile levels** —
asserted 152 times in the check script.

---

## 7. Implied late counts (context only — the deliverable is fractions)

The cohort week is **not** complete in the series, so the announced 7-day volume has to be
completed. The completion rule is the only estimate in this section and it is explicit: the
**Sunday share of a complete reporting week**, averaged over the complete weeks where both windows
exist (W47 and W48) — **12.16 %** for cases (0.1432, 0.1000) and **9.80 %** for deaths (0.0921,
0.1040). Observed Mon–Sat 392 / 250 → completed 7-day **446.3 cases** and **277.2 deaths**.

Deconvolving the completed announced total to the occurrence cohort with the PMF of §6.2
(`announced = C · Σ_j f_j e^{−ρ j}`, the >+4 mass placed at 5.5 weeks, the marginal-median PMF
renormalised to 1 — it sums to 0.985 for cases and 0.974 for deaths) at the model's own weekly
growth rate ρ = 7 × 0.003 = 0.021:

| metric | implied cohort | in-week | +1 | +2 | +3 | +4 | >+4 | late total (+1…+4) |
|---|---|---|---|---|---|---|---|---|
| cases | **464** | 47 | 189 | 113 | 53 | 26 | 37 | **381** |
| deaths | **285** | 112 | 95 | 26 | 16 | 10 | 26 | **147** |

At the metric-specific matched-window tilts instead (ρ = −0.0972 for cases, +0.1098 for deaths) the
cohorts are 367 and 316; at exactly flat growth, 446 and 277. Every split scales by the same factor.
**Nothing in the published CSV depends on any of this**; the fractions come from the delay
distribution and the cut.

**Queue cross-check.** Across the cohort week the two main provinces swabbed **520** bodies and INSP
recorded **158** community post-mortem confirmations, a yield of **0.304** confirmations per body.
At the cut, Ituri reported **12** alerts postponed at the end of the day and North Kivu **87** — 99
bodies in the two provinces' visible queue alone, carrying an expected **30.1** confirmed deaths,
or **10.9 %** of the week's completed announced deaths. The model's +1 death mass is 0.325 of the
cohort ≈ 95 deaths, so one day's visible queue in two provinces accounts for about a third of it.
That is reassuring rather than decisive; the national queue is larger, and Tshopo's 12 unswabbed
alerts of 4 December are not in this 99.

---

## 8. Comparison with the 2026-12-01 vintage, and what changed

### 8.1 What the series has since revealed — five ex-post tests

1. **No restatement.** Every data day the 2026-12-01 vintage quoted is unchanged, and the
   2026-10-30 death cell still carries the pre-harmonisation 5 058 (§1.1, `frame.revision_check`).
   The check script re-asserts this from the raw CSV independently of the frame builder.
2. **The +1 cut data day existed and was published exactly as that vintage assumed.** Its `cut_1`
   was data day Saturday **2026-12-05**, published Sunday 2026-12-06. Both are now observed:
   SitRep **N°205**, in the series at **12 758 / 6 332**, published 2026-12-06
   (`frame.expost.test_2_plus1_cut_data_day_exists`). The publication convention is vindicated for
   the second week running.
3. **The publication lag held at one day on all six new data days** (2026-11-30 → 2026-12-05),
   keeping the running tally at 73 of 74 since 2026-09-20
   (`frame.expost.test_3_publication_lag_held`).
4. **The direction of the announced-volume change was wrong for cases and right for deaths.** That
   vintage's `occurrence_tilt_r_mean` of +0.002 implied a mildly rising week. On matched Mon–Sat
   windows the announced case volume **fell** 432 → 392 (−9.3 %) while deaths **rose** 224 → 250
   (+11.6 %). This is a report-date reading, not an occurrence reading, so it scores the tilt only
   loosely; the response is to keep the tilt near zero (+0.003) rather than to chase either side.
5. **Horizon 0 remains unscoreable.** The repository carries cumulative totals by report date only
   and no onset dates, so the fraction of an occurrence cohort reported by its own week-end can
   never be checked directly. Only the cut, the publication lag, the absence of restatement and the
   announced weekly volumes are testable ex post. This is stated here, as in every vintage, so that
   the headline is not mistaken for a scored quantity.

### 8.2 Architecture check

Re-running this vintage's machine with **every** 2026-12-01 parameter (`ALL_as_prev`, 120 000 draws)
returns cases **0.896 / 0.080** and deaths **0.626 / 0.097**, against that vintage's published
**0.896 / 0.080** and **0.627 / 0.097**. The machine is unchanged; everything below is parameters.
The check script asserts this to 0.004 against the published CSV.

### 8.3 Side by side, and what moved

| quantity | 2026-12-01 (W48) | **2026-12-08 (W49)** | move |
|---|---|---|---|
| cases `unreported_this_week` | 0.896 | **0.901** | +0.005 |
| cases, like-for-like `cut0_5_pure` | 0.905 | **0.906** | +0.001 |
| cases `late_+1` | 0.400 | **0.400** | 0.000 |
| cases `still_+4` | 0.080 | **0.078** | −0.002 |
| deaths `unreported_this_week` | 0.627 | **0.616** | −0.011 |
| deaths, like-for-like `cut0_5_pure` | 0.645 | **0.627** | −0.018 |
| deaths `late_+1` | 0.314 | **0.325** | +0.011 |
| deaths `still_+4` | 0.097 | **0.088** | −0.009 |
| case marginal delay median | 8.41 d | **8.42 d** | +0.01 d |
| death marginal delay median | 2.10 d | **1.89 d** | −0.21 d |
| regime multiplier | ×1.056 | **×1.018** | −3.6 % |

**The case headline is flat because two large moves cancelled.** The regime unwind (+0.054 → +0.018)
and the restored laboratory capacity are worth about −0.008 on the case headline; the jump in the
post-mortem share (0.334 → 0.371) is worth about +0.005; the reduced data-day mixture weight
(0.25 → 0.15) is worth about +0.005. Net +0.005, with the like-for-like figure essentially
unchanged. That coincidence is worth stating plainly: **this week's case nowcast looks the same as
last week's for entirely different reasons.**

**The death headline improved** because all three of its drivers moved the same way: a faster
community post-mortem channel (−0.25 d on the anchor), a slightly larger same-day treatment-centre
share (0.368 → 0.376), and the smaller regime multiplier.

**What I changed as a result of reviewing the previous vintage.** (i) The cut-mixture weight was cut
from 0.25 to 0.15 **on the previous vintage's own stated reasoning**, because the condition it named
(the data-day row being observed) no longer holds. (ii) The queue move is taken as the **median of
three readings** rather than the pooled Ituri reading, because last week's single-province measure
would this week have delivered a −0.625 d move that the two-province evidence does not support.
(iii) The composition shares are set with the **same 70/30 rule** as last week, so the +0.037 jump in
`w_pm` is the data moving, not the rule. (iv) `H_cases` and `H_deaths` reverse two thirds and all of
last week's moves respectively, which is what a parameter driven by a volatile weekly indicator
should do.

---

## 9. Sensitivity (`2026-12-08_late-reporting-sensitivity.json`, 41 scenarios, 120 000 draws each)

Medians of `unreported_this_week` / `still_unreported_+4`:

| scenario | cases | deaths | reading |
|---|---|---|---|
| **base** | **0.901 / 0.078** | **0.616 / 0.088** | published |
| `cut0_5_pure` | 0.906 / 0.078 | 0.627 / 0.088 | like-for-like with every earlier vintage |
| `cut0_6_pure` | 0.861 / 0.075 | 0.536 / 0.087 | the data-day convention, taken alone |
| `cut0_plus1_prob_as_prev` (0.25) | 0.896 / 0.077 | 0.608 / 0.088 | last week's mixture |
| `cut0_plus1_prob_half` | 0.885 / 0.076 | 0.585 / 0.088 | an even split of the convention |
| `regime_at_zero` | 0.898 / 0.076 | 0.613 / 0.087 | no regime move at all |
| `regime_as_prev` (+0.054) | 0.905 / 0.081 | 0.622 / 0.089 | last week's regime |
| `regime_laboratory_lines_only` (−0.009) | 0.897 / 0.076 | 0.611 / 0.087 | if only the laboratory had moved |
| `regime_security_line_only` (+0.016) | 0.900 / 0.078 | 0.615 / 0.088 | if only security had moved |
| `w_pm_as_prev` (0.334) | 0.896 / 0.075 | 0.616 / 0.088 | the composition jump, isolated |
| `w_pm_at_cohort_corrected` (0.399) | 0.904 / 0.080 | 0.616 / 0.088 | the cohort reading taken whole |
| `w_pm_at_pooled` (0.360) | 0.899 / 0.077 | 0.615 / 0.088 | the pooled reading taken whole |
| `death_pm_as_prev` | 0.901 / 0.080 | 0.624 / 0.090 | no queue move |
| `death_pm_queue_ituri_only` (−0.625 d) | 0.900 / 0.074 | **0.602 / 0.085** | Ituri's reading taken at face value |
| `death_pm_queue_two_province_both_weeks` (−0.041 d) | 0.901 / 0.080 | 0.623 / 0.090 | the most conservative queue reading |
| `w_cte_at_who_two_thirds` (0.333) | 0.900 / 0.078 | 0.630 / 0.089 | WHO's reported split |
| `no_batch` | 0.880 / 0.056 | 0.509 / 0.017 | routine channel only |
| `big_batch` (q 0.30 / 0.40) | 0.917 / 0.094 | **0.709 / 0.152** | the relevant upside |
| `q_deaths_at_who_upper_anchor` (0.37) | 0.901 / 0.078 | 0.694 / 0.141 | the 26 July reconciliation share |
| `q_cases_at_who_upper_anchor` (0.324) | 0.920 / 0.096 | 0.616 / 0.088 | same, for cases |
| `q_deaths_at_observed_harmonisation_share` (0.058) | 0.901 / 0.078 | 0.538 / 0.036 | only the one observed exercise |
| `fast_cases` / `slow_cases` (±25 % on the onset→specimen median) | 0.876 / 0.071 — 0.920 / 0.087 | — | the delay-level band |
| `flat_growth` | 0.900 / 0.078 | 0.614 / 0.088 | the tilt contributes almost nothing |
| `tilt_W49_vs_W48_cases` (−0.0139) | 0.897 / 0.078 | 0.609 / 0.088 | the case report-date reading |
| `tilt_W49_vs_W48_deaths` (+0.0157) | 0.903 / 0.078 | 0.621 / 0.088 | the death report-date reading |
| `tilt_intraweek_reported_cases` (+0.0473) | 0.909 / 0.079 | 0.634 / 0.088 | the cohort's own OLS slope |
| `ebengo_shape` | **0.953 / 0.026** | — | this outbreak's own gamma, taken literally |
| `ALL_as_prev` | 0.896 / 0.080 | 0.626 / 0.097 | **architecture check — reproduces 2026-12-01** |

Three readings. **The cut convention is still the dominant judgement**: it spans 0.861–0.906 for
cases and 0.536–0.627 for deaths, wider than everything else put together on the death side.
**The batch channel owns the tail**: `still_+4` for deaths runs 0.017 (no batch) to 0.152 (big
batch) while the headline barely moves. **The case headline is robust to everything except the cut
and the delay level**: every composition, tilt and regime scenario lands between 0.896 and 0.909.

---

## 10. Self-check

`reasoning/code/2026-12-08_late-reporting-check.py` → **1 938 checks, 0 failures.** It covers:

- **Frame re-derivation from the raw CSV**, independent of the frame builder: `current_week_ending`
  2026-12-06 and a Sunday in ISO week 49; cohort Monday 2026-11-30; `anchor_date` 2026-12-05 at
  12 758 / 6 332; the anchor five days after the cohort Monday; the missing cohort day being exactly
  2026-12-06; monotonicity; no half-populated row; no restatement of any of seven quoted data days;
  cohort Mon–Sat totals 392 / 250 and W48's 480 / 250 and 432 / 224.
- **The cut**: data day 2026-12-05 published 2026-12-06; observed in the series; equal to the
  anchor; the corpus boundary equal to the week end; the 2026-12-06 row *not* observed; the
  publication-lag tally 73 of 74 with the sole 2026-10-11 exception; INSP's "reported D+1" wording
  on all six cohort days; the two un-ingested reports; the structural floor of 0.144 and the fact
  that the cohort Sunday is the only occurrence day excluded at `cut_0 = 5`.
- **The three reconciliations**: laboratory identity 6/6 with positives 60, 58, 66, 67, 51, 90;
  death split 6/6 on both legs; stated cumulative reconciling to the series on every cohort day.
- **Composition**: cohort raw shares equal to 158/392 and 92/250; the W48-measured window
  corrections; `w_pm_mean` and `w_cte_mean` equal to the frame's 70/30 derivation to 0.002.
- **Testing, pending, queue, swabs**: the −1.88 % / −1.00 pt testing move; Ituri clear and North Kivu
  at 3 of 294 at the cut; the 65-of-231 reading at the previous cut; the 86 and 102 mid-week bulge;
  the Ituri queue reproducing 70/87 and 33/184; the two-province 185/337; the median reading
  −0.256 d; the burial-channel parameter move equal to that median to 0.02 d and the central anchor
  at exactly 3.85 d; swab throughput +81.8 %.
- **The regime scorecard** summing exactly to +0.018, with both laboratory lines negative and
  security the largest line; the realised multiplier matching exp(+0.018).
- **Environment**: contact-follow-up mean 81.5 % and the 39 496 → 28 319 denominator; seven
  provinces on 1–5 December and six on 30 November; the 196/433 transfer share; no new health zone
  on any cohort day; the dump screen clearing 90 and 49.
- **CSV**: header byte-identical to the required string; exactly 18 data rows; the 18
  metric × quantity × horizon combinations each present once; `forecast_date`, `anchor_date`,
  `current_week_ending`, `country` and every `horizon_week_ending` correct; every value matching
  `\d\.\d{3}` and inside [0, 1]; the 19 quantiles ascending in every row; `still_unreported` ≤
  `unreported_this_week` and non-increasing in k **at every one of the 19 quantile levels**; the
  median identity residual small and of the correct (negative) sign.
- **Model internals**: a fresh 40 000-draw re-run at a different seed reproduces both headlines
  within 0.01 and satisfies the per-draw identities at `atol = 1e-9`.
- **The NumPy replacements for SciPy**: `ncdf` at 0, 1.96 and −3 against closed forms;
  `gammainc_lower(1, x) = 1 − e^{−x}` and `gammainc_lower(2, x) = 1 − (1+x)e^{−x}` at six points.
- **Cross-artefact**: the hand-check residual < 0.02; `ALL_as_prev` reproducing the published
  2026-12-01 medians to 0.004; the calibration anchors (case marginal 8.42 d, death 1.89 d, the
  living channel inside the NEJM interval, the model slower than Ebengo's median); the implied-count
  splits summing to their cohorts.

---

## 11. Main uncertainties, ranked

1. **The cut convention (0.861 vs 0.906 for cases, 0.536 vs 0.627 for deaths).** Still the largest
   single source of spread, and still not resolvable by evidence. This week the publication reading
   is unusually well supported — it is the repository's own corpus boundary and it coincides with
   `anchor_date` — which is why its weight rose to 0.85. A reader who prefers "as of the week end"
   should read the `cut0_6_pure` row.
2. **Whether the post-mortem share really jumped to 0.40, or whether the cohort's six days are
   unrepresentative.** This is the largest *new* uncertainty. The jump is consistent across five of
   six days and corroborated by the positivity differential between samples from the dead and from
   the living, but it is one week, with its seventh day missing, and a single week's composition
   share has never moved this far in this record. `w_pm_as_prev` (0.896) and
   `w_pm_at_cohort_corrected` (0.904) bracket it.
3. **The batch channel's size and timing.** `still_+4` for deaths runs 0.017 to 0.152 across the
   batch scenarios. Five weeks of follow-up have shown the channel publish a 314-death exercise,
   withdraw it and then do nothing for thirty-seven days, while the one new quantified statement
   about this system's administrative lags says they are lengthening.
4. **Which province's burial queue should dominate.** Ituri's collapsed and North Kivu's grew, in
   the same week, by comparable magnitudes. The median-of-three rule is a defensible compromise, not
   a measurement, and the two extremes move the death headline from 0.602 to 0.623.
5. **Whether the 5 December spike is within-week backlog clearance.** If it is, the week's own
   in-week reporting is better than credited and the case headline is a little high (§4.5).
6. **How much of the displacement loss is late rather than never.** 114 000 newly displaced, seven
   evacuated Ituri health zones, two emptied Haut-Uélé health areas. The split between late and
   never cannot be made from the permitted evidence, so only +0.007 of it is priced here and the
   rest is left to the under-reporting task — which means the **late** figures in this note may be
   conservative if more of it is recoverable than assumed.
7. **The delay level itself.** `fast_cases` / `slow_cases` span 0.876–0.920 on the case headline,
   and `ebengo_shape` — this outbreak's own direct onset→report measurement, taken literally —
   gives 0.953 with a much thinner tail (0.026). The model deliberately sits 0.34 d slower than
   Ebengo and with a fatter tail; a reader who trusts the May measurement more should expect more
   missing now and faster recovery.
8. **The six-day cohort window.** Every composition, testing and growth reading needed a correction
   estimated from one complete week. The corrections are small (±0.004 to ±0.010) but they are
   estimates, and they are the reason both concentration parameters were loosened.
9. **One external statement disagrees with the series on provincial attribution** (WHO's "over
   95 percent of new cases" in North Kivu against INSP's near-even Ituri/North Kivu split). Noted,
   not resolved; it pushes in the direction already taken on the queue.
10. **Mobility contributes nothing.** The mirror is 18 weeks stale.
