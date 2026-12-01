# Reporting-delay / backfill nowcast — most recent reporting week
## 2026 Bundibugyo virus disease outbreak, Democratic Republic of the Congo

| | |
|---|---|
| **forecast_date** | **2026-12-01** (Tuesday) |
| **information cutoff** | 2026-12-01T01:00:00Z |
| **current_week_ending** | **2026-11-29** (Sunday) — ISO week **2026-W48**, Mon 2026-11-23 → Sun 2026-11-29 |
| **anchor_date** | **2026-11-29** (**Sunday — the cohort week's own last day**) — INSP SitRep **N°199**, cumulative **12 366** confirmed cases / **6 082** confirmed deaths |
| **country** | DRC only |
| **output** | `forecasts/future_underreporting/2026-12-01_full.csv` — 18 rows (2 metrics × (1 + 4 + 4)) |

> **Headline.** Of the week-48 cohort that will eventually be reported as confirmed,
> **89.6 %** of cases (90 % interval 0.810–0.948) and **62.7 %** of deaths (0.472–0.754) were **not
> yet** in the national totals at the end of that week. Four weeks of backfill recover
> 0.896 − 0.080 = **0.816** of the cases (**91 %** of everything the delay will ever return) and
> 0.627 − 0.097 = **0.530** of the deaths (**85 %**).

> **This vintage is structurally different from the eighteen before it: the cohort week is
> COMPLETE.** For the first time the repository series runs to the cohort Sunday itself
> (`anchor_date` = `current_week_ending` = 2026-11-29) and all seven cohort data days carry both a
> series row and a SitRep (N°193–199). Three consequences follow. (1) **No partial-week correction
> is estimated anywhere** — every composition share, testing comparison and week-over-week growth
> reading below is a complete seven-day week against a complete seven-day week, which removes the
> largest measurement error of the previous vintages. (2) **The cut mixture reverses direction.**
> Last week's 0.12 of weight on an *earlier* cut was a hedge against a corpus shortfall; the
> shortfall is now proven to have been an ingestion lag (§8.1) and that hedge is dropped. What
> remains is a pure convention question — publication (`cut_0` = 5, data day Sat 2026-11-28,
> published Sun 2026-11-29) against data-day (`cut_0` = 6, the Sunday row itself, published Mon
> 2026-11-30) — carried as **0.75 / 0.25**. (3) **Like-for-like with every earlier vintage**
> (`cut0_5_pure`) the headline is cases **0.905** against last week's 0.898, and deaths **0.645**
> against 0.617.

> **What drove the rest: every laboratory-side indicator that improved last week reversed.**
> (1) Testing throughput fell **−13.4 %** (605.6 → 524.1 samples a day) while pooled positivity rose
> **+2.37 pt** (10.71 % → 13.08 %) — fewer samples at a higher yield (§3.5). (2) The direct
> measurement of specimen-side right-truncation went the wrong way at the epicentre: Ituri from
> **0 of 320** samples left in progress on 20 November to **65 of 231** under analysis (28.1 %) on
> 27 November, with North Kivu still near 1 % (§3.6). (3) The **burial queue roughly doubled on both
> of its readings for the first time** — Ituri-only Little's law, mean of ratios 0.919 → **1.746 d**
> (+90 %), ratio of sums 0.390 → **0.805 d** (+106 %) — with swab throughput down **−24.3 %**
> (§3.7). (4) North Kivu transmitted **no alert data at all** on 28 November while notifying 26 of
> that day's 64 confirmations (§3.10). (5) More than **100 people were killed** in late-November
> attacks across Ituri and North Kivu, health teams were blocked from some communities and
> evacuated, and two of Ituri's 15 laboratories were suspended for insecurity mid-week (§3.10).
> The timeliness regime therefore moves from **+0.008 to +0.054** — the largest parameter move of
> any vintage of this note (§5.4 item 3).

> **What this is.** For the cohort of DRC cases whose **symptom onset** (and deaths whose **date of
> death**) falls inside ISO week 48 **and that will eventually be reported as confirmed**, this note
> estimates the fraction **not** yet in the national totals as of the end of that week
> (`unreported_this_week`, horizon 0), the **incremental** fraction arriving as late reports in each
> of the next four reporting weeks (`late_report_fraction`, +1…+4), and the **cumulative** fraction
> still missing at the end of each of those weeks (`still_unreported_fraction`).
>
> **Denominator.** Every fraction is of the **eventually-reported** week-48 cohort. Occurrences that
> are **never** reported are excluded; they are the subject of the separate permanent
> under-reporting task (`forecasts/underreporting/`). `still_unreported_fraction` at **+4** is the
> share of *recoverable* reports still in flight after four weeks — **very late reports, not
> never-reported ones** — and must **not** be read as a permanent undercount. This matters
> especially this week, because the one large new external signal (Reuters' satellite analysis of
> cemetery expansion, §3.11) is about deaths that are probably **never** reported, not deaths that
> are reported late, and it is therefore deliberately **not** used to size anything here.
>
> **What this is not.** Not a four-week count forecast. The counts in §7 are context only.

---

## 1. Sources

### 1.1 In-repo — every current-outbreak figure in this note traces to one of these

| File | What was used | Coverage used |
|---|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | national cumulative confirmed cases / deaths by INSP SitRep **data day**; every weekly total, every daily increment and the anchor in §2–§3 | 2026-05-14 → **2026-11-29** (12 366 / 6 082), 191 DRC rows |
| `data/processed/DRC_numerical_data_daily_metadata.json` | anchor provenance: `insp_fallback` records SitRep **N°199** for data day **2026-11-29**, post `https://insp.cd/sitrep-n199-mve-bdbv-29-11-2026/`, PDF `SitRep_N199_29-11-2026_corrige_VF.pdf`. The GitHub mirror (`INRB-UMIE/BDBV2026-Data`) also runs to **2026-11-29 at 12 366 / 6 082**, so mirror and fallback agree; `github_parser_conflicts` still records the 2026-10-30 death cell resolved to the **pre-harmonisation** 5 058 against the parser's 5 372 | — |
| `data/spread-summaries/spread_summary.json` | per-SitRep **national daily line** for N°193–N°199 (data days 2026-11-23 → 2026-11-29) and for N°186–N°192 (the previous week, now complete): new confirmations, community post-mortem deaths, intra-treatment-centre deaths, stated day total, stated cumulative totals, affected health zones and areas; `report_history` (publication lag, 68 INSP data days since 2026-09-20); WHO's week-46 external situation report | INSP to **2026-11-29** |
| `data/context-summaries/context_summary.json` | the cohort-week testing line, the explicit laboratory-pending counts, the laboratory-functionality counts, the national contact-follow-up series and its moving denominator, the alert-table provincial coverage, the investigation→isolation cascade, the post-mortem-positivity series, the point-of-entry tables, the security and stoppage items | to **2026-11-29** |
| `data/npi-summaries/npi_summary.json` | national samples analysed and positives for every cohort data day; safe-burial alerts, burials carried out, bodies swabbed, swab failures and burials **postponed to the following day** for Ituri, North Kivu, Haut-Uélé, Tshopo, Bas-Uélé and Sud-Ubangi on every cohort day, and the same for the previous week so the queue is read like-for-like | to 2026-11-29 |
| `data/pharma-summaries/pharma_summary.json` | the publication convention in words — INSP reporting *"for D (reported D+1)"* — which fixes the publication-based cut (§2.3) | to 2026-11-30 |
| `data/web_research/flexible_summary.json` | the delay anchors (Ebengo *et al.*; the pooled EVD onset-to-death estimate; Nyman's data-date-to-public-availability median); the **epiforecasts BVDOutbreakSize page retrieved 2026-12-01** (data as of 24 November, page last updated 27 November); the Research Square preprints on surveillance under epidemic load and on the early-phase surveillance cascade | to 2026-12-01 |
| `data/web_research/other_findings_summary.json` | the incompatible national tolls of late November (two of which reproduce the series to the unit at known data days); the community-death-share dispute; the pending data standardisation; the Djugu clashes; the late-November attacks and evacuations; the Reuters satellite-cemetery analysis | to 2026-11-30 |
| `data/web_research/{acceptance,effectiveness}_summary.json`, `screened_sources.json`, `flexible_screened_sources.json` | screened; no further reporting-delay content | to 2026-11-30 |
| `data/raw/bdbv2026_mobility_data/` + `data/processed/README_bdbv2026_mobility_data.md` | manifest `checked_at` **2026-07-27T00:18:32Z**, unchanged; the newest component predates the cohort Monday by **17.0 weeks** | — |
| `forecasts/future_underreporting/2026-11-24_full.csv`, `2026-11-17_full.csv` and the matching reasoning and code files | the previous vintages, used as a **prior** and as an **ex-post test** (§8), not copied. **No `prior_forecasts/` mount is present** (checked `prior_forecasts`, `<repo>/prior_forecasts`, `/home/user/prior_forecasts`, `/prior_forecasts` — all absent; `frame.prior_forecasts_mount`), so the in-repo copies were used | — |

**Revision check — nothing has been restated.** The processed series is monotone non-decreasing in
cases throughout, no row carries one metric only, and **every data day the 2026-11-24 vintage
quoted is unchanged**: 2026-11-14 = 11 376 / 5 568, 2026-11-16 = 11 504 / 5 630,
2026-11-17 = 11 613 / 5 678, 2026-11-18 = 11 680 / 5 715, 2026-11-19 = 11 723 / 5 752,
2026-11-20 = 11 762 / 5 775 (that vintage's anchor), 2026-10-31 = 10 467 / 5 103, 2026-10-30
deaths = 5 058 (`frame.expost.w47_restatement_check`, `frame.series_integrity.revision_check`,
re-asserted independently in the check script).

**Mobility note.** The mirror carries **no cohort-week reporting signal** and contributes nothing
quantitative; it is 17 weeks stale. Its only bearing is structural: the corridors it maps are the
same peripheral areas (Bas-Uélé, Nord-/Sud-Ubangi, Tshopo) where INSP reports the weakest upward
data flow — a qualitative argument for a fat right tail, not a model input.

**Safety boundary.** Only population-level surveillance and reporting-delay statistics were taken
from any source. Where a source also contains laboratory, diagnostic, clinical or other
operational-protocol material, those portions were not read, extracted, summarised or used, and
nothing in this note or in the code depends on them.

### 1.2 Web — methods, delay anchors and forecast context (no current-outbreak counts taken from here)

- **WHO Member State information session deck, 20 October 2026** —
  <https://apps.who.int/gb/MSPI/pdf_files/2026/10/Item1_20-10.pdf> (fetched and text-extracted
  **2026-12-01**; "Data Source MOH DRC, Updated as of epi week 42"). **New citation this vintage.**
  Its surveillance-timeliness slide is titled, in full, **"No improvement in delay between symptom
  onset and notification"**. The slide body is a figure with no text layer, so no numbers are taken
  from it; the title alone is a dated, population-level statement from the response's own briefing
  series that the onset→notification delay was **not shortening** as of epi week 42. It is used in
  §5.4 as the justification for holding the onset→specimen *anchors* fixed and letting the week's
  movement be carried by the regime factor, and in §11 as evidence against the view that the delay
  has a secular downward trend. A probe for a later Ebola deck found none: the 24 November deck at
  the same path (`Item1_24-11.pdf`) is on international recruitment of health personnel, not Ebola.
- **epiforecasts, *BVDOutbreakSize*** — <https://epiforecasts.io/BVDOutbreakSize/stable/estimates/summary>
  (in-repo record of the stable rendered summary page **retrieved 2026-12-01**: "data as of
  **24 November 2026**", "last updated **27 November 2026**"). It publishes **no numerical
  reporting-delay distribution, no nowcast of incomplete recent weeks and no backfill or
  right-truncation estimate.** Its latest growth-rate posterior (**−0.006 to +0.003 per day** at
  30 %, −0.023 to +0.024 at 90 %) is used only as one of the two anchors for the occurrence tilt
  (§5.4 item 2). Its stated 12 021 laboratory-confirmed cases at a 24 November cut-off reproduces
  this repository's series at data day 2026-11-24 **exactly**. Convergence improved this week (joint
  fit worst R-hat 1.02 against 1.05, lowest bulk ESS 60 against 100, no divergent transitions) but
  the isolation, cases and exports fits still exceed their divergence thresholds, so the page is
  treated as provisional.
- **A targeted search for an independent nowcast, backfill or right-truncation analysis of this
  outbreak returned none again** (WebSearch, **2026-12-01**: "Bundibugyo Ebola 2026 DRC nowcast
  reporting delay right-truncation backfill estimate", and a second query on notification delay and
  epidemiological-week completeness) — the **seventh consecutive** vintage. The results were WHO
  AFRO weekly external situation reports, WHO Disease Outbreak News, ECDC event pages, UKHSA
  "Outbreaks under monitoring" and CDC MMWR notes; none supplies a delay distribution. Three
  qualitative points are corroborative and are used as such only: ECDC notes that DRC's confirmed
  case and death figures are **under continuous review and harmonisation** (support for the batch
  channel `q`); WHO's situation reports plot confirmed cases **by date of notification**, i.e. by
  report date rather than onset (support for §3.3); and WHO's Disease Outbreak News refers to "the
  most recent **complete** reporting week", i.e. treats the latest week or two as incomplete at
  publication (support for the whole exercise). Representative URLs:
  <https://www.ecdc.europa.eu/en/public-health-events/2026-EIP-00026>,
  <https://www.who.int/emergencies/disease-outbreak-news/item/2026-DON617>,
  <https://www.afro.who.int/countries/democratic-republic-congo/publication/ebola-bundibugyo-virus-disease-outbreak-democratic>.
  **No current-outbreak count was taken from any search result.**
- **Ebengo DM, Akilimali P, Mbala-Kingebeni P, et al.** *Early epidemiological and spatial
  assessment of the Bundibugyo Ebola virus outbreak 2026.* Epidemiological.org, posted 2026-06-12.
  <https://www.epidemiological.org/t/early-epidemiological-and-spatial-assessment-of-the-bundibugyo-ebola-virus-outbreak-2026/15>
  (held in-repo in `flexible_summary.json`; fetched and verified at the 2026-10-13 vintage, carried
  forward unchanged). **The only direct onset-to-REPORT measurement for this outbreak.**
  Onset→sample **Weibull(shape 1.157, scale 4.859), mean 4.6 d, n = 249**; onset→first result
  **Gamma(shape 5.335, rate 0.620), mean 8.6 d, median 8.07 d, n = 313**, on onsets 5–25 May 2026.
- **NEJM correspondence, *Clinical Characteristics of Patients Infected with Bundibugyo Virus, DRC
  2026*** — <https://www.nejm.org/doi/full/10.1056/NEJMc2608070> (verified at the 2026-10-06
  vintage from the indexed abstract text; the full text returns HTTP 403; carried forward). Among
  **129** patients with both dates recorded, **symptom onset to sample collection** had **mean
  7.4 d (95 % CrI 5.3–13.5)** and **median 4.8 d (95 % CrI 3.5–7.8)**.
- **Nash RK, Bhatia S, Morgenstern C, et al.** *Ebola virus disease mathematical models and
  epidemiological parameters: a systematic review.* Lancet Infect Dis, 7 August 2024
  (PROSPERO CRD42023393345; held in-repo in `flexible_summary.json`). Random-effect pooled
  **symptom-onset-to-death 9.3 d (95 % CI 8.5–10.1)** — the biological anchor for
  `onset_to_death_median`, with the authors' own caveat that most included studies concern *Zaire*
  ebolavirus.
- **Nyman R.** *Nowcasting outbreak case and death counts from open-source reporting: a validation
  on the 2026 Ebola (Bundibugyo) outbreak in the DRC.* medRxiv, 8 September 2026 (held in-repo in
  `flexible_summary.json`). Estimates that the compiled official figure becomes public a **median of
  two days** after its data date — slower than INSP's own 1-day lag, so a cross-check that
  `cut_0 = 5` is, if anything, generous (§2.3). **This vintage supplies two direct illustrations**
  of that two-day lag from the news record (§3.11).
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
  All accessed 2026-12-01 or earlier in this pipeline.

**No remembered or invented delay distribution is used.** Every delay parameter in §5 is either
computed from an in-repo file or pinned to a citation above, and each is a named entry of `PARAMS`
in the model script carrying its own justification string **and its 2026-11-24 value**.

### 1.3 Scripts written for this vintage

| Path | Role |
|---|---|
| `reasoning/code/2026-12-01_late-reporting-frame.py` | builds the frame from in-repo sources only: the daily line, the cohort-week testing line, the **complete-week** composition shares, the burial/swab lines **for both weeks under one parser**, the Ituri-only Little's-law queue, the contact-follow-up series, the laboratory-functionality counts, the publication-lag table and its pharma-summary cross-check, the laboratory-identity check, the narrative-vs-series reconciliation, the backlog-dump screen, the explicit laboratory-pending counts, the health-zone events and the **ex-post tests of the 2026-11-24 vintage**. Fails loudly if the week, anchor or cut cannot be established |
| `reasoning/code/2026-12-01_late-reporting-frame.json` | its output — **every observed number quoted below** |
| `reasoning/code/2026-12-01_late-reporting-model.py` | 400 000-draw Monte-Carlo nowcast; **writes the CSV**; every judgement call is a named entry of `PARAMS` with its justification and its 2026-11-24 value; the cut is drawn per draw from a two-point mixture over the two conventions. SciPy is absent on this image, so the normal CDF (Hart/West) and the regularised incomplete gamma (Numerical-Recipes series / continued fraction) are implemented in NumPy and checked against closed-form values in the check script |
| `reasoning/code/2026-12-01_late-reporting-diagnostics.json` | `p_k`, the conditional weekly delay PMF, the **pure-cut re-runs** at `cut_0` = 4/5/6, marginal delay CDFs, the calibration anchors, the median identity residuals and the parameter dictionary with justifications |
| `reasoning/code/2026-12-01_late-reporting-sensitivity.py` / `.json` | thirty-eight scenario re-runs (§9), including the architecture check and all three cut conventions |
| `reasoning/code/2026-12-01_late-reporting-implied-counts.py` / `.json` | implied late case/death counts (§7, context only), the **ex-post score of the 2026-11-24 vintage's week-47 projection**, the burial-queue cross-check and the >+4 order-of-magnitude check |
| `reasoning/code/2026-12-01_late-reporting-handcheck.py` / `.json` | reproduces every `p_k` from the tabulated delay CDF by log-linear interpolation, i.e. by a different numerical route from the model's own lognormal evaluation, at **both** cut readings (§5.6) |
| `reasoning/code/2026-12-01_late-reporting-check.py` | self-check, **1 914 assertions** (§10) |

Reproduce with (**NumPy only; no SciPy on this image**; `/usr/bin/python3` is 3.13.18 with
NumPy 2.5.3):

```
/usr/bin/python3 -I reasoning/code/2026-12-01_late-reporting-frame.py
/usr/bin/python3 -I reasoning/code/2026-12-01_late-reporting-model.py
/usr/bin/python3 -I reasoning/code/2026-12-01_late-reporting-handcheck.py
/usr/bin/python3 -I reasoning/code/2026-12-01_late-reporting-sensitivity.py
/usr/bin/python3 -I reasoning/code/2026-12-01_late-reporting-implied-counts.py
/usr/bin/python3 -I reasoning/code/2026-12-01_late-reporting-check.py
```

---

## 2. Frame

### 2.1 Country

**DRC only.** `spread_summary.json` country record: status `active`, most recent confirmed case
date advancing daily to **2026-11-29**; **69** of 178 health zones across **eight** provinces
affected and **249** of 3 104 health areas, both stated unchanged on every one of the seven
published cohort days. Other countries enter only through the separate spillover forecast.

### 2.2 Week and anchor

`current_week_ending` is the latest Sunday on or before `forecast_date`: **2026-11-29**
(recomputed independently in the check script and asserted to be a Sunday and to fall in ISO
week 48). The cohort is therefore **Mon 2026-11-23 → Sun 2026-11-29**, ISO week **2026-W48**.

`anchor_date` is the latest date on or before the cutoff on which the series reports either
cumulative confirmed cases or deaths: **2026-11-29**, carrying **12 366 / 6 082**. Both are
reproduced from `data/processed/DRC_numerical_data_daily.csv` by the frame builder and,
independently, by the check script. Provenance in `..._metadata.json`: INSP SitRep **N°199** for
data day 2026-11-29, and the GitHub mirror carries the same pair.

**The anchor is the cohort SUNDAY — day 6 of the week, and equal to `current_week_ending`.** This
has never happened before in this pipeline. All seven cohort days have a series row *and* a SitRep
(N°193, 194, 195, 196, 197, 198, 199). The gap between `anchor_date` and `forecast_date` is **two
days**, and the only data day absent from the corpus is **2026-11-30**, which lies outside the
cohort week altogether.

### 2.3 Cut convention — **`cut_0 = 5` with a 0.25 mixture weight on 6**, and why

Two readings of "reported **by** `current_week_ending`" are defensible, and — unlike last week —
**both are now directly observed in the repository**, so the choice is a pure convention question
rather than an information gap:

1. *Publication-based*, the rule used in **all eighteen** previous vintages: INSP publishes the
   SitRep for data day *D* on *D+1* — the lag is **1 day on 67 of the 68** INSP data days from
   2026-09-20 to 2026-11-29, the single exception being data day Sunday **2026-10-11**, published
   Tuesday **2026-10-13** (`frame.insp_publication_lag`). The last data day whose report is
   published on or before Sunday 2026-11-29 is therefore **Saturday 2026-11-28** (12 318 / 6 056),
   day **5**. The pharma summary states the convention in words, and the series itself now carries
   both the 11-28 report (published 11-29) and the 11-29 report (published **11-30**, i.e. *after*
   the week end).
2. *Data-day*: the series row **labelled 2026-11-29** states the national totals **as of** that
   Sunday (12 366 / 6 082), day **6**. It is also the row that the task's own `anchor_date`
   definition selects.

```
cut_k = 5 + 7k  days after Monday 2026-11-23
cut_0 =  5  ->  data day Sat 2026-11-28, published Sun 2026-11-29 = current_week_ending
cut_1 = 12  ->  data day Sat 2026-12-05, published Sun 2026-12-06
cut_2 = 19  ->  data day Sat 2026-12-12, published Sun 2026-12-13
cut_3 = 26  ->  data day Sat 2026-12-19, published Sun 2026-12-20
cut_4 = 33  ->  data day Sat 2026-12-26, published Sun 2026-12-27
```

so `p_k` is exactly "everything published up to and including `horizon_week_ending`", and
`horizon_week_ending` at +k equals `current_week_ending + 7k` = **2026-12-06 / 12-13 / 12-20 /
12-27**, matching the four Sundays in the run parameters exactly.

**Why the publication reading stays the base case, 3:1.** (a) It is the rule every previous vintage
used, so the week-over-week series stays comparable — and comparability is most of the value of a
weekly nowcast. (b) It has just been **verified ex post**: the 2026-11-24 vintage had to *assume*
that data day Saturday 2026-11-21 existed and was published on Sunday 2026-11-22, and it did —
SitRep **N°191**, now in the series at **11 821 / 5 810** (§8.1). (c) Nyman (2026) puts the median
lag from data date to **public** availability at **two** days, i.e. later than `cut_0 = 5`, not
earlier — and this week's news record supplies two direct illustrations (§3.11): Reuters on
29 November published 12 254 / 6 025, which is data day **27 November**, and AFP on 28 November
published 12 021 / 5 904, which is data day **24 November**. External readers were consistently
holding data **two to four days** old.

**Why 0.25 and not zero.** The data-day reading is, this week, *observed* rather than hypothetical,
and it is what the task's anchor definition points at. A quarter of the weight is enough for that
to move the published headline materially without destroying comparability. Each Monte-Carlo draw
carries **one** cut sequence, so the coherence identities are untouched; the mixture widens the
**lower** tail of `unreported_this_week`.

| reading | cases `unreported_this_week` | deaths |
|---|---|---|
| `cut0_4` (one day earlier still — last vintage's rejected hedge) | 0.942 | 0.729 |
| `cut0_5` (publication, pure) — *directly comparable with every earlier vintage* | **0.905** | **0.645** |
| **base (mixture, 0.75 × 5 + 0.25 × 6)** | **0.896** | **0.627** |
| `cut0_6` (data-day, pure) | 0.860 | 0.557 |

**A structural floor on the headline.** Because the cohort Sunday has **−0.5 days** of delay
available at `cut_0 = 5`, its occurrences cannot be reported at horizon 0 under *any* delay shape.
With this week's occurrence weights that alone bounds `unreported_this_week ≥ 0.1437` on the 0.75
of draws that use `cut_0 = 5` (`_handcheck.json → structural_floor_on_unreported_this_week`;
asserted in the check script). At `cut_0 = 6` no occurrence day is excluded and the floor is zero.
The rest of the headline is the delay distribution.

### 2.4 Horizons

| horizon | horizon_week_ending | cut data day | published | days from anchor | meaning |
|---|---|---|---|---|---|
| 0 | 2026-11-29 | 2026-11-28 | 2026-11-29 | −1 (one day **before** the anchor) | already in the national totals as of the week's end |
| +1 | 2026-12-06 | 2026-12-05 | 2026-12-06 | 7 | late reports arriving in week 49 |
| +2 | 2026-12-13 | 2026-12-12 | 2026-12-13 | 14 | late reports arriving in week 50 |
| +3 | 2026-12-20 | 2026-12-19 | 2026-12-20 | 21 | late reports arriving in week 51 |
| +4 | 2026-12-27 | 2026-12-26 | 2026-12-27 | 28 | late reports arriving in week 52 |

---

## 3. Evidence

All numbers in this section are produced by the frame builder into
`2026-12-01_late-reporting-frame.json`, from in-repo files only.

### 3.1 Daily reconstruction of the cohort week (SitReps N°193–N°199) — a COMPLETE week

| data day | SitRep | new cases | community PM deaths | intra-CTE deaths | day deaths | series Δdeaths | samples analysed | positives | positivity |
|---|---|---|---|---|---|---|---|---|---|
| Mon 2026-11-23 | 193 | 69 | 22 | 13 | 35 | 35 | 505 | 69 | 13.7 % |
| Tue 2026-11-24 | 194 | 66 | 18 | 19 | 37 | 37 | 514 | 66 | 12.8 % |
| Wed 2026-11-25 | 195 | 68 | 25 | 14 | 39 | 39 | 369 | 68 | 18.4 % |
| Thu 2026-11-26 | 196 | 87 | 25 | 10 | 35 | 35 | 750 | 87 | 11.6 % |
| Fri 2026-11-27 | 197 | 78 | 32 | 15 | 47 | 47 | 566 | 78 | 13.8 % |
| Sat 2026-11-28 | 198 | 64 | 21 | 10 | 31 | 31 | 546 | 64 | 11.7 % |
| Sun 2026-11-29 | 199 | 48 | 14 | 12 | 26 | 26 | 419 | 48 | 11.5 % |
| **Total** | | **480** | **157** | **93** | **250** | **250** | **3 669** | **480** | **13.08 %** |

The community / intra-treatment-centre split **closes exactly** against INSP's own stated day total
on **14 of 14** published days across the cohort week and the previous week, and that stated day
total equals the series increment on **13 of those 14** — including **all seven** cohort days. The
single exception is 16 November, in the *previous* week (`frame.death_split_check`).

### 3.2 There is no corpus shortfall at all

Every one of the seven cohort data days is present in the series **and** in the SitRep record, and
each was published at a one-day lag. The only data day missing at the cutoff is **2026-11-30**,
outside the cohort week. This is the first vintage of this note in which the publication component
of the timeliness scorecard is charged at **exactly zero** (§5.4 item 3f), and the first in which
no cohort data day has to be inferred.

### 3.3 The case series is still a **laboratory-result-date** series — and the identity is clean 7/7

On **all seven** cohort data days the rise in the national cumulative confirmed total equals that
day's published national positives **exactly**: 69, 66, 68, 87, 78, 64, 48
(`frame.lab_identity_check`). The cumulative totals INSP states in its own narrative reconcile to
the series with a gap of **zero** on all seven days (`frame.cum_stated_vs_series`). So the case
series is indexed by laboratory **result date**, there is no national aggregation lag to price
separately, and the whole case-side delay is onset → specimen → result.

### 3.4 Magnitude of right-truncation

At `cut_0 = 5` the seven occurrence days have `5.5, 4.5, 3.5, 2.5, 1.5, 0.5, −0.5` days of delay
available; at `cut_0 = 6`, `6.5 … 0.5`. Against the model's marginal case delay CDF (median
**8.41 d**), even the cohort **Monday** has only **31 %** of its eventual confirmations in by the
cut, the Friday **2.5 %**, and the Sunday none. That is why the case headline is near 0.90 whatever
else moves: the arithmetic is driven by a delay whose median is longer than the window.

### 3.5 Is the week faster or slower? — **the laboratory slowed, sharply, and for the first time in three weeks**

Complete week against complete week (the matched-day comparison is identical, because both weeks
publish a testing line on all seven days):

| | samples | positives | samples/day | pooled positivity |
|---|---|---|---|---|
| W47 (16–22 Nov) | 4 239 | 454 | 605.6 | 10.71 % |
| **W48 (23–29 Nov, cohort)** | **3 669** | **480** | **524.1** | **13.08 %** |
| change | | | **−13.45 %** | **+2.37 pt** |

Fewer samples at a *higher* yield is unambiguously slower confirmation — the reverse of the
previous two weeks (+29.2 % then +9.8 % on throughput, with falling positivity). Two cautions are
stated by INSP itself and are why the scorecard charge is discounted: the national sample totals
cover **only the laboratories that transmitted their data**, and confirmed cases nevertheless
**rose** (480 against 454), so part of the fall is a shrinking screening denominator rather than a
slower laboratory. Within the week the daily sample count swings 505, 514, **369**, **750**, 566,
546, 419 — the 26 November figure is explicitly reported as 750 "against 369 the previous day".

### 3.6 Direct measurement of specimen-side right-truncation — **it went the wrong way at the epicentre**

These are the **only** direct measurements of specimen-side right-truncation in the repository
(`frame.lab_pending_counts`), together with the laboratory-functionality counts
(`frame.laboratory_functionality`):

| data day | province | still in process / under analysis at end of day |
|---|---|---|
| 20 Nov (last week's anchor) | Ituri | **0 of 320** — none left in progress |
| 21 Nov | Nord-Ubangi | **35** samples under analysis (reported in a 21–23 November block) |
| 24 Nov | North Kivu | **10 of 251** received (4.0 %) |
| 24 Nov | Ituri | **14 of 15** laboratories active (93 %), the Nizi laboratory disrupted by the security situation |
| 25 Nov | Ituri | **13 of 15** laboratories (86.7 %) — Nizi **and** Lita suspended for the precarious security situation |
| 25 Nov | Bas-Uélé | **37** samples under analysis |
| 25, 26, 29 Nov | Haut-Uélé | **3 of 13** laboratories functional (23 %) |
| 26 Nov | Ituri | **313** received and analysed, **none** left in process |
| 26 Nov | Nord-Ubangi | **21** still under analysis in the health zones (13 at Yakoma, 8 at Wapinda) |
| **27 Nov** | **Ituri** | **65 of 231** samples received still under analysis (**28.1 %**) |
| 27 Nov | North Kivu | **3 of 336** still in progress (0.9 %) |
| 27 Nov | Nord-Ubangi | **9** samples still being transported to the laboratory |
| 28, 29 Nov | Ituri | **15 of 15** laboratories functional (100 %) — the outage was transient |

The epicentre's carry-over went from zero at last week's cut to **28.1 %** at the end of this one,
with one clean day in between; North Kivu is the exception at about 1 %, which is why the regime
charge for this line is +0.013 rather than larger (§5.4 item 3b). The laboratory-network losses to
insecurity were real but **transient** (recovered by 28 November), which is why they carry a
separate, deliberately small charge of +0.004.

### 3.7 Delay-shape evidence on the death channel — **both readings now agree: the queue roughly doubled**

**(a) Little's law on the postponed-burial queue, Ituri only.** The two-province measure used in
previous vintages collapses this week: North Kivu publishes a postponement count on only one cohort
day (28 alerts carried over on 27 November). Ituri publishes **both** a postponement count and a
swab count on four days in each of the two weeks, so an **Ituri-only** depth, built with one
identical rule on both weeks, is the like-for-like measure (`frame.burial_queue_summary.ituri_only`):

| | day | postponed | swabbed | depth (days) |
|---|---|---|---|---|
| W47 | 16 Nov | 14 | 85 | 0.165 |
| | 17 Nov | 25 | 69 | 0.362 |
| | 19 Nov | 14 | 10 | 1.400 |
| | 20 Nov | 14 | 8 | 1.750 |
| | **mean / pooled** | **67** | **172** | **0.919 / 0.390** |
| W48 | 25 Nov | 28 | 9 | 3.111 |
| | 26 Nov | 14 | 17 | 0.824 |
| | 27 Nov | 14 | 5 | 2.800 |
| | 28 Nov | 14 | 56 | 0.250 |
| | **mean / pooled** | **70** | **87** | **1.746 / 0.805** |

The **mean of ratios** says the queue lengthened **+90 %**; the **ratio of sums**, which is not
dominated by one day of collapsed swabbing, says **+106 %**. **For the first time the two readings
agree in direction**, which is what licenses taking the move at close to face value this week
(last week they disagreed by sign and the level was moved only +5 %). The move actually applied is
the **pooled absolute** increase, 0.805 − 0.390 = **+0.415 d**, because an absolute queue increase
is what Little's law delivers; the check script asserts that the parameter move equals it to within
0.02 d and that it is strictly smaller than the mean-of-ratios reading alone would justify.

**(b) Swab throughput, Ituri + North Kivu.**

| | days published | daily values | mean | min |
|---|---|---|---|---|
| W47 (16–22 Nov) | 7 | 138, 144, 16, 12, 67, 5, 57 | **62.7** | 5 |
| W48 (23–29 Nov) | 6 | 42, 77, 9, 17, 84, 56 | **47.5** | 9 |
| change | | | **−24.3 %** (matched days **−25.4 %**) | |

Both weeks swing by an order of magnitude inside the week, which is why the *dispersion* parameter
is left wide (§5.4 item 10) even though the *level* has absorbed this week's news.

**(c) Deaths that can only be attributed retrospectively.** On 27 November Ituri carried out 59 of
81 safe and dignified burials (72 %) with **five** bodies swabbed, 18 securing failures (22 %) and
14 postponements, while North Kivu processed 122 alerts (94 new plus 28 carried over) with 89
burials and 79 swabs and three failures attributed to community resistance and refusal. Tshopo
handled 11 alerts with four swabs. These are the deaths that enter, if at all, by administrative
reconciliation rather than on a laboratory's timetable, and they are priced in `q_deaths`.

### 3.8 Backlog-dump screen — **no flag in either metric**

The screen takes every 1-day case / death increment since 2026-08-01 and flags any cohort-week
value outside mean ± 2 sd (`frame.backlog_dump_screen`). Cases: mean + 2 sd = **105.24**, and the
cohort's maximum is 87 (26 November). Deaths: mean + 2 sd = **55.67**, and the cohort's maximum is
47 (27 November). **No new or reactivated health zone** entered the cumulative table on any cohort
day — INSP states "no new health zone was affected" on each of 23–29 November and the national
count stands unchanged at **69 of 178** zones and **249 of 3 104** areas on all seven days
(`frame.health_zone_events`). (The national count rose from 68/248 to 69/249 at some point on
21–22 November, i.e. inside the *previous* cohort week, not this one.)

### 3.9 Composition of the cohort week — complete weeks, no correction

| week | cases | community PM deaths | `w_pm` | day-total deaths | intra-CTE deaths | `w_cte` |
|---|---|---|---|---|---|---|
| W45 complete | 384 | 119 | 0.3099 | 190 | 71 | 0.3737 |
| W46 complete | 442 | 142 | 0.3213 | 239 | 97 | 0.4059 |
| W47 complete | 454 | 158 | 0.3480 | 241 | 83 | 0.3444 |
| **W48 complete (cohort)** | **480** | **157** | **0.3271** | **250** | **93** | **0.3720** |
| **pooled W47 + W48** | 934 | 315 | **0.3373** | 491 | 176 | **0.3585** |

Two reading notes on the table. The **death** column is INSP's own stated day totals, which exceed
the series by 2 over week 47 (the 16 November discrepancy of §3.1) and match it exactly over
weeks 46 and 48; the shares are unaffected. The **W45** row is built from the six days of that week
that carry a narrative line — 2026-11-02 has no series row and no SitRep — so its case and death
totals sit below the series' week totals (458 / 228) while its shares remain the best available
reading of that week's composition.

**The partial-week correction the previous vintages had to estimate is now measurable, and it was
small.** This same week read Monday-to-Friday only would have given `w_pm` = 0.3315 and
`w_cte` = 0.3679, i.e. corrections of **−0.004** and **+0.004**
(`frame.composition.monfri_vs_complete_W48`) — the same order as, and of the same sign pattern as,
the ±0.008–0.024 corrections the previous vintages applied.

**Cross-checks.** WHO's external situation report reproduces the series' week-46 totals (442 / 239)
and its community / treatment-facility split (142 / 97 → `w_cte` 0.4059) **to the unit**. For
week 45 WHO's 149 / 79 gives `w_cte` = **0.3465** against INSP's **0.3737** — a disagreement that
is **noted, not resolved**, and one reason `w_cte_conc` is not tightened further. The mechanism
behind the post-mortem share remains measured rather than assumed: on 27 November North Kivu's
samples **taken from the dead** were 32.1 % positive (78 samples) against 14.3 % on 217 new samples
from living patients and 44.7 % on 38 re-samples, and INSP records 32 of that day's 47 confirmed
deaths (68.1 %) as community deaths with five of Ituri's 93 admissions already in an advanced phase.

### 3.10 The reporting environment — alerts, contacts, security

- **Alert table.** **North Kivu transmitted no alert data at all on 28 November**: INSP's national
  alert table covers only the six provinces that reported, and the province that notified **26 of
  that day's 64 confirmed cases** contributed nothing to the day's alert, investigation and referral
  picture. It returned on 29 November with **1 666 alerts** (1 621 among the living, 45 among the
  dead) — itself a one-day catch-up. South Kivu was absent from the table on 27 and 29 November.
  Alert volume swung accordingly: 2 380 alerts on 28 November across six provinces (263, 11.1 %,
  validated as suspected cases) against 3 492 on 29 November across seven.
- **Isolation cascade.** About half of investigated suspects are still not transferred: on
  24 November all 3 629 alerts in the seven transmitting provinces were verified and 446 (12.3 %)
  validated and investigated, but only **224 (50.2 %)** were transferred to a transit or treatment
  centre.
- **Contact follow-up — four consecutive days of decline.** The national rate ran **77.6, 85.1,
  82.1, 79.2, 77.6, 74.4, 77.8 %** across 23–29 November, a cohort-week mean of **79.1 %** against
  **80.8 %** the previous week and far below the stated 95 % target; North Kivu was weakest
  throughout (67.8–77.0 %). The denominator swung violently: 46 424 contacts on 25 November to
  35 472 on 26 November (**−23.6 %**, almost entirely Ituri at −40.1 %), then 45 944 to 38 832 on
  29 November with Ituri falling 25 268 → 16 447 (`frame.contact_followup_series`).
- **Point-of-entry and pillar completeness.** 56–100 % by province; Tshopo fell to **56 %** (10 of
  18) by 29 November, Haut-Uélé ran 75–88 %, Bas-Uélé 68–86 %, South Kivu 56 % throughout.
- **Security and stoppage — materially worse.** More than **100 people were killed** in
  late-November attacks across Ituri and North Kivu; fighting between the army and rebels in Ituri
  **during the cohort week** blocked health teams from reaching some communities and left some
  treatment centres short-staffed; staff were evacuated from an Ituri hospital after sheltering
  there three days; and MONUSCO peacekeepers patrolled Bunia and helped health workers with
  transport (Euronews/AFP and AP, both 30 November 2026). The Djugu clashes that began on
  22 November continued, with a response team evacuated after about 48 hours trapped in the Mangala
  health zone (Senego relaying RFI Afrique, 23 November 2026). Two of Ituri's 15 laboratories were
  suspended for insecurity on 25 November; the Iga-Barrière and Avakubi points of control remain
  closed; strike movements persisted at Tchomia and reached Sud-Ubangi's community relays, whose
  "weak upward reporting of community data" INSP lists explicitly.

### 3.11 Independent cross-checks on the series — and a direct illustration of the publication lag

- **Reuters (via Daily Maverick, 29 November 2026)** reports **12 254 confirmed cases and 6 025
  deaths** across eight provinces, attributed to "government data as of Saturday 29 November". That
  pair is the series' **data day 27 November** exactly. **Euronews carrying AFP (30 November)**
  gives the same pair and attributes it correctly to **situation report N°197 of 27 November**.
- **Al Jazeera with AFP (28 November 2026)** gives **12 021 confirmed infections and 5 904 deaths**,
  attributed to data "released on the Thursday, 26 November". That pair is the series' **data day
  24 November** exactly.
- **epiforecasts** (page retrieved 1 December) states **12 021** laboratory-confirmed cases at a
  **24 November** cut-off — the same pair, correctly dated.

So three independent reproductions match the series **to the unit** at two different data days,
while two of them are mis-dated **two to four days toward the present**. That is exactly the
phenomenon Nyman (2026) measured, and it is why the publication reading of the cut (§2.3) is, if
anything, generous rather than conservative.

- **A pending reconciliation is still pending.** *Contagion Live* (22 November 2026), reporting US
  CDC figures as of 17 November, states that DRC **suspected** cases and deaths are "temporarily
  excluded from the official counts pending data standardisation" and that "the totals are therefore
  expected to change". A further week has passed with no revised figure, no size and no date.
- **The Ituri harmonisation has still not been re-applied — twenty-nine days on.** SitRep N°169
  stated a national cumulative of **5 372** deaths on 29 October (+314 on Ituri's harmonised
  database) and N°170 withdrew it to **5 103** the next day. The series has run the
  pre-harmonisation path ever since, to **6 082** (`frame.harmonisation_followup`).
- **Reuters' satellite-cemetery analysis (23 and 29 November 2026)** compares new graves at Bunia's
  three main cemeteries and Mongbwalu's main burial site against a pre-epidemic year and puts excess
  deaths above **1 000** in Bunia by early November against an official Bunia Ebola toll of **707**,
  and 25 % above the official toll at Mongbwalu by August. **This is deliberately not used to size
  anything in this note**: it is evidence about deaths that are probably **never** reported, which
  belongs to the separate permanent under-reporting task, not about deaths reported late.

---

## 4. What the permitted evidence does **not** let me assess

1. **No reporting triangle, and no onset dates at all.** The repository carries cumulative totals by
   report date only. Nothing here lets a delay distribution be *fitted*; it can only be *assembled*
   from cited components and constrained by the reconciliations in §3. **This is also why the
   horizon-0 fraction can never be scored directly** (§8.1).
2. **The onset-vs-report gap cannot be measured on current data.** The only direct measurement is
   Ebengo *et al.*'s, on onsets of 5–25 May 2026 — seven months stale, and from the outbreak's
   early, slower phase. The only current statement about its *trend* is a slide title ("No
   improvement in delay between symptom onset and notification", WHO MSPI deck, epi week 42), which
   gives direction but no magnitude.
3. **The cut convention cannot be settled by evidence.** Both readings are now observed; which one
   answers "reported by `current_week_ending`" is a definition, not a fact. §2.3 argues for the
   publication reading 3:1 and publishes both.
4. **No province-level or health-zone-level delay split.** The composition shares are national; the
   evidence that Ituri and the periphery differ by an order of magnitude in specimen and swab
   turnaround is qualitative, and is carried as dispersion rather than as a mixture over provinces.
5. **The batch channel's size and timing are the weakest quantities in the model.** One observed
   exercise (Ituri, +314 deaths, withdrawn, twenty-nine days silent) and one dated but sizeless
   statement that a standardisation is pending. `q` and `H` are priors informed by those two events
   and the WHO 26 July reconciliation shares, not estimates.
6. **Testing scale-up — and this week scale-DOWN — confounds the delay signal in both directions.**
   Falling throughput at rising positivity could mean a slower laboratory or a smaller screening
   denominator; the published denominators mix new suspects with re-samples and post-mortem swabs,
   and cover only transmitting laboratories, so the two cannot be separated.
7. **The occurrence tilt inside the cohort week is essentially unidentified.** The cohort's own
   daily line runs 69, 66, 68, 87, 78, 64, 48, but it is a *result-date* line whose occurrences
   mostly lie in earlier weeks, so it cannot distinguish a declining epidemic from a laboratory that
   lost a day.
8. **North Kivu's missing alert day cannot be sized.** It is known that the province contributed
   nothing to the 28 November alert table and returned with 1 666 alerts; what share of a cohort's
   detection that displaces into later weeks is a judgement (`q_cases`), not a measurement.
9. **Mobility contributes nothing.** The mirror is 17 weeks stale.

---

## 5. Model

### 5.1 Why an analytic single-week nowcast rather than a fitted triangle

Because no triangle exists (§4.1). The estimator follows the Höhle / an der Heiden formulation —
treat `p_k` as a **right-truncated delay CDF** evaluated at the cut, not as an empirical completion
ratio — with the McGough *et al.* decomposition of occurrence intensity × delay PMF, and the
van de Kassteele shape constraints (unimodal in delay, effectively zero beyond a maximum delay),
which the lognormal components satisfy by construction.

### 5.2 Estimator

Per metric and per Monte-Carlo draw (400 000 draws, seed 20261201):

```
cut_0 ~ 5 with prob 0.75, 6 with prob 0.25        (one cut sequence per draw)
p_k   = (1 - q) * E_u[ F_routine(cut_0 + 7k - u + 0.5) ]  +  q * Hcum_k

unreported_this_week    = 1 - p_0
late_report_fraction_+k = p_k - p_{k-1}
still_unreported_+k     = 1 - p_k
```

with `u = 0 (Mon 2026-11-23) … 6 (Sun 2026-11-29)`, occurrence-day weights `w_u ∝ exp(r u)`, and
the +0.5-day double-interval-censoring continuity correction of Park *et al.* The coherence
identities therefore hold **exactly on every draw** (asserted at `atol = 1e-9` inside the model);
the published numbers are **marginal quantiles** of that joint distribution.

Two channels are mixed. `F_routine` is the routine surveillance pathway. `q` is the share of the
eventually-reported cohort that reaches the national total only through DHIS2 cleaning /
provincial reconciliation — a **batch** channel with no mass at lag 0 and its own weekly timing
`H` over (+1, +2, +3, +4, >+4). The Research Square preprint's finding that sixteen multi-day
reporting intervals carried 42 % of cumulative reported case growth, and ECDC's note that DRC's
figures are under continuous review and harmonisation, are the best external evidence that such a
channel is real at this scale.

### 5.3 Routine delay distributions

**Cases** — a mixture of a living channel and a post-mortem channel, weighted by `w_pm`:

- living: onset → specimen (lognormal, median anchored at **4.4 d**, log-sd 0.19, clipped to the
  NEJM 95 % CrI on the median **[3.0, 7.8]**, component sd-log U(0.72, 1.05) so the component mean
  sits near the NEJM mean of 7.4 d), convolved (Fenton–Wilkinson) with specimen → national count
  (median U(0.55, 1.80) d, sd-log U(0.55, 1.05));
- post-mortem: onset → death (median U(7.2, 9.6) d, sd-log U(0.45, 0.75) — **biological, and the one
  component NOT scaled by the regime factor**), convolved with death → post-mortem result.

**Deaths** — a mixture weighted by `w_cte`:

- intra-treatment-centre: death → report, median U(0.35, 1.00) d — same-day to next-day, because
  the community / intra-CTE split closes against INSP's own stated day total on **14 of 14**
  published days and matches the series increment on all **seven** cohort days;
- community: death → post-mortem result, median **U(2.30, 5.90) d**, sd-log **U(0.80, 1.38)** — the
  shared physical channel, slowed by the pooled absolute queue increase (§3.7a).

All reporting-side medians are multiplied by a **system-wide timeliness regime factor**
`g ~ LogNormal(0.054, 0.150)` clipped to [0.68, 1.50] (median **1.056**, 90 % 0.825–1.352). The
onset→death component is excluded from `g` because it is biology, not reporting.

### 5.4 The judgement calls, and what each rests on

Every entry below is a named `PARAMS` key in the model script carrying its justification string and
its 2026-11-24 value; the isolated effect of each is the corresponding `*_as_prev` scenario in §9.

| # | parameter | 11-24 → **12-01** | rests on | isolated effect (median) |
|---|---|---|---|---|
| 1 | `cut0_offset_days` / **`cut0_plus1_prob`** | 5 / — → **5 / 0.25** | §2.3. The cut stays the publication reading and is now **observed on both sides**; last week's downward mixture is **dropped** because the ex-post test vindicates the convention (§8.1); 0.25 goes to the data-day reading, which is this week directly observable and is what the task's anchor definition selects. **Still the largest single judgement of the vintage** | base 0.896 / 0.627 against pure-5 0.905 / 0.645 and pure-6 0.860 / 0.557 |
| 2 | `occurrence_tilt_r_mean` | 0.000 → **+0.002** | four complete-week readings, all ≥ 0: W48/W47 cases **+0.00796**/day and deaths **+0.00643**/day; W47/W46 cases **+0.00383**/day and deaths **exactly 0**. Mean +0.0046/day. Against that, epiforecasts' latest growth-rate posterior is **−0.006 to +0.003**/day at 30 %, centred slightly below zero — and that is latent-infection growth, which is nearer the quantity needed. +0.002 sits between them | cases 0.896 → 0.897 at the W48/W47 reading, 0.895 at the epiforecasts reading |
| 3 | `regime_log_mean` | +0.008 → **+0.054** | a named **scorecard** that sums exactly to the value (asserted in the check script), and for the first time **every line is non-negative**: testing **+0.009** (−13.45 % throughput with +2.37 pt positivity, §3.5; sized as ln(605.6/524.1) = 0.145 × the laboratory step's ~15 % share of the ~8-day case delay ≈ +0.022, discounted for partial laboratory coverage and the fact that cases rose anyway); **measured specimen pending +0.013** (Ituri 0 of 320 → 65 of 231 = 28.1 %, §3.6, reversing last week's −0.014); **laboratory network lost to insecurity +0.004** (Nizi and Lita suspended, Ituri 13 of 15 mid-week, but back to 15 of 15 by 28 November — transient, hence small); **alert table and investigation +0.010** (North Kivu off the table entirely on 28 November while notifying 26 of 64 confirmations; South Kivu absent twice; the isolation cascade still at 50.2 %); **contact follow-up +0.006** (four consecutive days of decline to 74.4 %, mean 79.1 % against 80.8 %, denominator −23.6 % in a day); **publication and ingestion 0.000** (no corpus shortfall at all, §3.2); **security and stoppage +0.012** (§3.10). **This is the largest parameter move of any vintage of this note** | cases 0.888 → 0.896 and deaths 0.618 → 0.627 against `regime_at_zero` |
| 4 | `regime_log_sd` | 0.150 → **unchanged** | two arguments that cancel: narrower because the indicators now point the **same** way, wider because each swings violently inside the week (Ituri pending 0 then 65 of 231 on consecutive days; swabs 42, 77, 9, 17, 84, 56; contact denominator −23.6 % in a day) | — |
| 5 | `w_pm_mean` | 0.341 → **0.334** | complete-week reading 157/480 = **0.3271**, pooled W47+W48 **0.3373**, W47 0.3480, W46 0.3213. Set between the cohort and pooled readings, a little above the midpoint because the two most recent complete weeks are both above 0.32. Lower `w_pm` is a marginally **faster** setting for cases | cases 0.897 at the previous value |
| 6 | `w_pm_conc` | 22 → **26** | **tightened**: a complete seven-day week on 480 cases with no partial-window correction to estimate, and four consecutive complete weeks spanning only 0.3099–0.3480 | narrows the case band slightly |
| 7 | `w_cte_mean` | 0.378 → **0.368** | complete-week reading 93/250 = **0.3720**, pooled **0.3585**, W47 0.3444, W46 0.4059. Set between the cohort and pooled readings. Lower `w_cte` is a marginally **slower** setting for deaths | deaths 0.623 at the previous value |
| 8 | `w_cte_conc` | 15 → **17** | **tightened**, same reason; not further, because the daily readings span 0.286–0.514 and WHO's own week-45 split disagrees with INSP's by 2.7 pt while an 18 November WHO press conference is reported putting `w_cte` near 0.33 | — |
| 9 | `death_to_pm_result_median` | U(2.05,5.30) → **U(2.30,5.90)** | central anchor 3.675 → **4.100 d (+11.6 %)**, the **pooled absolute** Ituri queue increase (0.805 − 0.390 = +0.415 d) added to the anchor. Taken near face value because for the first time **both** queue readings agree in direction (+90 % and +106 %), corroborated by swab throughput −24.3 % (§3.7) | deaths 0.613 at the previous value (with item 10) |
| 10 | `death_to_pm_result_sdlog` | U(0.80,1.38) → **unchanged** | the reason it was widened (the two readings disagreeing) has gone, which argues for narrowing; the reason it was wide before that — an order-of-magnitude swing in daily swab throughput within one week — has not. The two cancel, and this week's news is placed in the **level** | — |
| 11 | `q_cases_mean` | 0.150 → **0.158** | UP: **North Kivu contributing nothing to the national alert table on 28 November** while notifying 26 of that day's confirmations, then returning with a 1 666-alert catch-up; Haut-Uélé at 3 of 13 laboratories; Ituri's pending back to 28.1 %; health teams reported blocked from some Ituri communities **during the cohort week**; the still-unresolved data standardisation. DOWN, unchanged: no new or reactivated zone 7/7, laboratory identity 7/7, stated cumulative reconciling 7/7, no dump-screen exceedance. Upper anchor unchanged (WHO 26 July: 272 of 839 cases = 32.4 %) | cases `still_+4` 0.079 at the previous value |
| 12 | `q_deaths_mean` | 0.212 → **0.218** | the channel's **size** grew again while its **delivery** stayed at zero: twenty-nine days of silence after the withdrawn Ituri exercise, against a queue that doubled, swab throughput down a quarter, and Ituri swabbing five bodies against 81 burial alerts on 27 November. The Reuters cemetery analysis points the same way but is **excluded** because it concerns never-reported deaths (§3.11). Upper anchor unchanged (WHO 26 July: 174 of 470 deaths = 37.0 %) | deaths 0.624 / `still_+4` 0.095 at the previous value |
| 13 | `H_cases` | (0.28,0.27,0.16,0.10,0.19) → **(0.26,0.26,0.17,0.11,0.20)** | 0.03 moved **back out** of +1 and +2, undoing last week's move for the reason that justified it: the fast catch-up route was "demonstrably clear" because the epicentre's backlog was empty; it is not clear now (Ituri 65 of 231, two laboratories suspended mid-week, teams blocked, Haut-Uélé 3 of 13, Bas-Uélé 37, Nord-Ubangi in transport). North Kivu's near-zero carry-over is why the move is only 0.03 | cases `still_+4` 0.079 at the previous value |
| 14 | `H_deaths` | (0.12,0.18,0.19,0.14,0.37) → **(0.11,0.17,0.19,0.14,0.39)** | 0.02 moved **back into** >+4, reversing last week's 0.02 out of it. That move rested on a single dated statement that a standardisation was under way; a week later there is still no revised figure, no size and no date, the Ituri exercise is twenty-nine days silent, and the stock of never-swabbed deaths grew again | deaths `still_+4` 0.093 at the previous value |
| — | every remaining parameter (`case_onset_to_specimen_*`, `case_specimen_to_count_*`, `onset_to_death_*`, `cte_death_to_report_*`, `regime_clip`, `q_cases_conc`, `q_deaths_conc`, `occurrence_tilt_r_sd`) | **unchanged** | their anchors (NEJM, Ebengo, Nash *et al.*, WHO) did not move, and the WHO briefing deck's own slide title says the onset→notification delay showed **no improvement**, so the anchors stay pinned to their citations and the week's movement is carried by the regime factor. `case_specimen_to_count_sdlog` is held **deliberately**: the dispersion across provinces (about 1 % in North Kivu against 28 % in Ituri in the same week) is as wide as it has ever been | — |

### 5.5 Calibration

**(a) Against the NEJM onset→sample statistic.** The living channel's onset→specimen median draws
to **4.64 d** (NEJM point 4.8, 95 % CrI 3.5–7.8) — up from 4.44 last week purely because of the
regime factor. The *pooled* case-side onset→specimen quantity, which mixes in the post-mortem
channel's whole onset-to-death interval, is necessarily longer and must not be compared with 4.8
directly.

**(b) Against this outbreak's own direct onset→REPORT measurement.** Ebengo *et al.*'s
Gamma(5.335, 0.620) has mean **8.605 d**, median **8.074 d**. The model's marginal case delay has
median **8.41 d** — **0.33 d slower**, where last week it agreed to 0.05 d. That gap is *intended*:
every measured indicator of reporting timeliness deteriorated this week, Ebengo's measurement is on
May onsets from the outbreak's early phase, and WHO's own briefing deck says the onset→notification
delay has shown **no improvement** since. The check script asserts that the model is now slower than
the Ebengo median and still within 1 d of it. The two still differ in shape: the model's body is
slower in the first days (CDF at 3.5 d: 0.159 vs 0.049) and its tail fatter (at 14.5 d: 0.739 vs
0.928). Taking the gamma literally is the **`ebengo_shape`** scenario of §9 (headline **0.951**,
`still_+4` **0.026**): more missing now, recovered faster.

**(c) Against the external delay range.** The model's case marginal (median 8.41 d) sits between
epiforecasts' Isiro-based ~4 d prior and Akhmetzhanov *et al.*'s 11.6 d mean for North Kivu
2018–19 / Tariq *et al.*'s terminal 11.9 d — inside the DRC-EVD literature range, nearer its slow
end, which is where a system with a province missing from its alert table and an epicentre at 28 %
carry-over belongs.

**(d) Deaths.** Marginal median **2.10 d** (last week 1.81) — same-day/next-day treatment-centre
deaths mixed with a community post-mortem channel whose central anchor is now 4.10 d. Of the deaths
announced in the cohort week, the model implies about **39 %** occurred in that same week (97.8 of
the 250 announced deaths in §7's central row = 39.1 %), against 38.3 % a week ago.

**(e) Order-of-magnitude check on the >+4 death mass.** The model puts **9.7 %** of a week's
eventual deaths beyond four weeks. Applied to the 6 082 confirmed deaths accumulated over the
epidemic's ~28.4 weeks, that is ≈ **590** deaths nationally arriving after four weeks. The withdrawn
Ituri exercise alone would have delivered **314**, and Ituri is ~69 % of the burden. So the >+4 mass
is of the same order as what one observed exercise implies — which is why §11 again ranks the batch
channel high and why `big_batch` (`still_+4` = 0.162) remains the relevant upside scenario.

### 5.6 An independent hand-check of the headline

`_handcheck.py` reproduces every `p_k` from three quantities only — the tabulated marginal delay
CDF, the cut, and `q`/`H` — using **log-linear interpolation** rather than the model's own
lognormal evaluation, i.e. a different numerical route. Because `cut_0` is a mixture, the
comparison is against the model's **pure-cut re-runs** (a mixture's median is not the mixture of
medians). For `cut_0 = 5`:

| occurrence day *u* | Mon 0 | Tue 1 | Wed 2 | Thu 3 | Fri 4 | Sat 5 | Sun 6 |
|---|---|---|---|---|---|---|---|
| delay available (d) | 5.5 | 4.5 | 3.5 | 2.5 | 1.5 | 0.5 | **−0.5** |
| `F(t)` cases | 0.3141 | 0.2383 | 0.1594 | 0.0841 | 0.0254 | 0.0008 | **0** |
| `F(t)` deaths | 0.7434 | 0.6966 | 0.6356 | 0.5521 | 0.4230 | 0.1471 | **0** |
| weight `w_u` | 0.1420 | 0.1423 | 0.1426 | 0.1429 | 0.1431 | 0.1434 | 0.1437 |

Cases: weighted sum **0.1170**, × (1 − q = 0.842) = **0.0985** against the model's pure-cut median
`p_0` of **0.0946** — a Jensen gap of 0.004, well inside the 0.02 tolerance. Deaths:
0.4558 × 0.782 = **0.3565** against **0.3548**. Every one of the **twenty** `p_k` values (two
metrics × five horizons × two cut readings) reproduces within **0.0088**
(`2026-12-01_late-reporting-handcheck.json`), and the check script asserts it.

---

## 6. Results

### 6.1 Cumulative reported share of the week-48 cohort, `p_k` (medians)

| series | p_0 | p_+1 | p_+2 | p_+3 | p_+4 |
|---|---|---|---|---|---|
| cases | 0.104 | 0.509 | 0.748 | 0.861 | 0.920 |
| deaths | 0.373 | 0.694 | 0.795 | 0.861 | 0.903 |

### 6.2 The conditional weekly delay PMF (this *is* the delay distribution)

Mass of the eventually-reported cohort by the reporting week in which it arrives:

| metric | in-week (lag 0) | +1 | +2 | +3 | +4 | >+4 |
|---|---|---|---|---|---|---|
| **cases** | 0.104 | **0.400** | 0.234 | 0.111 | 0.056 | 0.080 |
| **deaths** | **0.373** | 0.314 | 0.094 | 0.059 | 0.035 | 0.097 |

Read across: a case cohort is **front-loaded into +1 and +2** (0.634 of everything between them) and
is 92 % complete by +4; a death cohort is **bimodal** — a large same-week mass from
treatment-centre deaths, then a +1 spike from the burial channel, then a long administrative tail
that is **thicker than last week** (0.097 against 0.086).

### 6.3 Deliverable fractions — medians and 90 % intervals (full 10 %…90 % bands in the CSV)

**Cases**

| quantity | horizon | median | 90 % interval |
|---|---|---|---|
| `unreported_this_week` | 0 | **0.896** | 0.810 – 0.948 |
| `late_report_fraction` | +1 (w/e 2026-12-06) | 0.400 | 0.323 – 0.475 |
| `late_report_fraction` | +2 (w/e 2026-12-13) | 0.234 | 0.176 – 0.296 |
| `late_report_fraction` | +3 (w/e 2026-12-20) | 0.111 | 0.073 – 0.160 |
| `late_report_fraction` | +4 (w/e 2026-12-27) | 0.056 | 0.032 – 0.092 |
| `still_unreported_fraction` | +1 | 0.491 | 0.365 – 0.614 |
| `still_unreported_fraction` | +2 | 0.252 | 0.165 – 0.354 |
| `still_unreported_fraction` | +3 | 0.139 | 0.078 – 0.217 |
| `still_unreported_fraction` | +4 | **0.080** | 0.038 – 0.142 |

**Deaths**

| quantity | horizon | median | 90 % interval |
|---|---|---|---|
| `unreported_this_week` | 0 | **0.627** | 0.472 – 0.754 |
| `late_report_fraction` | +1 (w/e 2026-12-06) | 0.314 | 0.214 – 0.399 |
| `late_report_fraction` | +2 (w/e 2026-12-13) | 0.094 | 0.051 – 0.159 |
| `late_report_fraction` | +3 (w/e 2026-12-20) | 0.059 | 0.026 – 0.127 |
| `late_report_fraction` | +4 (w/e 2026-12-27) | 0.035 | 0.012 – 0.094 |
| `still_unreported_fraction` | +1 | 0.306 | 0.171 – 0.466 |
| `still_unreported_fraction` | +2 | 0.205 | 0.100 – 0.350 |
| `still_unreported_fraction` | +3 | 0.139 | 0.061 – 0.262 |
| `still_unreported_fraction` | +4 | **0.097** | 0.039 – 0.201 |

**How each CSV value is produced.** `unreported_this_week` is the 5th…95th percentile of
`1 − p_0` over the 400 000 draws; `late_report_fraction` at +k of `p_k − p_{k−1}`;
`still_unreported_fraction` at +k of `1 − p_k`. Percentiles are taken marginally and then forced
non-decreasing across the 19 levels (`np.maximum.accumulate`), which changes nothing at this sample
size but guarantees the ordering requirement exactly. Written to 3 decimals.

**Median coherence.** Σ late + `still_+4` − `unreported_this_week` = **−0.015** for cases and
**−0.028** for deaths. Quantiles do not add, so a small negative residual is expected and is the
right sign (the sum of marginal medians of positively-dependent positive parts understates the
median of their sum). The identities hold **exactly on every draw** (§5.2) and `still_unreported`
is non-increasing in k and ≤ `unreported_this_week` at **every one of the 19 quantile levels** —
asserted 152 times in the check script.

---

## 7. Implied late counts (context only — the deliverable is fractions)

**This section is simpler and more reliable than in any previous vintage, because the cohort week is
complete.** The volume announced in reporting week 48 is read straight off the series:
12 366 − 11 886 = **480 cases** and 6 082 − 5 832 = **250 deaths**. No completion rule is estimated.

Deconvolving the announced total to the occurrence cohort with the PMF of §6.2
(`announced = C · Σ_j f_j e^{−ρ j}`, the >+4 mass placed at 5.5 weeks) at the model's own weekly
growth rate ρ = 7 × 0.002 = 0.014:

| metric | implied cohort | in-week | +1 | +2 | +3 | +4 | >+4 | late total (+1…+4) |
|---|---|---|---|---|---|---|---|---|
| cases | **500** | 52 | 200 | 117 | 56 | 28 | 40 | **401** |
| deaths | **262** | 98 | 82 | 25 | 15 | 9 | 25 | **132** |

At the metric-specific complete-week tilts instead (ρ = +0.0557 / +0.0450 per week) the cohorts are
539 and 273; at exactly flat growth, 487 and 257. Every split scales by the same factor.
**Nothing in the published CSV depends on any of this**; the fractions come from the delay
distribution and the cut.

**Queue cross-check.** On the one cohort day where both main provinces publish a swab count
(27 November), 32 community post-mortem confirmations accompanied 84 bodies swabbed, a yield of
**0.381** confirmations per body. Ituri's own postponed-burial queue averaged **17.5** bodies a day
across the four days it published both figures, which at that yield carries an expected **6.7**
confirmed deaths a day — **2.7 %** of the week's 250 deaths, from one province's visible queue
alone. That is the same order as the model's +1 death mass, which is reassuring rather than
decisive; the national queue is larger, since North Kivu published a postponement count on only one
cohort day (28 alerts carried over).

---

## 8. Comparison with the 2026-11-24 vintage, and what changed

### 8.1 What the series has since revealed — five ex-post tests

1. **The cut convention is vindicated — directly this time.** Last week's corpus ended at data day
   2026-11-20 and the model had to *assume* that data day Saturday **2026-11-21** existed and was
   published on Sunday **2026-11-22**. It did: SitRep **N°191**, published 2026-11-22, now in the
   series at **11 821 / 5 810** (`frame.expost.cut_test`). Data days 2026-11-22 and 2026-11-23 also
   arrived on schedule (N°192 and N°193, published 11-23 and 11-24). **The 0.12 of weight that
   vintage placed on the anchor-literal reading `cut_0` = 4 was therefore unnecessary, and that
   mixture is dropped here.** Three vintages have now made this inference and all three were right.
2. **The week-47 cohort filled in slightly ABOVE projection on cases and almost exactly on deaths.**
   Last week's 7-day-equivalent announced projection was **442.0 cases / 240.1 deaths**; the
   realised complete week 47 is **454 / 239**, errors of **−2.65 %** and **+0.46 %**. Its completion
   rule (0.7467 / 0.7580 Mon→Fri) was a little high for cases against the realised **0.7269** and
   almost exact for deaths against **0.7615**. The six-week rule would have given +2.30 % / +5.00 %
   and the flat 5/7 rule +1.76 % / +6.61 %, so the two-week rule remained the best of the three.
3. **No revision anywhere.** Every week-47 data day quoted by the previous vintage is unchanged
   (`frame.expost.w47_restatement_check`), and WHO's week-46 total still agrees with the series to
   the unit. The assumption that the series is not restated continues to hold.
4. **The batch channel did not fire.** The Ituri harmonisation is now **twenty-nine** days
   un-reapplied and no cohort-week increment approaches the dump screen in either metric. Last
   week's 0.02 relaxation of `H_deaths` out of >+4, made on a single dated statement, has not been
   rewarded, and it is put back.
5. **The horizon-0 fraction still cannot be scored directly, and never will be.** It is a fraction
   of the W48 cohort **by onset / date of death**, and the repository has no occurrence-date data at
   all (§4.1). Only the auxiliary quantities above are observable.

### 8.2 Architecture check

Resetting **every** parameter to its 2026-11-24 value (`ALL_as_prev`, 120 000 draws; the new
`cut0_plus1_prob` resets to 0, which is exactly that vintage's convention once its own disproved
downward mixture is removed) reproduces cases **0.898 / 0.072** and deaths **0.618 / 0.086**
against the 2026-11-24 published `cut0_5_pure` of **0.898 / 0.072** and **0.617 / 0.085** — within
Monte-Carlo noise (≤ 0.001). The machine is unchanged; everything below is parameters.

### 8.3 Side by side, and what moved

| series | p_0 | +1 | +2 | +3 | +4 | >+4 | `unreported_this_week` | `still_+4` |
|---|---|---|---|---|---|---|---|---|
| cases, 2026-11-24 published (mixture on 4) | 0.097 | 0.414 | 0.243 | 0.110 | 0.053 | 0.072 | 0.903 | 0.072 |
| cases, 2026-11-24 at **`cut_0`=5 pure** | 0.102 | — | — | — | — | 0.072 | 0.898 | 0.072 |
| cases, this vintage at **`cut_0`=5 pure** (matched) | 0.095 | — | — | — | — | 0.081 | **0.905** | **0.081** |
| **cases, this vintage, published (mixture on 6)** | **0.104** | 0.400 | 0.234 | 0.111 | 0.056 | **0.080** | **0.896** | **0.080** |
| deaths, 2026-11-24 published | 0.372 | 0.337 | 0.090 | 0.054 | 0.032 | 0.086 | 0.628 | 0.086 |
| deaths, 2026-11-24 at **`cut_0`=5 pure** | 0.383 | — | — | — | — | 0.085 | 0.617 | 0.085 |
| deaths, this vintage at **`cut_0`=5 pure** (matched) | 0.355 | — | — | — | — | 0.098 | **0.645** | **0.098** |
| **deaths, this vintage, published (mixture on 6)** | **0.373** | 0.314 | 0.094 | 0.059 | 0.035 | **0.097** | **0.627** | **0.097** |

**Decomposition of the moves.**

- **Cases, 0.903 → 0.896 (−0.007), but +0.007 at a matched cut.** At a matched pure `cut_0 = 5` the
  case headline rises 0.898 → **0.905**, essentially all of it the regime factor (+0.054 in log
  terms is worth +0.008 on the headline, `regime_at_zero` = 0.888); the slightly lower `w_pm` and
  the slightly larger `q_cases` roughly cancel. The published fall is then the **cut mixture**,
  which is worth −0.009. `still_+4` rises 0.072 → 0.080, from the slower burial channel feeding the
  case post-mortem leg, the larger `q_cases` and the 0.03 of `H_cases` moved back out of +1/+2.
- **Deaths, 0.628 → 0.627 (−0.001), but +0.028 at a matched cut.** At a matched cut the death
  headline rises 0.617 → **0.645**: about +0.014 from the slower burial channel (§5.4 item 9;
  `death_pm_no_queue_move` = 0.613), about +0.009 from the regime, about +0.004 from the lower
  `w_cte` and about +0.003 from the larger `q_deaths`. The cut mixture then takes −0.018.
  `still_+4` rises 0.086 → 0.097, almost all of it `H_deaths` moving back into >+4 and the larger
  `q_deaths`.
- **The case interval widened and the death interval widened**: cases 90 % band 0.123 → 0.138 wide,
  deaths 0.260 → 0.282. The cut mixture and the slower, still-wide burial channel both add width;
  the two tightened concentration parameters (`w_pm_conc` 22 → 26, `w_cte_conc` 15 → 17) remove a
  little, but much less.

---

## 9. Sensitivity (`2026-12-01_late-reporting-sensitivity.json`, 120 000 draws per scenario)

`unreported_this_week` / `still_unreported_+4`, medians:

| scenario | cases | deaths |
|---|---|---|
| **base (published)** | **0.896 / 0.080** | **0.627 / 0.097** |
| `cut0_5_pure` — publication reading alone, **matched to every earlier vintage** | 0.905 / 0.082 | 0.645 / 0.097 |
| `cut0_6_pure` — data-day reading alone | 0.860 / 0.078 | 0.557 / 0.096 |
| `cut0_4_pure` — one day earlier still (last vintage's rejected hedge) | 0.942 / 0.086 | 0.729 / 0.099 |
| `cut0_plus1_prob_half` — equal weight on the two conventions | 0.884 / 0.079 | 0.604 / 0.097 |
| `fast_cases` — onset→specimen median × 0.75 | 0.870 / 0.073 | — |
| `slow_cases` — onset→specimen median × 1.25 | 0.916 / 0.090 | — |
| `slow_aggregation` — specimen→count median U(0.80, 2.40) | 0.910 / 0.082 | — |
| `no_batch` — `q = 0` on both metrics | 0.876 / 0.058 | 0.521 / 0.021 |
| `big_batch` — `q_cases` 0.30, `q_deaths` 0.40 | 0.914 / 0.098 | 0.715 / 0.162 |
| `q_deaths_at_harmonisation_rate` | — | 0.561 / 0.051 |
| `q_deaths_at_who_upper_anchor` (174/470 = 37.0 %) | — | 0.701 / 0.152 |
| `flat_growth` — no tilt uncertainty at all | 0.895 / 0.080 | 0.626 / 0.097 |
| `tilt_W48_vs_W47_cases` (+0.00796/day) / `..._deaths` (+0.00643) | 0.897 / 0.897 | 0.629 / 0.629 |
| `tilt_W47_vs_W46_cases` (+0.00383/day) | 0.896 | 0.628 |
| `tilt_epiforecasts_latest` (−0.0015/day) | 0.895 | 0.625 |
| `tilt_intraweek_reported_line` (−0.03618/day, the OLS log-linear slope of the cohort's own daily confirmation line 69, 66, 68, 87, 78, 64, 48) | 0.888 / 0.080 | 0.612 / 0.097 |
| `tilt_intraweek_reported_deaths` (−0.03782/day, the same slope on the daily death line) | 0.888 / 0.080 | 0.612 / 0.097 |
| `regime_at_zero` — no regime move at all | 0.888 / 0.076 | 0.618 / 0.095 |
| `regime_lab_lines_only` (+0.026, the three laboratory scorecard lines) | 0.892 / 0.078 | 0.622 / 0.096 |
| `regime_as_prev` (+0.008) | 0.889 / 0.077 | 0.619 / 0.095 |
| `w_pm_as_prev` (0.341) | 0.897 / 0.081 | — |
| `w_cte_as_prev` (0.378) | — | 0.623 / 0.097 |
| `q_as_prev` (0.150 / 0.212) | 0.895 / 0.079 | 0.624 / 0.095 |
| `H_as_prev` | 0.896 / 0.079 | 0.627 / 0.093 |
| `death_pm_as_prev` / `death_pm_no_queue_move` | 0.896 / 0.076 | 0.613 / 0.093 |
| `conc_as_prev` (`w_pm_conc` 22, `w_cte_conc` 15) | 0.896 / 0.080 | 0.627 / 0.097 |
| **`ALL_as_prev` — architecture check** | **0.898 / 0.072** | **0.618 / 0.086** |
| `death_pm_queue_ratio_meanratio` — the queue as a +90 % RATIO move | 0.897 / 0.107 | 0.688 / 0.128 |
| `death_pm_queue_ratio_pooled` — the queue as a +106 % RATIO move | 0.897 / 0.112 | 0.696 / 0.134 |
| `w_pm_at_cohort_reading` (0.3271) / `w_pm_at_pooled_reading` (0.3373) | 0.895 / 0.896 | — |
| `w_cte_at_cohort_reading` (0.3720) / `w_cte_at_pooled_reading` (0.3585) | — | 0.625 / 0.630 |
| `w_cte_at_who_two_thirds` (0.333) | — | 0.639 / 0.098 |
| `ebengo_shape` — this outbreak's own onset→report gamma, taken literally | 0.951 / 0.026 | — |

**What the table says.** The published case headline is robust to everything except the cut
convention and the case delay *shape*: the whole parameter set, unwound one at a time, moves it by
at most 0.009, while the cut spans 0.860–0.942 and `ebengo_shape` reaches 0.951. The death headline
is more parameter-sensitive — the batch channel alone spans 0.521–0.715 and the burial-channel
reading 0.613–0.696 — but the cut is again the single widest lever (0.557–0.729). `still_+4` is
governed almost entirely by `q`, `H` and the burial channel: zero batch channel takes the death
figure to 0.021, the WHO upper anchor to 0.152, and reading the queue as a ratio rather than an
absolute move to 0.134.

---

## 10. Self-check

`2026-12-01_late-reporting-check.py` runs **1 914 assertions; 0 failures**. In summary:

- **Frame re-derived independently** from the processed CSV: `current_week_ending` = 2026-11-29 (a
  Sunday, ISO week 48), cohort Monday 2026-11-23, `anchor_date` = 2026-11-29 (a **Sunday**, day 6,
  equal to the week end), anchor 12 366 / 6 082, `cut_0` = 5 on the publication rule with cut data
  day 2026-11-28 **observed in the series and published 2026-11-29**, the data-day reading exactly
  one day later and published 2026-11-30, and the realised mixture weight matching its 0.25 target.
- **Completeness**: all seven cohort data days present in the series and in the SitRep record, with
  SitRep numbers exactly 193–199 and no missing day.
- **Right-truncation**: the structural floor equals the cohort Sunday's occurrence weight at
  `cut_0` = 5 and is zero at `cut_0` = 6, with both published headlines above the mixture-weighted
  floor.
- **Counts**: cohort week 480 / 250; previous complete week 454 / 239; W46 442 / 239; WHO's week-46
  total still agrees with the series to the unit.
- **Series integrity**: monotone in cases throughout; no row with one metric only; eight past data
  days (including the previous vintage's anchor 11 762 / 5 775) unchanged; last date 2026-11-29.
- **Reconciliation**: the death split closes 14/14 and matches the series on 13 of 14 with all seven
  cohort days among them; the laboratory identity holds 7/7 with positives 69/66/68/87/78/64/48; the
  stated cumulative reconciles to the series with zero gap on all seven days.
- **Dump screen**: no exceedance in either metric; no health-zone entry or reactivation inside the
  cohort week and the 69/249 counts unchanged on all seven days.
- **Burial channel**: the Ituri-only queue is measured on four days in each week; cohort mean 1.746
  and pooled 0.805 against 0.919 and 0.390, **both larger**; throughput 47.5 against 62.7 (−24.3 %,
  matched −25.4 %); the burial median move equals the pooled absolute queue increase to within
  0.02 d and is strictly smaller than the mean-of-ratios reading alone would justify.
- **Pending and laboratory functionality**: Ituri 65 of 231 (28.1 %) on 27 November and 0 of 313 on
  26 November; North Kivu 3 of 336 and 10 of 251; Bas-Uélé and Nord-Ubangi present; Ituri 14/15,
  13/15 then **15/15** (the outage was transient); Haut-Uélé 3 of 13 throughout.
- **Contact follow-up**: seven cohort days parsed, mean 79.1 % against 80.8 %, four consecutive days
  of decline present, no day meeting the 95 % target.
- **Publication**: lag 1 on 67 of 68 with the single 2026-10-11 exception; the cut day published on
  the week end; the anchor published **after** it; the corpus shortfall exactly the single day
  2026-11-30.
- **Ex-post**: data day 2026-11-21 published 2026-11-22 as SitRep N°191 at 11 821 / 5 810; realised
  complete week 47 = 454 / 239 with Mon→Sat share 0.857 and Mon→Fri 0.727; the previous vintage's
  two-week-rule errors −2.65 % / +0.46 %.
- **CSV**: header byte-identical to the required schema and to the previous vintage's; 18 rows in
  the same order; `forecast_date` / `anchor_date` / `current_week_ending` / `country` correct on
  every row; the 18 (metric, quantity, horizon) keys exactly as required; `horizon_week_ending`
  equal to the four run-parameter Sundays and each a Sunday; every value in [0, 1] and written to
  3 decimals; the 19 quantiles ascending on every row; the median identity residual within 0.035 and
  of the right sign; `still_unreported` non-increasing in k and ≤ `unreported_this_week` at every
  quantile level; medians agreeing with the diagnostics.
- **Model internals**: coherence re-asserted on 40 000 fresh draws; `ncdf` against six closed-form
  normal values to 1e-10; `gammainc_lower` against the exponential and error-function special cases
  to 2e-9; the hand-check reproducing all twenty `p_k` within 0.0088 by a different numerical route;
  the base case lying between the two pure-cut readings.
- **Provenance and process**: every `PARAMS` entry carries a justification and its 2026-11-24 value;
  the regime scorecard sums exactly to `regime_log_mean` with **every line non-negative**, the
  publication line exactly zero and the central move below half of the regime's own standard
  deviation; the calibration anchors inside their published intervals with the case delay now
  **slower** than the Ebengo median; mobility staleness established; no `prior_forecasts` mount;
  the architecture check reproducing the 2026-11-24 `cut0_5_pure` medians.

---

## 11. Main uncertainties, ranked

1. **The cut convention — still at the top, but now a pure definition.** `cut_0` = 5 or 6 is worth
   0.045 on the case headline and 0.088 on deaths, larger than every parameter in the model put
   together. Unlike last week, no evidence can settle it: both days are observed, and the question
   is what "reported by the week end" means. A reader who wants the publication reading alone should
   use `cut0_5` (cases 0.905, deaths 0.645); one who wants the data-day reading, `cut0_6` (0.860 /
   0.557).
2. **The batch channel `q` and its timing `H`.** One observed exercise, withdrawn, now twenty-nine
   days silent; one dated but sizeless statement that a standardisation is pending; and a province
   that vanished from the national alert table for a day. `no_batch` and `big_batch` span
   0.521–0.715 on the death headline and 0.021–0.162 on `still_+4`. The order-of-magnitude check
   (§5.5e) says the >+4 death mass is of the same order as one observed exercise implies.
3. **Whether this week's deterioration is level or noise.** The regime moved +0.046 in one week on
   indicators that each swing violently *within* the week — Ituri's pending was 0 on 26 November and
   65 of 231 on 27 November; its swab count ran 42, 9, 17, 5, 56. `regime_at_zero` (0.888 / 0.618)
   and `regime_as_prev` (0.889 / 0.619) bracket what a reader who thinks this is noise should use.
4. **The case delay *shape*.** The model's median is now 0.33 d slower than Ebengo *et al.*'s
   measurement on May onsets; its body is slower and its tail fatter. `ebengo_shape` gives 0.951 now
   and 0.026 after four weeks — more missing, recovered faster. No current-outbreak measurement can
   arbitrate, and the only dated statement about the trend is a slide title.
5. **How to read the burial queue.** Taking it as an absolute increase (the base case) gives deaths
   0.627 / 0.097; taking the same measurements as a ratio gives 0.688–0.696 / 0.128–0.134. The
   Ituri-only measure is also a narrower base than the two-province measure used in previous
   vintages, because North Kivu stopped publishing postponement counts.
6. **The community / treatment-centre split.** WHO confirms INSP's week-46 split to the unit but
   contradicts its week-45 split by 2.7 pt, and WHO's own press conference is reported putting
   `w_cte` near 0.33 against the cohort's 0.372. Worth ±0.012 on the death headline.
7. **The occurrence tilt.** Four complete-week readings now sit at +0.000 to +0.008/day while
   epiforecasts' latent posterior centres just below zero; taking the cohort's own result-date slope
   literally (−0.0362/day for cases, −0.0378/day for deaths) would cut the case headline to 0.888
   and deaths to 0.612. It is a scenario and not the base case because a result-date slope is not
   an occurrence slope.
8. **A worsening security situation at exactly the wrong moment.** The attacks, evacuations and
   blocked access of late November fall inside the cohort week and continue past it. If they
   persist they will slow the +1 and +2 catch-up that this note's case PMF front-loads; nothing in
   the permitted evidence yet quantifies that, and the +0.012 security charge is a judgement, sized
   but not measured.
