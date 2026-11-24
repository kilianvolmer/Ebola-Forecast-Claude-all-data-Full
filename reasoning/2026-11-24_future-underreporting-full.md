# Reporting-delay / backfill nowcast — most recent reporting week
## 2026 Bundibugyo virus disease outbreak, Democratic Republic of the Congo

| | |
|---|---|
| **forecast_date** | **2026-11-24** (Tuesday) |
| **information cutoff** | 2026-11-24T00:00:00Z |
| **current_week_ending** | **2026-11-22** (Sunday) — ISO week **2026-W47**, Mon 2026-11-16 → Sun 2026-11-22 |
| **anchor_date** | **2026-11-20** (**Friday**) — INSP SitRep **N°190**, cumulative **11 762** confirmed cases / **5 775** confirmed deaths |
| **country** | DRC only |
| **output** | `forecasts/future_underreporting/2026-11-24_full.csv` — 18 rows (2 metrics × (1 + 4 + 4)) |

> **Headline.** Of the week-47 cohort that will eventually be reported as confirmed,
> **90.3 %** of cases (90 % interval 0.831–0.954) and **62.8 %** of deaths (0.496–0.756) were **not
> yet** in the national totals at the end of that week. Four weeks of backfill recover
> 0.903 − 0.072 = **0.831** of the cases (**92 %** of everything the delay will ever return) and
> 0.628 − 0.086 = **0.542** of the deaths (**86 %**).

> **The cut convention is the story of this vintage, and for the first time since 2026-10-06 the
> two defensible readings diverge.** The series ends on **Friday 2026-11-20** (day 4 of the cohort
> week), while the publication convention — INSP publishes data day *D* on *D+1*, on **58 of 59**
> reports since 20 September — puts the last report published on or before Sunday 2026-11-22 at
> data day **Saturday 2026-11-21** (day 5). The base case keeps the publication reading
> (`cut_0 = 5`), because the previous vintage **proves ex post** that such a corpus shortfall is an
> **ingestion** lag and not a publication pause (§3.2); the anchor-literal reading enters the base
> case with weight **0.12** and is published in full as the `cut0_4` scenario (§9).
> **Like-for-like with last week** (`cut0_5_pure`) the headline is cases **0.898** — identical to
> the 2026-11-17 published figure — and deaths **0.617** against 0.610.

> **What drove the rest.** (1) The **laboratory side improved again**, by less than last week on
> throughput (samples per day 578.8 → **635.4, +9.8 %**, pooled positivity 11.26 % → **10.39 %**)
> but by far more on the one quantity that *directly measures* right-truncation: Ituri reported
> **0 of 320** samples still in progress on the anchor day (60 in process on 15 November) and North
> Kivu **1 of 165** (0.6 %) against **118 of 250** (47.2 %) a week earlier, while the Nord-Ubangi
> laboratory that was non-operational with 51 blocked samples is now working (§3.6). (2) The
> **burial / post-mortem channel is ambiguous and more volatile than ever**: the mean-of-ratios
> queue depth rose 0.469 → **1.103 d (+135 %)** but the pooled ratio-of-sums *fell* 0.448 →
> **0.381 d (−15 %)**, and swab throughput across Ituri + North Kivu ran **138, 144, 16, 12, 67** a
> day — a two-day collapse against a previous-week minimum of 65 (§3.7). (3) **More confirmations
> are being made at or after death**: `w_pm` 0.321 → a cohort reading of **0.3545**, with North
> Kivu's post-mortem positivity at 37 %, 27 % and 30 % against 22 %, 10.8 % and 4 % among living
> patients (§3.9). (4) No new or reactivated health zone entered inside the cohort week, against
> two last week, which pulls the case batch channel **down** (§3.8).

> **What this is.** For the cohort of DRC cases whose **symptom onset** (and deaths whose **date of
> death**) falls inside ISO week 47 **and that will eventually be reported as confirmed**, this note
> estimates the fraction **not** yet in the national totals as of the end of that week
> (`unreported_this_week`, horizon 0), the **incremental** fraction arriving as late reports in each
> of the next four reporting weeks (`late_report_fraction`, +1…+4), and the **cumulative** fraction
> still missing at the end of each of those weeks (`still_unreported_fraction`).
>
> **Denominator.** Every fraction is of the **eventually-reported** week-47 cohort. Occurrences that
> are **never** reported are excluded; they are the subject of the separate permanent
> under-reporting task (`forecasts/underreporting/`). `still_unreported_fraction` at **+4** is the
> share of *recoverable* reports still in flight after four weeks — **very late reports, not
> never-reported ones** — and must **not** be read as a permanent undercount.
>
> **What this is not.** Not a four-week count forecast. The counts in §7 are context only.

---

## 1. Sources

### 1.1 In-repo — every current-outbreak figure in this note traces to one of these

| File | What was used | Coverage used |
|---|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | national cumulative confirmed cases / deaths by INSP SitRep **data day**; every weekly total, every daily increment and the anchor in §2–§3 | 2026-05-14 → **2026-11-20** (11 762 / 5 775), 182 DRC rows |
| `data/processed/DRC_numerical_data_daily_metadata.json` | anchor provenance: `insp_fallback` records SitRep **N°190** for data day **2026-11-20**, post `https://insp.cd/sitrep-n190-mve-bdbv-20-11-2026/`. The GitHub mirror (`INRB-UMIE/BDBV2026-Data`) also runs to **2026-11-20 at 11 762 / 5 775**, so mirror and fallback agree; `github_parser_conflicts` still records the 2026-10-30 death cell resolved to the **pre-harmonisation** 5 058 | — |
| `data/spread-summaries/spread_summary.json` | per-SitRep **national daily line** for N°185–N°190 (data days 2026-11-15 → 2026-11-20): new confirmations, community post-mortem deaths, intra-treatment-centre deaths, stated day total, stated cumulative totals, affected health zones and areas; `report_history` (publication lag, 59 INSP data days since 2026-09-20); WHO's week-46 external situation report 27 | INSP to **2026-11-20** |
| `data/context-summaries/context_summary.json` | the **cohort-week testing line**, the explicit laboratory-pending counts, the national contact-follow-up series and its moving denominator, the alert-table provincial coverage, the investigation→isolation cascade, the post-mortem-positivity series, the point-of-entry tables, the security and stoppage items | to **2026-11-20** |
| `data/npi-summaries/npi_summary.json` | national samples analysed and positives for every cohort data day; safe-burial alerts, burials carried out, bodies swabbed, swab failures and burials **postponed to the following day** for Ituri, North Kivu, Haut-Uélé, Tshopo, Bas-Uélé and Sud-Ubangi on every cohort day, and the same for the previous week so the queue is read like-for-like | to 2026-11-20 |
| `data/pharma-summaries/pharma_summary.json` | the publication convention in words — INSP reported *"for 20 November 2026 (reported 21 November 2026)"*, on fourteen separate records — which fixes the publication-based cut (§2.3) | to 2026-11-21 |
| `data/web_research/flexible_summary.json` | the delay anchors (Ebengo *et al.*; the pooled EVD onset-to-death estimate; Nyman's data-date-to-public-availability median); the **re-read epiforecasts BVDOutbreakSize page of 24 November 2026**; the Research Square preprint on surveillance under epidemic load | to 2026-11-24 |
| `data/web_research/other_findings_summary.json` | the incompatible national tolls of the second half of November (two of which reproduce the anchor exactly); the community-death-share dispute; the **pending data standardisation**; the Djugu clashes of 22 November | to 2026-11-23 |
| `data/web_research/{acceptance,effectiveness}_summary.json`, `screened_sources.json`, `flexible_screened_sources.json` | screened; no further reporting-delay content | to 2026-11-23 |
| `data/raw/bdbv2026_mobility_data/` + `data/processed/README_bdbv2026_mobility_data.md` | manifest `checked_at` **2026-07-27T00:18:32Z**, unchanged; the newest component predates the cohort Monday by **16.0 weeks** | — |
| `forecasts/future_underreporting/2026-11-17_full.csv`, `2026-11-10_full.csv` and the matching reasoning and code files | the previous vintages, used as a **prior** and as an **ex-post test** (§8), not copied. **No `prior_forecasts/` mount is present** (checked `prior_forecasts`, `<repo>/prior_forecasts`, `/home/user/prior_forecasts`, `/prior_forecasts` — all absent; `frame.prior_forecasts_mount`), so the in-repo copies were used | — |

**Revision check — nothing has been restated.** The processed series is monotone non-decreasing in
cases throughout, no row carries one metric only, and every past data day this pipeline has quoted
is unchanged: **2026-11-14 = 11 376 / 5 568** (last week's anchor), 2026-11-07 = 10 920 / 5 323,
2026-11-01 = 10 532 / 5 126, 2026-10-31 = 10 467 / 5 103, 2026-10-30 deaths = 5 058,
2026-10-24 = 9 964 / 4 841, 2026-10-18 = 9 552 / 4 602, 2026-10-11 = 9 066 / 4 381
(`frame.series_integrity.revision_check`, re-asserted independently in `_check.py`).

**Mobility note.** The mirror carries **no cohort-week reporting signal** and contributes nothing
quantitative; it is 16 weeks stale. Its only bearing is structural: the corridors it maps are the
same peripheral areas (Bas-Uélé, Nord-/Sud-Ubangi, Tshopo) where INSP reports the weakest upward
data flow — a qualitative argument for a fat right tail, not a model input.

**Safety boundary.** Only population-level surveillance and reporting-delay statistics were taken
from any source. Where a source also contains laboratory, diagnostic, clinical or other
operational-protocol material, those portions were not read, extracted, summarised or used, and
nothing in this note or in the code depends on them.

### 1.2 Web — methods, delay anchors and forecast context (no current-outbreak counts taken from here)

- **epiforecasts, *BVDOutbreakSize*** — <https://epiforecasts.io/BVDOutbreakSize/stable/estimates/summary>
  (in-repo record of the stable rendered summary page **retrieved 2026-11-24**: "data as of
  **18 November 2026**", "last updated **22 November 2026**" — it has advanced by 17 days since the
  previous vintage read it and now reaches inside the cohort week). It publishes **no numerical
  reporting-delay distribution, no nowcast of incomplete recent weeks and no backfill or
  right-truncation estimate.** Its latest growth-rate posterior (**−0.01 to 0.011 per day** at 60 %,
  −0.021 to 0.024 at 90 %, an interval the page itself says "does not show a clearly shrinking
  epidemic") is used only as a cross-check on this note's flat occurrence tilt (§5.4 item 2). The
  page also states its joint fit **fails its convergence checks** (worst R-hat 1.12 against a 1.05
  threshold, lowest bulk ESS 17 against 100), so it is treated as provisional. Its implied
  onset-to-report mean near **4 d** remains the fast external anchor.
- **A targeted search for an independent nowcast, backfill or right-truncation analysis of this
  outbreak returned none again** (WebSearch, **2026-11-24**: "Bundibugyo Ebola 2026 DRC nowcast
  reporting delay right-truncation backfill estimate") — the **sixth consecutive** vintage. The
  results were WHO AFRO weekly external situation reports, WHO Disease Outbreak News, ECDC event
  pages, UKHSA "Outbreaks under monitoring" and a CDC MMWR scenario note; none supplies a delay
  distribution. Two qualitative points are corroborative and are used as such only: ECDC notes that
  DRC's confirmed case and death figures are **under continuous review and harmonisation** (support
  for the batch channel `q`), and WHO's situation reports plot confirmed cases **by date of
  notification**, i.e. by report date rather than onset (support for §3.3). Representative URLs:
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
  two days** after its data date — a slower convention than INSP's own 1-day lag, so a cross-check
  that `cut_0 = 5` is, if anything, generous (§2.3).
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
  All accessed 2026-11-24 or earlier in this pipeline.

**No remembered or invented delay distribution is used.** Every delay parameter in §5 is either
computed from an in-repo file or pinned to a citation above, and each is a named entry of `PARAMS`
in the model script carrying its own justification string **and its 2026-11-17 value**.

### 1.3 Scripts written for this vintage

| Path | Role |
|---|---|
| `reasoning/code/2026-11-24_future-underreporting-full_frame.py` | builds the frame from in-repo sources only: the daily line, the cohort-week testing line, the composition shares with a **Mon–Fri** partial-week correction, the burial/swab lines **for both weeks under one parser**, the publication-lag table and its pharma-summary cross-check, the laboratory-identity check, the narrative-vs-series reconciliation, the backlog-dump screen, the explicit laboratory-pending counts, the health-zone entry/reactivation events and the **ex-post ingestion-versus-publication test**. Fails loudly if the week, anchor or cut cannot be established |
| `reasoning/code/2026-11-24_future-underreporting-full_frame.json` | its output — **every observed number quoted below** |
| `reasoning/code/2026-11-24_future-underreporting-full_model.py` | 400 000-draw Monte-Carlo nowcast; **writes the CSV**; every judgement call is a named entry of `PARAMS` with its justification and its 2026-11-17 value; new this vintage, the cut is drawn per draw from a two-point mixture. SciPy is absent on this image, so the normal CDF (Hart/West) and the regularised incomplete gamma (Numerical-Recipes series / continued fraction) are implemented in NumPy and checked against closed-form values in `_check.py` |
| `reasoning/code/2026-11-24_future-underreporting-full_diagnostics.json` | `p_k`, the conditional weekly delay PMF, the **pure-cut re-runs** at `cut_0` = 4/5/6, marginal delay CDFs, the calibration anchors, the median identity residuals and the parameter dictionary with justifications |
| `reasoning/code/2026-11-24_future-underreporting-full_sensitivity.py` / `.json` | thirty-one scenario re-runs (§9), including the architecture check and all three cut conventions |
| `reasoning/code/2026-11-24_future-underreporting-full_implied_counts.py` / `.json` | implied late case/death counts (§7, context only), the **ex-post score of the 2026-11-17 vintage's week-46 projection**, the burial-queue cross-check and the >+4 order-of-magnitude check |
| `reasoning/code/2026-11-24_future-underreporting-full_handcheck.py` / `.json` | reproduces every `p_k` from the tabulated delay CDF by log-linear interpolation, i.e. by a different numerical route from the model's own lognormal evaluation, at **both** cut readings (§5.6) |
| `reasoning/code/2026-11-24_future-underreporting-full_check.py` | self-check, **1 858 assertions** (§10) |

Reproduce with (**NumPy only; no SciPy on this image**; `/usr/bin/python3` is 3.13.18 with
NumPy 2.5.3, `/usr/bin/python3.11` has no NumPy):

```
/usr/bin/python3 -I reasoning/code/2026-11-24_future-underreporting-full_frame.py
/usr/bin/python3 -I reasoning/code/2026-11-24_future-underreporting-full_model.py
/usr/bin/python3 -I reasoning/code/2026-11-24_future-underreporting-full_handcheck.py
/usr/bin/python3 -I reasoning/code/2026-11-24_future-underreporting-full_sensitivity.py
/usr/bin/python3 -I reasoning/code/2026-11-24_future-underreporting-full_implied_counts.py
/usr/bin/python3 -I reasoning/code/2026-11-24_future-underreporting-full_check.py
```

---

## 2. Frame

### 2.1 Country

**DRC only.** `spread_summary.json` country record: status `active`, most recent confirmed case
date advancing daily to **2026-11-20**; cases notified during the cohort week from Ituri, North
Kivu, Haut-Uélé and Tshopo, with **68** of 178 health zones across **eight** provinces affected and
**248** of 3 104 health areas, both stated unchanged on every one of the five published cohort days.
Other countries enter only through the separate spillover forecast.

### 2.2 Week and anchor

`current_week_ending` is the latest Sunday on or before `forecast_date`: **2026-11-22**
(recomputed independently in `_check.py` and asserted to be a Sunday and to fall in ISO week 47).
The cohort is therefore **Mon 2026-11-16 → Sun 2026-11-22**, ISO week **2026-W47**.

`anchor_date` is the latest date on or before the cutoff on which the series reports either
cumulative confirmed cases or deaths: **2026-11-20**, carrying **11 762 / 5 775**. Both are
reproduced from `data/processed/DRC_numerical_data_daily.csv` by `_frame.py` and, independently,
by `_check.py`; the run parameters' stated series end agrees with the file. Provenance in
`..._metadata.json`: INSP SitRep **N°190** for data day 2026-11-20, and the GitHub mirror carries
the same pair.

**The anchor is a FRIDAY — day 4 of the cohort week.** Mon→Fri each have a series row *and* a
SitRep (N°186–N°190); the cohort **Saturday (2026-11-21)** and **Sunday (2026-11-22)** are absent
from both. The gap between `anchor_date` and `forecast_date` is **four days**, which has one
precedent in this pipeline: the 2026-10-06 vintage (anchor Friday 2026-10-02, week ending Sunday
2026-10-04).

### 2.3 Cut convention — **`cut_0 = 5` with a 0.12 mixture weight on 4**, and why

Two readings are defensible, and **this week they differ by one day**:

1. *Anchor-literal* — the latest data day in the repository is **Friday 2026-11-20**, day **4**.
2. *Publication-based* ("reported **by** `current_week_ending`") — INSP publishes the SitRep for
   data day *D* on *D+1*: the lag is **1 day on 58 of the 59** INSP data days from 2026-09-20 to
   2026-11-20, the single exception being data day Sunday **2026-10-11**, published Tuesday
   **2026-10-13** (`frame.insp_publication_lag`). The pharma summary states the convention in words
   for the anchor itself — *"for 20 November 2026 (reported 21 November 2026)"*, on fourteen
   separate records (`frame.publication_convention_pharma`). The last data day whose report is
   published on or before Sunday 2026-11-22 is therefore **Saturday 2026-11-21**, day **5**.

```
cut_k = 5 + 7k  days after Monday 2026-11-16
cut_0 =  5  ->  data day Sat 2026-11-21, published Sun 2026-11-22 = current_week_ending
cut_1 = 12  ->  data day Sat 2026-11-28, published Sun 2026-11-29
cut_2 = 19  ->  data day Sat 2026-12-05, published Sun 2026-12-06
cut_3 = 26  ->  data day Sat 2026-12-12, published Sun 2026-12-13
cut_4 = 33  ->  data day Sat 2026-12-19, published Sun 2026-12-20
```

so `p_k` is exactly "everything published up to and including `horizon_week_ending`", and
`horizon_week_ending` at +k equals `current_week_ending + 7k` = **2026-11-29 / 12-06 / 12-13 /
12-20**, matching the four Sundays in the run parameters exactly.

**Why the publication reading is the base case.** The gap between the two readings is a **corpus**
shortfall — data days 2026-11-21, 22 and 23 have not reached this repository at a 2026-11-24 cutoff
— and the previous vintage lets that shortfall be diagnosed **ex post**. At the 2026-11-17 cutoff
this repository ended at data day 2026-11-14, exactly the same pattern; data day **2026-11-15 was
published on 2026-11-16**, *before* that cutoff, and is now in the series at **11 432 / 5 593**
(`frame.expost.ingestion_vs_publication`, verdict *"ingestion lag, not publication pause"*). The
shortfall was therefore on the ingest side, and the publication convention held. The 2026-10-06
vintage made the same inference on the same four-day gap and was right.

**Why it is nonetheless a mixture.** That inference is an inference, not an observation: this
week's shortfall is **one data day worse** than last week's (three against two), so the possibility
that the stream itself has slowed cannot be excluded. `cut0_minus1_prob = 0.12` puts that weight on
the anchor-literal reading, above the pure historical base rates (1 of 59 published reports missed
the 1-day lag = 1.7 %; 9 of the 191 calendar days from 2026-05-14 to the anchor carry no series row
at all = 4.7 %). Each Monte-Carlo draw carries **one** cut sequence, so the coherence identities are
untouched; the mixture widens the **upper** tail of `unreported_this_week`, which is the honest
direction. The base case therefore sits between the two pure readings and `_check.py` asserts that
it does.

| reading | cases `unreported_this_week` | deaths |
|---|---|---|
| `cut0_4` (anchor-literal) | 0.938 | 0.706 |
| **base (mixture, 0.88 × 5 + 0.12 × 4)** | **0.903** | **0.628** |
| `cut0_5` (publication, pure) — *directly comparable with 2026-11-17* | 0.898 | 0.617 |
| `cut0_6` (spec-literal "end of Sunday") | 0.850 | 0.525 |

A further cross-check says `cut_0 = 5` is, if anything, **generous** (so the headline is if anything
understated): Nyman (2026) puts the median lag from data date to **public** availability at two
days, not one.

**A structural floor on the headline.** Because the cohort Sunday has **−0.5 days** of delay
available at `cut_0 = 5`, its occurrences cannot be reported at horizon 0 under *any* delay shape.
With this week's occurrence weights — **exactly uniform at 1/7**, the occurrence tilt being flat
(§5.4 item 2) — that alone bounds `unreported_this_week ≥ 1/7 = 0.1429`; at `cut_0 = 4` the Saturday
joins it and the bound is **2/7 = 0.2857**
(`_handcheck.json → structural_floor_on_unreported_this_week`; asserted in `_check.py`). The rest of
the headline is the delay distribution.

### 2.4 Horizons

| horizon | horizon_week_ending | cut data day | published | days from anchor | meaning |
|---|---|---|---|---|---|
| 0 | 2026-11-22 | 2026-11-21 | 2026-11-22 | +1 beyond the anchor | already in the national totals as of the week's end |
| +1 | 2026-11-29 | 2026-11-28 | 2026-11-29 | 9 | late reports arriving in week 48 |
| +2 | 2026-12-06 | 2026-12-05 | 2026-12-06 | 16 | late reports arriving in week 49 |
| +3 | 2026-12-13 | 2026-12-12 | 2026-12-13 | 23 | late reports arriving in week 50 |
| +4 | 2026-12-20 | 2026-12-19 | 2026-12-20 | 30 | late reports arriving in week 51 |

---

## 3. Evidence

All numbers in this section are produced by `_frame.py` into `_frame.json`, from in-repo files only.

### 3.1 Daily reconstruction of the cohort week (SitReps N°186–N°190)

| data day | SitRep | new cases | community PM deaths | intra-CTE deaths | day deaths | series Δdeaths | samples analysed | positives | positivity |
|---|---|---|---|---|---|---|---|---|---|
| Mon 2026-11-16 | 186 | 72 | 20 | 19 | 39 | **37** | 488 | 72 | 14.8 % |
| Tue 2026-11-17 | 187 | 109 | 34 | 14 | 48 | 48 | 668 | 109 | 16.3 % |
| Wed 2026-11-18 | 188 | 67 | 24 | 13 | 37 | 37 | 643 | 67 | 10.4 % |
| Thu 2026-11-19 | 189 | 43 | 22 | 15 | 37 | 37 | 753 | 43 | 5.7 % |
| Fri 2026-11-20 | 190 | 39 | 17 | 6 | 23 | 23 | 625 | 39 | 6.2 % |
| **Mon→Fri** | | **330** | **117** | **67** | **184** | **182** | **3 177** | **330** | **10.39 %** |
| Sat 2026-11-21 | — | *no report* | | | | | | | |
| Sun 2026-11-22 | — | *no report* | | | | | | | |

The community / intra-treatment-centre split **closes exactly** against INSP's own stated day total
on **12 of 12** published days across the cohort week and the previous week
(`frame.death_split_check`), and that stated day total equals the series increment on **11 of those
12**; the single exception is **16 November**, where the narrative states 39 confirmed deaths while
the series rises 5 593 → 5 630 = 37. That two-death gap is the only unreconciled figure in the
cohort week and is the kind of event `cte_death_to_report_sdlog` is kept wide for (§5.4).

### 3.2 The corpus shortfall is an ingestion lag — proven on last week's own data

| | 2026-11-17 vintage | 2026-11-24 vintage |
|---|---|---|
| forecast_date | 2026-11-17 | 2026-11-24 |
| last data day in the corpus | 2026-11-14 (Sat) | 2026-11-20 (Fri) |
| data days absent at the cutoff | 2026-11-15, 2026-11-16 (**2**) | 2026-11-21, 22, 23 (**3**) |
| now known about those days | 2026-11-15 published 2026-11-16, in the series at 11 432 / 5 593; 2026-11-16 published 2026-11-17, in the series at 11 504 / 5 630 | not yet knowable |

Data day 2026-11-15's report was published a full day **before** last week's cutoff and still did not
reach that vintage's corpus. The shortfall is therefore on the ingest side, and the SitRep stream
itself has not paused. This is the single piece of evidence that decides §2.3, and it is asserted in
`_check.py` and re-asserted at the top of `_model.main()`, which refuses to run without it.

### 3.3 The case series is still a **laboratory-result-date** series — and the identity is clean 5/5

On **all five** cohort data days the rise in the national cumulative confirmed total equals that
day's published national positives **exactly**: 72, 109, 67, 43, 39 (`frame.lab_identity_check`).
The cumulative totals INSP states in its own narrative reconcile to the series with a gap of
**zero** on all five days (`frame.cum_stated_vs_series`). So the case series is indexed by
laboratory **result date**, there is no national aggregation lag to price separately, and the whole
case-side delay is onset → specimen → result.

### 3.4 Magnitude of right-truncation

At `cut_0 = 5` the seven occurrence days have `5.5, 4.5, 3.5, 2.5, 1.5, 0.5, −0.5` days of delay
available; at `cut_0 = 4`, `4.5 … −1.5`. Against the model's marginal case delay CDF (median
**8.12 d**), even the cohort **Monday** has only 33 % of its eventual confirmations in by the cut,
and the Friday 2.8 %. That is why the case headline is near 0.90 whatever else moves: the arithmetic
is driven by a delay whose median is longer than the window.

### 3.5 Is the week faster or slower? — the laboratory sped up again, by less

Like-for-like **Mon→Fri** (the anchor is a Friday, so both windows are five days):

| | samples | positives | samples/day | pooled positivity |
|---|---|---|---|---|
| W46 Mon→Fri (09–13 Nov) | 2 894 | 326 | 578.8 | 11.26 % |
| **W47 Mon→Fri (16–20 Nov)** | **3 177** | **330** | **635.4** | **10.39 %** |
| change | | | **+9.78 %** | **−0.88 pt** |

More throughput at lower yield is unambiguously faster confirmation — but at a third of last week's
+29.2 % / −2.41 pt, so the scorecard charge is a third of last week's (§5.4 item 3a). Two cautions
are stated by INSP itself and are why the charge is discounted further: the national sample totals
cover **only the laboratories that transmitted their data**, and the denominators mix re-samples and
post-mortem swabs with new suspects (North Kivu on the anchor day: 128 new samples at 4 %
positivity, 37 re-samples at 35 %, 43 taken from the dead at 30 %).

### 3.6 Direct measurement of specimen-side right-truncation — and it collapsed towards zero

These are the **only** direct measurements of specimen-side right-truncation in the repository
(`frame.lab_pending_counts`):

| data day | province | still in process at end of day |
|---|---|---|
| 14 Nov (last week's anchor) | North Kivu | **118 of 250 (47.2 %)** |
| 14 Nov | Nord-Ubangi | laboratory **non-operational**, **51** samples blocked, no sample taken |
| 15 Nov | Ituri | **60** samples in process |
| 15 Nov | Nord-Ubangi | 51 pending, but analyses "**effectively started**" at the province's own laboratory |
| 16 Nov | North Kivu | **1 of 165 (0.6 %)** |
| 16 Nov | Nord-Ubangi | 8 analyses in progress |
| 19 Nov | Bas-Uélé | **26** awaiting processing at Buta |
| 19 Nov | Nord-Ubangi | **26** under analysis; INSP states an "absolute necessity" to deploy a second testing platform "as a matter of urgency to speed up the delivery of results" |
| **20 Nov (anchor)** | **Ituri** | all 15 laboratories operational (100 %), 320 samples tested, **none left in progress** |
| 20 Nov | Bas-Uélé | 7 of 19 non-conforming, 2 under analysis, 2 forwarded to Isiro |
| 20 Nov | Nord-Ubangi | 17 analysed (2 invalid), **16 carried over** |

In the two provinces carrying the great majority of the burden the carry-over is at or near zero at
the cut; in the peripheral provinces it is a third of the day's samples. That is why the **level**
of the specimen→count step is charged −0.014 in the regime (§5.4 item 3b) while its **dispersion**
`case_specimen_to_count_sdlog` is deliberately left unchanged.

### 3.7 Delay-shape evidence on the death channel — the two readings disagree in direction

**(a) Little's law on the postponed-burial queue.** Measured only on the days when *both* main
provinces publish postponements and swabs, and with the same parser applied to both weeks:

| day | postponed (Ituri + NK) | swabbed (Ituri + NK) | depth (days) |
|---|---|---|---|
| 11 Nov | 14 + 29 = 43 | 58 + 7 = 65 | 0.662 |
| 12 Nov | 14 + 16 = 30 | 38 + 57 = 95 | 0.316 |
| 13 Nov | 16 + 15 = 31 | 23 + 49 = 72 | 0.431 |
| **W46 mean / pooled** | **104** | **232** | **0.469 / 0.448** |
| 16 Nov | 14 + 21 = 35 | 85 + 53 = 138 | 0.254 |
| 17 Nov | 25 + 19 = 44 | 69 + 75 = 144 | 0.306 |
| 19 Nov | 14 + 19 = 33 | 10 + 2 = 12 | **2.750** |
| **W47 mean / pooled** | **112** | **294** | **1.103 / 0.381** |

The same parser reproduces **all three** of last week's depths (0.662, 0.316, 0.431, mean 0.469)
exactly, so both weeks are read like-for-like. The **mean of ratios** says the queue lengthened
**+135 %**; the **ratio of sums**, which is not dominated by one day of collapsed swabbing, says it
*shortened* **−15 %**. This note does not pretend to resolve that: it moves the central level only
**+5.0 %** and puts the news in the dispersion instead (§5.4 items 9–10), and publishes both
readings as scenarios (`death_pm_full_meanratio_queue`, `death_pm_pooled_queue`, §9).

**(b) Swab throughput, Ituri + North Kivu, Mon→Fri.**

| | Mon | Tue | Wed | Thu | Fri | mean | min |
|---|---|---|---|---|---|---|---|
| W46 (09–13 Nov) | 82 | 83 | 65 | 95 | 72 | **79.4** | 65 |
| W47 (16–20 Nov) | 138 | 144 | **16** | **12** | 67 | **75.4** | **12** |

Ituri alone ran 85, 69, 11, 10, 8 while still recording **87** death alerts on the anchor day, with
22 burial failures (23 %) and 14 alerts postponed; North Kivu ran 53, 75, 5, 2, 59. The two main
channels moved in **opposite** directions on the same days and each spans an order of magnitude
inside one week. A two-day collapse to 16 and 12 bodies has no counterpart in the previous week,
whose minimum was 65.

**(c) The one direct measurement at the fast end.** A body intercepted at the Mudzi Bala point of
control on **18 November** returned a positive swab on **19 November** — a one-day death→result
turnaround for that case, recorded as Ituri's 73rd point-of-entry positive.

**(d) Bodies that are never swabbed at all.** On the anchor day only **50 %** of the bodies
intercepted at Bas-Uélé's crossings were swabbed or secured and "none at all elsewhere"; a body
intercepted at Pk25 Koteli could not be swabbed because of a total strike ("grève sèche") of the
health-centre providers; Tshopo held **three** secured but unswabbed bodies at a morgue pending the
arrival of families; and on 18 November a body that had **tested positive** was seized from the
burial team in the Musienene health zone. These are the deaths that can only ever be attributed
retrospectively, and they are priced in `q_deaths` rather than in the routine channel.

### 3.8 Backlog-dump screen — one flag, closed by the laboratory identity

The screen takes every 1-day case / death increment since 2026-08-01 and flags any cohort-week value
outside mean ± 2 sd (`frame.backlog_dump_screen`). Cases: mean + 2 sd = **106.37**, and
**17 November's 109** trips it — the only exceedance any vintage of this note has recorded. It is
**not** a backlog dump: 668 samples were analysed that day with 109 positive (16.3 %), and the
laboratory identity closes exactly (§3.3), so the 109 are same-day laboratory results, 71 of them
in North Kivu. Deaths: mean + 2 sd = **56.2**, and the cohort increments 37, 48, 37, 37, 23 are all
well inside it. **No new or reactivated health zone** entered the cumulative table on any cohort day
— INSP states "no new health zone was affected" on each of 16–20 November and the national count
stands unchanged at 68 of 178 zones and 248 of 3 104 areas on all five days
(`frame.health_zone_events`), against a new zone (Watsa) and a reactivation (Kambala) inside last
week's cohort. That is the clearest single reason the case batch channel is nudged **down**.

### 3.9 Composition of the cohort week

| week | cases | community PM deaths | `w_pm` | day-total deaths | intra-CTE deaths | `w_cte` |
|---|---|---|---|---|---|---|
| W44 complete | 469 | 155 | 0.3305 | 239 | 84 | 0.3515 |
| W45 complete | 384 | 119 | 0.3099 | 190 | 71 | 0.3737 |
| **W46 complete** | **442** | **142** | **0.3213** | **239** | **97** | **0.4059** |
| W46 Mon→Fri | 326 | 110 | 0.3374 | 178 | 68 | 0.3820 |
| **W47 Mon→Fri (cohort)** | **330** | **117** | **0.3545** | **184** | **67** | **0.3641** |

**Complete W46 is independently confirmed.** WHO's external situation report 27 reports **442
confirmed cases and 239 confirmed deaths** in epidemiological week 46 — the series' own week-46
totals, to the unit — and reports **142 community** and **97 treatment-facility** deaths in that
week, reproducing INSP's daily-split `w_cte` of 0.4059 exactly and its `w_pm` of 0.3213 exactly
(`frame.expost.who_week46_cross_check`, `frame.expost.who_community_facility_split`). For week 45,
by contrast, WHO's 149 / 79 gives `w_cte` = **0.3465** against INSP's daily-split **0.3737** — a
disagreement with the series that is **noted, not resolved**, and that is one reason `w_cte_conc` is
widened.

**Mon→Fri partial-week corrections**, measured on the two weeks that now have both windows:

| | W45 | W46 | mean |
|---|---|---|---|
| `w_pm` (complete − Mon→Fri) | +0.0010 | −0.0162 | **−0.0076** |
| `w_cte` (complete − Mon→Fri) | −0.0163 | +0.0238 | **+0.0038** |

They are small and **change sign** between the two windows, so they are applied but not leaned on:

- `w_pm`: corrected cohort 0.3545 − 0.0076 = **0.3470**; pooled (complete W46 + cohort) =
  259/772 = **0.3355**. Parameter set at **0.341**, between them.
- `w_cte`: corrected cohort 0.3641 + 0.0038 = **0.3679**; pooled = 164/423 = **0.3877**. Parameter
  set at **0.378**, between them and a little above the midpoint because the pooled figure rests on
  423 deaths and the corrected one on 184.

**The mechanism behind the rising `w_pm` is measured, not assumed.** INSP's laboratory data put
North Kivu's **post-mortem positivity** at **37 %** on 17 November (14 of 30 at Beni, 5 of 10 at
Mutwanga, 3 of 7 at Oicha), **27 %** on 18 November and **30 %** on the anchor day, against **22 %**,
**10.8 %** and **4 %** among samples from living patients, with **26 of the province's 79 positives
of 17 November** coming from the dead. Eight of Ituri's 84 new admissions on 17 November were
already in an advanced phase. A rising share of all confirmations is being made at or after death,
which routes more of the case cohort through the slow post-mortem channel.

### 3.10 The reporting environment — alerts, contacts, security

- **Alert table.** Haut-Uélé transmitted **no alert data at all** on 16, 17, 19 and 20 November —
  four of the five cohort data days — its alert indicators carried as zero and only **three of its
  13 laboratories** functional (23.1 %), with Africa CDC judging its two confirmations of
  17 November "probably incomplete". It returned on 18 November with **223 alerts**, itself a
  one-day catch-up of a missing line.
- **Isolation cascade.** About half of investigated suspects are still not isolated: 263 of 529
  (49.7 %) on 16 November, 271 of 527 (51.4 %) on 18 November, 292 of 573 (51.0 %) on 20 November.
- **Contact follow-up.** Rate 81.6, 82.6, 79.2, 85.3, 81.2 % Mon→Fri (mean **82.0 %**) against
  79.7, 85.5, 80.9, 82.6, 83.8 % (**82.5 %**) the week before; base 35 570, 33 019, 32 524, 29 891,
  **35 643** contacts (mean 33 329 against 36 045, **−7.5 %**) across five or six reporting
  provinces. Milder than last week's 23.5 % one-day collapse, and the base is back above 35 000 at
  the cut.
- **Point-of-entry and pillar completeness.** 56–100 % by province, with Sud-Ubangi "not available"
  and Nord-Ubangi "not applicable" repeatedly, and Ituri's community-engagement pillar reporting
  from **ten of its 28** health zones (36 %) on the anchor day.
- **Security and stoppage.** A "grève sèche" prevented a swab at Pk25 Koteli on the anchor day; the
  strike at Tchomia ran 15–20 November and a providers' strike in Bas-Uélé on 17 November; the
  Bavamazuwa 2 point of control is inactive over two months of per-diem arrears; Butuhe has been
  closed about eight weeks after the killing of a provider and Avakubi for insecurity; INSP names
  generalised delays in paying providers in Ituri, North Kivu, Haut-Uélé and Bas-Uélé as hampering
  the point-of-entry pillar; and the army began clashing with the Convention révolutionnaire
  populaire in **Djugu from Sunday 22 November — the cohort Sunday — with a response team reported
  trapped in a hospital in the Mangala health zone** (`other_findings_summary.json`, Senego
  23 November 2026, relaying RFI Afrique). WHO is reported recording more than **80 attacks** on
  health services in six months.

### 3.11 Independent cross-checks on the series

- **TASS (23 November 2026)** gives 11 762 confirmed cases, 5 775 deaths and 49.1 % mortality
  attributed to an INSP bulletin, and **Oeil d'Afrique (23 November)** gives exactly the same pair
  attributed instead to WHO "as of 20 November" — two independent reproductions of the anchor, with
  the attribution conflict flagged by the extractors (`other_findings_summary.json` item 115).
  **TIME (21 November)** gives "more than 11 700 cases and more than 5 700 deaths as of
  19 November", consistent with the series' 11 723 / 5 752.
- **WHO's week-46 totals** reproduce the series exactly (§3.9).
- **A pending reconciliation is now dated.** *Contagion Live* (22 November 2026), reporting US CDC
  figures as of 17 November, states that DRC **suspected** cases and deaths are "temporarily
  excluded from the official counts pending data standardisation" and that "the totals are therefore
  expected to change" (`other_findings_summary.json` item 117). Single outlet, no size and no date
  for the revised figures; it bears on the **suspected** columns rather than on the confirmed
  denominator used here, but it is the first dated evidence in three weeks that a reconciliation is
  actually under way, and it is taken in `H_deaths` (§5.4 item 14).
- **The Ituri harmonisation has still not been re-applied — twenty days on.** SitRep N°169 stated a
  national cumulative of **5 372** deaths on 29 October (+314 on Ituri's harmonised database) and
  N°170 withdrew it to **5 103** the next day. The series has run the pre-harmonisation path ever
  since: 5 568, 5 593, 5 630, 5 678, 5 715, 5 752, **5 775** (`frame.harmonisation_followup`).

---

## 4. What the permitted evidence does **not** let me assess

1. **No reporting triangle, and no onset dates at all.** The repository carries cumulative totals by
   report date only. Nothing here lets a delay distribution be *fitted*; it can only be *assembled*
   from cited components and constrained by the reconciliations in §3. **This is also why last
   week's horizon-0 fraction cannot be scored directly** (§8.1).
2. **The onset-vs-report gap cannot be measured on current data.** The only direct measurement is
   Ebengo *et al.*'s, on onsets of 5–25 May 2026 — seven months stale, and from the outbreak's
   early, slower phase.
3. **The cut data day is unobserved.** `cut_0 = 5` lands on Saturday 2026-11-21, one day beyond the
   anchor. §2.3 argues the publication convention held, but no figure for that day exists here.
4. **No province-level or health-zone-level delay split.** The composition shares are national; the
   evidence that Ituri and the periphery differ by an order of magnitude in specimen and swab
   turnaround is qualitative, and is carried as dispersion rather than as a mixture over provinces.
5. **The batch channel's size and timing are the weakest quantities in the model.** One observed
   exercise (Ituri, +314 deaths, withdrawn) and one dated statement that a standardisation is
   pending. `q` and `H` are priors informed by those two events and the WHO 26 July reconciliation
   shares, not estimates.
6. **Testing scale-up confounds the delay signal in both directions.** Rising throughput at falling
   positivity both shortens the laboratory step **and** surfaces older samples; the published
   denominators mix new suspects with re-samples and post-mortem swabs, and cover only transmitting
   laboratories, so neither effect can be separated.
7. **The occurrence tilt inside the cohort week is essentially unidentified.** The cohort's own
   daily line falls steeply (109 → 39 with positivity 16.3 % → 6.2 %), but it is a *result-date*
   line whose occurrences mostly lie in earlier weeks, so it cannot distinguish a declining epidemic
   from a laboratory that caught up early in the week. The week-over-week readings are flat.
8. **Mobility contributes nothing.** The mirror is 16 weeks stale.

---

## 5. Model

### 5.1 Why an analytic single-week nowcast rather than a fitted triangle

Because no triangle exists (§4.1). The estimator follows the Höhle / an der Heiden formulation —
treat `p_k` as a **right-truncated delay CDF** evaluated at the cut, not as an empirical completion
ratio — with the McGough *et al.* decomposition of occurrence intensity × delay PMF, and the
van de Kassteele shape constraints (unimodal in delay, effectively zero beyond a maximum delay),
which the lognormal components satisfy by construction.

### 5.2 Estimator

Per metric and per Monte-Carlo draw (400 000 draws, seed 20261124):

```
cut_0 ~ 5 with prob 0.88, 4 with prob 0.12        (one cut sequence per draw)
p_k   = (1 - q) * E_u[ F_routine(cut_0 + 7k - u + 0.5) ]  +  q * Hcum_k

unreported_this_week    = 1 - p_0
late_report_fraction_+k = p_k - p_{k-1}
still_unreported_+k     = 1 - p_k
```

with `u = 0 (Mon 2026-11-16) … 6 (Sun 2026-11-22)`, occurrence-day weights `w_u ∝ exp(r u)`, and
the +0.5-day double-interval-censoring continuity correction of Park *et al.* The coherence
identities therefore hold **exactly on every draw** (asserted at `atol = 1e-9` inside `_model.py`);
the published numbers are **marginal quantiles** of that joint distribution.

Two channels are mixed. `F_routine` is the routine surveillance pathway. `q` is the share of the
eventually-reported cohort that reaches the national total only through DHIS2 cleaning /
provincial reconciliation — a **batch** channel with no mass at lag 0 and its own weekly timing
`H` over (+1, +2, +3, +4, >+4). The Research Square preprint's finding that sixteen multi-day
reporting intervals carried 42 % of cumulative reported case growth (§1.2), and ECDC's note that
DRC's figures are under continuous review and harmonisation, are the best external evidence that
such a channel is real at this scale.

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
  the community / intra-CTE split closes against INSP's own stated day total on **12 of 12**
  published days and matches the series increment on 11 of them;
- community: death → post-mortem result, median **U(2.05, 5.30) d**, sd-log **U(0.80, 1.38)** — the
  shared physical channel, slowed a little and widened a lot this week (§5.4 items 9–10).

All reporting-side medians are multiplied by a **system-wide timeliness regime factor**
`g ~ LogNormal(0.008, 0.150)` clipped to [0.68, 1.50] (median **1.007**, 90 % 0.787–1.290). The
onset→death component is excluded from `g` because it is biology, not reporting.

### 5.4 The judgement calls, and what each rests on

Every entry below is a named `PARAMS` key in `_model.py` carrying its justification string and its
2026-11-17 value; the isolated effect of each is the corresponding `*_as_prev` scenario in §9.

| # | parameter | 11-17 → **11-24** | rests on | isolated effect (median) |
|---|---|---|---|---|
| 1 | `cut0_offset_days` / **`cut0_minus1_prob`** | 5 / — → **5 / 0.12** | §2.3. The two readings diverge for the first time since 2026-10-06; the publication reading stays the base case because last week's identical corpus shortfall is proven to have been an **ingestion** lag (§3.2), and 0.12 of weight goes to the anchor-literal reading because this week's shortfall is one data day worse. **This is the largest single judgement of the vintage** | base 0.903 / 0.628 against pure-5 0.898 / 0.617 and pure-4 0.938 / 0.706 |
| 2 | `occurrence_tilt_r_mean` | 0.000 → **0.000** | the four readings are tighter around zero than at any previous vintage and all straddle it: Mon→Fri cases +0.00174/day, deaths +0.00317/day (gap 0.0014 against 0.0126 a week ago), complete W46-vs-W45 cases −0.00508/day and deaths +0.00673/day. epiforecasts' latest posterior is −0.01 to 0.011/day at 60 % | cases 0.903 → 0.902 at the complete-week case reading |
| 3 | `regime_log_mean` | +0.010 → **+0.008** | a named **scorecard** that sums exactly to the value (asserted in `_check.py`): testing **−0.008** (+9.78 % throughput with −0.88 pt positivity, §3.5; sized as ln 1.0978 = 0.093 × the laboratory step's ~15 % share of the ~8-day case delay ≈ −0.014, discounted for re-samples and partial laboratory coverage); **measured specimen pending −0.014** (a new line: Ituri 60 in process → **0 of 320** at the cut; North Kivu 118 of 250 → **1 of 165**; Nord-Ubangi's laboratory back in service, §3.6); alert table and investigation **+0.012** (Haut-Uélé off the table on 4 of 5 cohort days with 3 of 13 laboratories, the isolation cascade still losing half its suspects, Ituri's community-engagement pillar at 36 % of zones); contact follow-up **+0.004** (halved: rate flat at 82.0 %, base −7.5 % but recovering, no one-day collapse); publication **+0.002** (a residual only — the corpus shortfall is carried by item 1, not here); security and stoppage **+0.012** (§3.10, including the Djugu clashes from the cohort Sunday) | smaller than Monte-Carlo noise at 120 000 draws (`regime_as_prev` = base) |
| 4 | `regime_log_sd` | 0.150 → **unchanged** | the indicators again point in opposite directions — pending at zero in the epicentre, swab throughput collapsing to 12 bodies a day mid-week, the alert table short of a province on four days in five | — |
| 5 | `w_pm_mean` | 0.312 → 0.318 → **0.341** | **the largest composition move.** W44 0.3305, W45 0.3099, W46 0.3213, cohort Mon→Fri **0.3545**; corrected cohort 0.3470, pooled 0.3355; set between them (§3.9). Mechanism measured: North Kivu's post-mortem positivity 37 / 27 / 30 % against 22 / 10.8 / 4 % among the living. Higher `w_pm` is a **slower** setting for cases | cases 0.900 → 0.903 |
| 6 | `w_pm_conc` | 25 → **22** | the cohort reading rests on **five** published days, not six, and the Mon→Fri correction changes sign between its two windows | widens the case band slightly |
| 7 | `w_cte_mean` | 0.354 → 0.382 → **0.378** | cohort Mon→Fri 0.3641; corrected cohort 0.3679; pooled 0.3877; set between them. Complete W46 (0.4059) is confirmed to the unit by WHO, complete W45 is **not** (WHO 0.3465 against INSP 0.3737). Lower `w_cte` is a marginally **slower** setting for deaths | deaths 0.626 → 0.628 |
| 8 | `w_cte_conc` | 16 → **15** | five days rather than six; the daily readings run 0.487, 0.292, 0.351, 0.405, 0.261; and the external community-death share is disputed by about 5 pt (WHO's press conference of 18 November is reported putting two thirds of confirmed deaths outside treatment centres, i.e. `w_cte` ≈ 0.33) | — |
| 9 | `death_to_pm_result_median` | U(2.00,5.00) → **U(2.05,5.30)** | central anchor 3.500 → **3.675 d (+5.0 %)**, deliberately far less than the mean-of-ratios queue reading (+135 %) because the pooled reading says −15 % and the throughput says −5.0 % (§3.7a–b). `_check.py` asserts that the move is strictly smaller than the mean-of-ratios reading alone would justify | deaths 0.623 → 0.628 (with item 10) |
| 10 | `death_to_pm_result_sdlog` | U(0.75,1.28) → **U(0.80,1.38)** | **this is where the burial channel's news is placed.** Ituri 85/69/11/10/8 swabs a day against North Kivu's 53/75/5/2/59 — opposite directions, an order of magnitude each; Tshopo holding secured-but-unswabbed bodies; Bas-Uélé at 50 % of intercepted bodies and "none at all elsewhere"; a positive body seized at Musienene | widens the death band |
| 11 | `q_cases_mean` | 0.155 → **0.150** | DOWN: **no new or reactivated health zone on any cohort day** (68 / 248 stated unchanged 5/5), laboratory identity 5/5, stated cumulative reconciling to the series 5/5, Ituri at zero samples in progress. UP: Haut-Uélé's alert line carried as zero on 4 of 5 days with 3 of 13 laboratories; the dated pending data standardisation. Upper anchor unchanged (WHO 26 July: 272 of 839 cases = 32.4 %) | cases `still_+4` 0.073 → 0.072 (with item 12) |
| 12 | `q_deaths_mean` | 0.208 → **0.212** | the channel's **size** grew again while its **delivery** stayed at zero: twenty days of silence after the withdrawn exercise (§3.11) against Ituri swabbing 8 bodies for 87 alerts on the anchor day, 50 % of Bas-Uélé's intercepted bodies swabbed or secured and none elsewhere, a swab blocked by a strike, three secured-unswabbed bodies at a Tshopo morgue, a positive body seized at Musienene. Upper anchor unchanged (WHO 26 July: 174 of 470 deaths = 37.0 %) | deaths 0.625 → 0.628 |
| 13 | `H_cases` | (0.25,0.26,0.17,0.11,0.21) → (0.27,0.27,0.16,0.10,0.20) → **(0.28,0.27,0.16,0.10,0.19)** | 0.01 further towards +1: the epicentre's laboratory backlog is **empty at the cut** and North Kivu's carry-over is 0.6 %, so the fast catch-up route is demonstrably clear for ~85 % of the burden. Held back by Bas-Uélé's 26 awaiting and 7-of-19 non-conformity, Nord-Ubangi's 16 carried over and its "absolute necessity" for a second platform, and Haut-Uélé's 3-of-13 laboratories | cases `still_+4` 0.073 → 0.072 |
| 14 | `H_deaths` | (0.14,0.19,0.18,0.13,0.36) → (0.12,0.17,0.18,0.14,0.39) → **(0.12,0.18,0.19,0.14,0.37)** | 0.02 **out** of >+4, reversing a three-week drift, on the first dated statement since the withdrawn exercise that a reconciliation is actually under way (§3.11). The mass stays heavily beyond +4 (0.37 against 0.19 for cases) because the source is single and sizeless, the Ituri exercise is twenty days silent, and a death that was never swabbed can only enter administratively | deaths `still_+4` 0.090 → 0.086 |
| — | every remaining parameter (`case_onset_to_specimen_*`, `case_specimen_to_count_*`, `onset_to_death_*`, `cte_death_to_report_*`, `regime_clip`, `q_cases_conc`, `q_deaths_conc`, `occurrence_tilt_r_sd`) | **unchanged** | their anchors (NEJM, Ebengo, Nash *et al.*, WHO) did not move, and the week's measured reporting environment is carried by the regime factor so the anchors stay pinned to their citations. `case_specimen_to_count_sdlog` is held **deliberately**: the *level* of specimen-side pending improved sharply but its *dispersion* across provinces did not (§3.6) | — |

### 5.5 Calibration

**(a) Against the NEJM onset→sample statistic.** The living channel's onset→specimen median draws
to **4.44 d** (NEJM point 4.8, 95 % CrI 3.5–7.8). The *pooled* case-side onset→specimen quantity,
which mixes in the post-mortem channel's whole onset-to-death interval, is necessarily longer and
must not be compared with 4.8 directly.

**(b) Against this outbreak's own direct onset→REPORT measurement.** Ebengo *et al.*'s
Gamma(5.335, 0.620) has mean **8.605 d**, median **8.074 d**. The model's marginal case delay has
median **8.123 d** — agreement to **0.05 d**. The two still differ in shape: the model's body is
slower in the first days (CDF at 3.5 d: 0.170 vs 0.049) and its tail fatter (at 14.5 d: 0.756 vs
0.928). Taking the gamma literally is the **`ebengo_shape`** scenario of §9 (headline **0.954**,
`still_+4` **0.023**): more missing now, recovered faster. The gap between the two is the honest
width of the case headline and is why the 90 % band runs 0.831–0.954.

**(c) Against the external delay range.** The model's case marginal (median 8.12 d) sits between
epiforecasts' Isiro-based ~4 d prior and Akhmetzhanov *et al.*'s 11.6 d mean for North Kivu
2018–19 / Tariq *et al.*'s terminal 11.9 d — inside the DRC-EVD literature range, nearer its slow
end, which is where a system with a province missing from its alert table belongs.

**(d) Deaths.** Marginal median **1.81 d** — same-day/next-day treatment-centre deaths mixed with a
community post-mortem channel whose central anchor is 3.675 d. Of the deaths announced in the cohort
week, the model implies about **38 %** occurred in that same week (92.0 of the 240.1
7-day-equivalent announced deaths in §7's central row, = 38.3 %), down from 40.1 % a week ago,
consistent with a slightly slower burial channel and a slightly lower `w_cte`.

**(e) Order-of-magnitude check on the >+4 death mass.** The model puts **8.6 %** of a week's
eventual deaths beyond four weeks. Applied to the 5 775 confirmed deaths accumulated over the
epidemic's ~27 weeks, that is ≈ **495** deaths nationally arriving after four weeks. The withdrawn
Ituri exercise alone would have delivered **314**, and Ituri is ~69 % of the burden. So the >+4 mass
is of the same order as what one observed exercise implies, still at its low end — which is why §11
again ranks the batch channel as the top uncertainty and why `big_batch` (`still_+4` = 0.150)
remains the relevant upside scenario.

### 5.6 An independent hand-check of the headline

`_handcheck.py` reproduces every `p_k` from three quantities only — the tabulated marginal delay
CDF, the cut, and `q`/`H` — using **log-linear interpolation** rather than the model's own
lognormal evaluation, i.e. a different numerical route. Because `cut_0` is a mixture this vintage,
the comparison is against the model's **pure-cut re-runs** (a mixture's median is not the mixture of
medians). For `cut_0 = 5`:

| occurrence day *u* | Mon 0 | Tue 1 | Wed 2 | Thu 3 | Fri 4 | Sat 5 | Sun 6 |
|---|---|---|---|---|---|---|---|
| delay available (d) | 5.5 | 4.5 | 3.5 | 2.5 | 1.5 | 0.5 | **−0.5** |
| `F(t)` cases | 0.3283 | 0.2509 | 0.1697 | 0.0910 | 0.0282 | 0.0010 | **0** |
| `F(t)` deaths | 0.7802 | 0.7358 | 0.6762 | 0.5920 | 0.4581 | 0.1648 | **0** |
| weight `w_u` | 0.1429 | 0.1429 | 0.1429 | 0.1429 | 0.1429 | 0.1429 | 0.1429 |

Cases: weighted sum **0.1242**, × (1 − q = 0.850) = **0.1055** against the model's pure-cut median
`p_0` of **0.1016** — a Jensen gap of 0.004, well inside the 0.02 tolerance. Deaths: 0.4867 × 0.788
= **0.3835** against **0.3823**. Every one of the **twenty** `p_k` values (two metrics × five
horizons × two cut readings) reproduces within **0.0090** (`_handcheck.json`), and `_check.py`
asserts it.

---

## 6. Results

### 6.1 Cumulative reported share of the week-47 cohort, `p_k` (medians)

| series | p_0 | p_+1 | p_+2 | p_+3 | p_+4 |
|---|---|---|---|---|---|
| cases | 0.097 | 0.514 | 0.761 | 0.873 | 0.928 |
| deaths | 0.372 | 0.718 | 0.815 | 0.875 | 0.914 |

### 6.2 The conditional weekly delay PMF (this *is* the delay distribution)

Mass of the eventually-reported cohort by the reporting week in which it arrives:

| metric | in-week (lag 0) | +1 | +2 | +3 | +4 | >+4 |
|---|---|---|---|---|---|---|
| **cases** | 0.097 | **0.414** | 0.243 | 0.110 | 0.053 | 0.072 |
| **deaths** | **0.372** | 0.337 | 0.090 | 0.054 | 0.032 | 0.086 |

Read across: a case cohort is **front-loaded into +1 and +2** (0.657 of everything between them) and
is 93 % complete by +4; a death cohort is **bimodal** — a large same-week mass from
treatment-centre deaths, then a +1 spike from the burial channel, then a long administrative tail.

### 6.3 Deliverable fractions — medians and 90 % intervals (full 10 %…90 % bands in the CSV)

**Cases**

| quantity | horizon | median | 90 % interval |
|---|---|---|---|
| `unreported_this_week` | 0 | **0.903** | 0.831 – 0.954 |
| `late_report_fraction` | +1 (w/e 2026-11-29) | 0.414 | 0.334 – 0.491 |
| `late_report_fraction` | +2 (w/e 2026-12-06) | 0.243 | 0.184 – 0.306 |
| `late_report_fraction` | +3 (w/e 2026-12-13) | 0.110 | 0.072 – 0.157 |
| `late_report_fraction` | +4 (w/e 2026-12-20) | 0.053 | 0.030 – 0.087 |
| `still_unreported_fraction` | +1 | 0.486 | 0.360 – 0.610 |
| `still_unreported_fraction` | +2 | 0.239 | 0.154 – 0.339 |
| `still_unreported_fraction` | +3 | 0.127 | 0.070 – 0.203 |
| `still_unreported_fraction` | +4 | **0.072** | 0.033 – 0.131 |

**Deaths**

| quantity | horizon | median | 90 % interval |
|---|---|---|---|
| `unreported_this_week` | 0 | **0.628** | 0.496 – 0.756 |
| `late_report_fraction` | +1 (w/e 2026-11-29) | 0.337 | 0.257 – 0.430 |
| `late_report_fraction` | +2 (w/e 2026-12-06) | 0.090 | 0.046 – 0.156 |
| `late_report_fraction` | +3 (w/e 2026-12-13) | 0.054 | 0.022 – 0.121 |
| `late_report_fraction` | +4 (w/e 2026-12-20) | 0.032 | 0.011 – 0.090 |
| `still_unreported_fraction` | +1 | 0.282 | 0.152 – 0.442 |
| `still_unreported_fraction` | +2 | 0.185 | 0.087 – 0.328 |
| `still_unreported_fraction` | +3 | 0.125 | 0.052 – 0.243 |
| `still_unreported_fraction` | +4 | **0.086** | 0.032 – 0.185 |

**How each CSV value is produced.** `unreported_this_week` is the 5th…95th percentile of
`1 − p_0` over the 400 000 draws; `late_report_fraction` at +k of `p_k − p_{k−1}`;
`still_unreported_fraction` at +k of `1 − p_k`. Percentiles are taken marginally and then forced
non-decreasing across the 19 levels (`np.maximum.accumulate`), which changes nothing at this sample
size but guarantees the ordering requirement exactly. Written to 3 decimals.

**Median coherence.** Σ late + `still_+4` − `unreported_this_week` = **−0.011** for cases and
**−0.029** for deaths. Quantiles do not add, so a small negative residual is expected and is the
right sign (the sum of marginal medians of positively-dependent positive parts understates the
median of their sum). The identities hold **exactly on every draw** (§5.2) and
`still_unreported` is non-increasing in k and ≤ `unreported_this_week` at **every one of the 19
quantile levels** — asserted 152 times in `_check.py`.

---

## 7. Implied late counts (context only — the deliverable is fractions)

`_implied_counts.py`. The Mon→Fri window is 5 of 7 days, so the 7-day-equivalent **announced**
total is recovered from the observed 330 cases / 182 deaths with a completion share measured on the
realised Mon→Fri shares of complete weeks: W43 0.638/0.705, W44 0.750/0.716, W45 0.756/0.772,
W46 0.738/0.745. The two-week pooled rule gives **0.7467 / 0.7580**, hence a 7-day-equivalent
announced total of **442.0 cases / 240.1 deaths** — almost exactly the realised week-46 totals of
442 / 239, i.e. a flat week.

Deconvolving the announced total to the occurrence cohort with the PMF of §6.2 and a flat weekly
growth rate (`announced = C · Σ_j f_j e^{−ρ j}`, the >+4 mass placed at 5.5 weeks):

| metric | implied cohort | in-week | +1 | +2 | +3 | +4 | >+4 | late total (+1…+4) |
|---|---|---|---|---|---|---|---|---|
| cases | **447** | 43 | 185 | 109 | 49 | 24 | 32 | **367** |
| deaths | **247** | 92 | 83 | 22 | 13 | 8 | 21 | **126** |

With the metric-specific partial-week tilts instead (ρ = +0.0122 / +0.0222 per week) the cohorts are
457 and 254 and every split scales by the same factor. **Nothing in the published CSV depends on any
of this**; the fractions come from the delay distribution and the cut.

**Queue cross-check.** On 19 November the two main provinces had **33** burials postponed against
**12** bodies swabbed. At the cohort week's own confirmation yield per body swabbed
(117 post-mortem confirmations ÷ 377 bodies swabbed over the matched days = **0.310**), those 33
postponed bodies carry an expected **10.2** confirmed deaths — **5.6 %** of the 182 deaths the series
shows for the cohort Mon→Fri. That is one day's visible queue only, and it is the same order as the
model's +1 death mass, which is reassuring rather than decisive.

---

## 8. Comparison with the 2026-11-17 vintage, and what changed

### 8.1 What the series has since revealed — five ex-post tests

1. **The cut convention is vindicated.** Last week's corpus ended at data day 2026-11-14 with data
   days 11-15 and 11-16 absent. Both were in fact published on the following day (11-16 and 11-17),
   and both are now in the series at 11 432 / 5 593 and 11 504 / 5 630. **Verdict: ingestion lag,
   not publication pause** — which is what licenses `cut_0 = 5` this week (§2.3, §3.2).
2. **The week-46 cohort filled in as projected, slightly below.** Last week's 7-day-equivalent
   announced projection was **451.5 cases / 242.0 deaths**; the realised complete week 46 is
   **442 / 239**, errors of **+2.16 %** and **+1.25 %**. The completion rule it used (0.8548 /
   0.8844 Mon→Sat) was a little low against the realised **0.8733 / 0.8954**.
3. **No revision of the W46 totals, and WHO agrees with the series to the unit** (442 / 239, §3.9).
   Last week's assumption that the series is not restated continues to hold.
4. **The batch channel did not fire.** The Ituri harmonisation is now **twenty** days un-reapplied
   and no cohort-week death increment approaches the dump screen. Last week's placement of
   `H_deaths` mass beyond +4 has not been contradicted; this week it is relaxed by 0.02, and only
   because a reconciliation is now dated.
5. **Last week's horizon-0 fraction cannot be scored directly, and will not be.** It is a fraction
   of the W46 cohort **by onset / date of death**, and the repository has no occurrence-date data at
   all (§4.1). Only the auxiliary quantities above are observable.

### 8.2 Architecture check

Resetting **every** parameter, including the cut and the new mixture, to its 2026-11-17 value
(`ALL_as_prev`, 120 000 draws) reproduces cases **0.899 / 0.066** and deaths **0.610 / 0.083**
against the 2026-11-17 published **0.898 / 0.066** and **0.610 / 0.083** — within Monte-Carlo noise
(≤ 0.001). The machine is unchanged; everything below is parameters.

### 8.3 Side by side, and what moved

| series | p_0 | +1 | +2 | +3 | +4 | >+4 | `unreported_this_week` | `still_+4` |
|---|---|---|---|---|---|---|---|---|
| cases, 2026-11-17 (`cut_0`=5) | 0.102 | 0.416 | 0.245 | 0.109 | 0.051 | 0.066 | 0.898 | 0.066 |
| cases, this vintage at **`cut_0`=5** (matched) | 0.102 | — | — | — | — | 0.072 | **0.898** | **0.072** |
| **cases, this vintage, published (mixture)** | **0.097** | 0.414 | 0.243 | 0.110 | 0.053 | **0.072** | **0.903** | **0.072** |
| deaths, 2026-11-17 (`cut_0`=5) | 0.390 | 0.340 | 0.083 | 0.048 | 0.030 | 0.083 | 0.610 | 0.083 |
| deaths, this vintage at **`cut_0`=5** (matched) | 0.382 | — | — | — | — | 0.085 | **0.617** | **0.085** |
| **deaths, this vintage, published (mixture)** | **0.372** | 0.337 | 0.090 | 0.054 | 0.032 | **0.086** | **0.628** | **0.086** |

**Decomposition of the moves.**

- **Cases, 0.898 → 0.903 (+0.005).** Entirely the cut mixture: at a matched `cut_0 = 5` the case
  headline is **0.898**, identical to last week. The parameter changes net to zero for cases — a
  slower post-mortem share (`w_pm` 0.318 → 0.341, +0.003) against a slightly faster regime and a
  slightly smaller case batch channel. `still_+4` rises 0.066 → 0.072, almost all of it from the
  slower, much wider burial channel feeding the case post-mortem leg.
- **Deaths, 0.610 → 0.628 (+0.018).** About 0.007 is the parameter set at a matched cut (slower and
  wider burial channel +0.005, lower `w_cte` +0.002, larger `q_deaths` +0.003, against a faster
  regime) and about 0.011 is the cut mixture. `still_+4` is near-flat at 0.083 → 0.086: the larger
  `q_deaths` pushes it up, the 0.02 of `H_deaths` mass moved out of >+4 pulls it down.
- **The intervals widened on both metrics**, by design: cases 90 % band 0.120 → 0.123 wide, deaths
  0.247 → 0.260. Three separate widenings — `w_pm_conc` 25 → 22, `w_cte_conc` 16 → 15,
  `death_to_pm_result_sdlog` → U(0.80, 1.38) — plus the cut mixture, against no narrowing anywhere.

---

## 9. Sensitivity (`_sensitivity.json`, 120 000 draws per scenario)

`unreported_this_week` / `still_unreported_+4`, medians:

| scenario | cases | deaths |
|---|---|---|
| **base (published)** | **0.903 / 0.072** | **0.628 / 0.086** |
| `cut0_5_pure` — publication reading alone, **matched to 2026-11-17** | 0.898 / 0.072 | 0.617 / 0.085 |
| `cut0_4_pure` — anchor-literal reading alone | 0.938 / 0.076 | 0.706 / 0.087 |
| `cut0_6_pure` — spec-literal "end of Sunday" | 0.850 / 0.068 | 0.525 / 0.085 |
| `cut0_minus1_prob_half` — equal weight on the two readings | 0.920 / 0.074 | 0.665 / 0.086 |
| `fast_cases` — onset→specimen median × 0.75 | 0.878 / 0.065 | — |
| `slow_cases` — onset→specimen median × 1.25 | 0.922 / 0.081 | — |
| `slow_aggregation` — specimen→count median U(0.80, 2.40) | 0.917 / 0.074 | — |
| `no_batch` — `q = 0` on both metrics | 0.886 / 0.052 | 0.523 / 0.015 |
| `big_batch` — `q_cases` 0.30, `q_deaths` 0.40 | 0.921 / 0.090 | 0.719 / 0.150 |
| `q_deaths_at_harmonisation_rate` (314/3 727 at the time) | — | 0.565 / 0.043 |
| `q_deaths_at_who_upper_anchor` (174/470 = 37.0 %) | — | 0.704 / 0.140 |
| `flat_growth` — no tilt uncertainty at all | 0.903 / 0.072 | 0.627 / 0.086 |
| `tilt_cases_partial` / `tilt_deaths_partial` | 0.903 / 0.904 | 0.628 / 0.629 |
| `tilt_complete_week_cases` (−0.00508/day) | 0.902 / 0.072 | 0.625 / 0.086 |
| `tilt_intraweek_reported_line` (−0.153/day, the cohort's own result-date slope) | 0.874 / 0.070 | 0.566 / 0.085 |
| `regime_as_prev` (+0.010) | 0.903 / 0.072 | 0.628 / 0.086 |
| `w_pm_as_prev` (0.318) | 0.900 / 0.070 | — |
| `w_cte_as_prev` (0.382) | — | 0.626 / 0.085 |
| `q_as_prev` (0.155 / 0.208) | 0.904 / 0.073 | 0.625 / 0.084 |
| `H_as_prev` | 0.903 / 0.073 | 0.627 / 0.090 |
| `death_pm_as_prev` (median and sd-log) | 0.905 / 0.066 | 0.623 / 0.080 |
| `conc_as_prev` (`w_pm_conc` 25, `w_cte_conc` 16) | 0.903 / 0.072 | 0.627 / 0.086 |
| **`ALL_as_prev` — architecture check** | **0.899 / 0.066** | **0.610 / 0.083** |
| `death_pm_full_meanratio_queue` — the full +135 % queue move | 0.904 / 0.088 | 0.671 / 0.101 |
| `death_pm_pooled_queue` — the pooled −15 % queue move | 0.903 / 0.065 | 0.602 / 0.080 |
| `w_pm_at_cohort_reading` (0.3545) / `w_pm_at_pooled_reading` (0.3355) | 0.905 / 0.902 | — |
| `w_cte_at_cohort_reading` (0.3641) / `w_cte_at_pooled_reading` (0.3877) | — | 0.632 / 0.624 |
| `w_cte_at_who_two_thirds` (0.333) | — | 0.642 / 0.087 |
| `ebengo_shape` — this outbreak's own onset→report gamma, taken literally | 0.954 / 0.023 | — |

**What the table says.** The published case headline is robust to everything except the cut
convention and the case delay *shape*: the whole parameter set, unwound one at a time, moves it by
at most 0.005, while the cut spans 0.850–0.938 and `ebengo_shape` reaches 0.954. The death headline
is more parameter-sensitive — the batch channel alone spans 0.523–0.719 — but again the cut is the
single widest lever (0.525–0.706). `still_+4` is governed almost entirely by `q` and `H`: zero batch
channel takes the death figure to 0.015, the WHO upper anchor to 0.140.

---

## 10. Self-check

`_check.py` runs **1 858 assertions; 0 failures**. In summary:

- **Frame re-derived independently** from the processed CSV: `current_week_ending` = 2026-11-22 (a
  Sunday, ISO week 47), cohort Monday 2026-11-16, `anchor_date` = 2026-11-20 (a **Friday**, day 4),
  anchor 11 762 / 5 775, `cut_0` = 5 on the publication rule with the cut data day 2026-11-21 **not**
  the anchor, the anchor-literal cut exactly one day earlier, and the realised mixture weight
  matching its 0.12 target.
- **Right-truncation**: exactly five cohort data days in the series and in the SitRep record; the
  Saturday and Sunday absent from both; the structural floors 1/7 at `cut_0` = 5 and 2/7 at 4, with
  both published headlines above the applicable floor.
- **Counts**: cohort Mon→Fri 330 / 182; like-for-like previous week 326 / 178; complete W46 442 /
  239 and W45 458 / 228; **WHO's week-46 total agrees with the series to the unit**.
- **Series integrity**: monotone in cases throughout; no row with one metric only; seven past data
  days (including last week's anchor 11 376 / 5 568) unchanged; last date 2026-11-20.
- **Reconciliation**: the death split closes 12/12 and matches the series on exactly 11 of 12, the
  exception being 2026-11-16; the laboratory identity holds 5/5 with positives 72/109/67/43/39; the
  stated cumulative reconciles to the series with zero gap on all five days.
- **Dump screen**: the case exceedance is exactly 2026-11-17 and is closed by the laboratory
  identity; no death exceedance; no health-zone reactivation inside the cohort week and the 68/248
  counts unchanged on all five days.
- **Burial channel**: the parser reproduces all three of the previous vintage's queue depths
  (0.662 / 0.316 / 0.431, mean 0.469); the cohort mean 1.103 and pooled 0.381 against the previous
  week's 0.448 disagree in direction, as stated; throughput 75.4 against 79.4 (−5.0 %) with minima
  12 against 65; and the burial median was moved by strictly **less** than the mean-of-ratios queue
  reading alone would justify.
- **Pending counts**: North Kivu 118/250 then 1/165, Ituri 60 then 0/320, Nord-Ubangi 51 blocked,
  the peripheral counts of 19 November present.
- **Publication**: lag 1 on 58 of 59 with the single 2026-10-11 exception; the anchor published
  2026-11-21, on or before the week end; the pharma wording confirming the convention; the ex-post
  ingestion verdict.
- **CSV**: header byte-identical to the required schema and to the previous vintage's; 18 rows in
  the same order; `forecast_date` / `anchor_date` / `current_week_ending` / `country` correct on
  every row; the 18 (metric, quantity, horizon) keys exactly as required; `horizon_week_ending`
  equal to the four run-parameter Sundays; every value in [0, 1] and written to 3 decimals; the 19
  quantiles ascending on every row; the median identity residual within 0.035; `still_unreported`
  non-increasing in k and ≤ `unreported_this_week` at every quantile level; medians agreeing with
  the diagnostics.
- **Model internals**: coherence re-asserted on 40 000 fresh draws; `ncdf` against six closed-form
  normal values to 1e-10; `gammainc_lower` against the exponential and error-function special cases
  to 2e-9; the hand-check reproducing all twenty `p_k` within 0.0090 by a different numerical
  route; the base case lying between the two pure-cut readings.
- **Provenance and process**: every `PARAMS` entry carries a justification and its 2026-11-17 value;
  the regime scorecard sums exactly to `regime_log_mean`, with the testing and pending charges
  negative and the security charge positive; the calibration anchors inside their published
  intervals; mobility staleness established; no `prior_forecasts` mount; the architecture check
  reproducing the 2026-11-17 published medians; and the ex-post week-46 projection errors
  (+2.16 % / +1.25 %).

---

## 11. Main uncertainties, ranked

1. **The cut convention (new at the top this week).** `cut_0` = 4 or 5 is worth 0.040 on the case
   headline and 0.089 on deaths — larger than every parameter in the model put together. The
   evidence for 5 is strong but *indirect*: it rests on the proof that last week's identical corpus
   shortfall was an ingestion lag, not on observing the 2026-11-21 report. A reader who prefers the
   anchor-literal reading should use `cut0_4` (cases 0.938, deaths 0.706); one who prefers the
   spec-literal end-of-Sunday reading, `cut0_6` (0.850 / 0.525).
2. **The batch channel `q` and its timing `H`.** One observed exercise, withdrawn, twenty days
   silent; one dated but sizeless statement that a standardisation is pending. `no_batch` and
   `big_batch` span 0.523–0.719 on the death headline and 0.015–0.150 on `still_+4`. The
   order-of-magnitude check (§5.5e) says the >+4 death mass is, if anything, still low.
3. **The case delay *shape*.** The model's median agrees with Ebengo *et al.* to 0.05 d but its body
   is slower and its tail fatter; `ebengo_shape` gives 0.954 now and 0.023 after four weeks — more
   missing, recovered faster. No current-outbreak measurement can arbitrate.
4. **The burial channel's direction.** The two readings of the same queue disagree in sign
   (+135 % mean-of-ratios against −15 % pooled), and the week contains a two-day collapse in swabbing
   with no previous-week counterpart. The two scenarios span 0.602–0.671 on the death headline.
5. **The community / treatment-centre split.** WHO confirms INSP's week-46 split to the unit but
   contradicts its week-45 split by 2.7 pt, and WHO's own press conference is reported putting
   `w_cte` near 0.33 against the cohort's 0.36. Worth ±0.015 on the death headline.
6. **The occurrence tilt inside the week.** Flat is where every week-over-week reading and
   epiforecasts' posterior sit, but the cohort's own result-date line falls at −0.153/day; taking
   that literally would cut the case headline to 0.874 and deaths to 0.566. It is almost certainly
   a laboratory-throughput artefact rather than an occurrence signal, which is why it is a scenario
   and not the base case.
7. **Testing scale-up as a confounder.** Rising throughput at falling positivity both accelerates
   catch-up and surfaces older samples; with denominators that mix re-samples, post-mortem swabs and
   new suspects, and that cover only transmitting laboratories, the two cannot be separated. The
   regime charge of −0.008 is a judgement, sized but not measured.
8. **A newly insecure epicentre at the cut.** The Djugu clashes began on the cohort Sunday itself
   and a response team is reported trapped at Mangala. If that persists it will slow the +1 and +2
   catch-up that this note's case PMF front-loads; nothing in the permitted evidence yet quantifies
   it.
