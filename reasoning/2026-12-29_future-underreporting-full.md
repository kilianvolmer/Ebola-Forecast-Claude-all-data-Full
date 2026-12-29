# Reporting-delay / backfill nowcast — most recent reporting week
## 2026 Bundibugyo virus disease outbreak, Democratic Republic of the Congo

| | |
|---|---|
| **forecast_date** | **2026-12-29** (Tuesday) |
| **information cutoff** | 2026-12-29T01:14:00Z |
| **current_week_ending** | **2026-12-27** (Sunday) — ISO week **2026-W52**, Mon 2026-12-21 → Sun 2026-12-27 |
| **anchor_date** | **2026-12-25** (**Friday — the cohort week's fifth day**), cumulative **14 001** confirmed cases / **7 066** confirmed deaths |
| **country** | DRC only |
| **output** | `forecasts/future_underreporting/2026-12-29_full.csv` — 18 rows (2 metrics × (1 + 4 + 4)) |

> **Headline.** Of the week-52 cohort that will eventually be reported as confirmed,
> **90.5 %** of cases (90 % interval 0.824–0.956) and **62.5 %** of deaths (0.470–0.759) were
> **not yet** in the national totals at the end of that week. Four weeks of backfill recover
> 0.905 − 0.079 = **0.826** of the cases (**91 %** of everything the delay will ever return) and
> 0.625 − 0.094 = **0.531** of the deaths (**85 %**).

> **What is genuinely new this week — three things, all of them firsts.**
> **(1) The cohort week is COMPLETE in the record.** All seven data days, SitReps **N°221–N°227**,
> are in `data/spread-summaries/spread_summary.json`. Every previous vintage of this note had to
> complete a six-day window with an estimated Sunday share; this one does not, and the
> partial-window correction that has been the single largest methodological wart since
> 2026-11-10 is **not applied at all**.
> **(2) The batch channel visibly DELIVERED, for the first time in the record.** SitRep **N°226**
> (data day 26 December) states among its highlights that *"the data of the Kayna and Alimbongo
> health zones (North Kivu Province) have been harmonised"*, revising **Kayna 3 → 20 confirmed
> cases and 2 → 7 deaths** and **Alimbongo 6 → 22 cases and 4 → 13 deaths** — **+33 cases and
> +14 deaths** added retroactively, with no new case notified in either zone that day. The
> national cumulative that day moved **+34 cases and +14 deaths more than the announced daily
> line**, so the harmonisation accounts for essentially the whole discrepancy. Both zones had
> been classified by WHO's 11 December briefing deck as *non-active* (Alimbongo) and *controlled*
> (Kayna), so the mass delivered belonged to occurrence weeks **several weeks earlier**.
> **(3) The previous vintage's new cut branch was partly falsified, in a useful way.** The
> 2026-12-22 note introduced a `cut_0 = 4` "series reading" at weight 0.10 because the processed
> series' 2026-12-19 row carried blank confirmed-count cells, and justified the weight partly on
> the belief that such gaps never fill (2026-10-07 and 2026-10-08 never did). **That row has
> since filled** — 13 637 / 6 843, exactly the narrative value. The branch weight is cut to 0.06.

> **Also new, and pushing the other way.** A dated, quantified block of deaths that is explicitly
> **not** in the national figures: INSP records for 27 December that *"the salient point for
> Tshopo remains the confirmation of Ebola on the island of Kisanga at Kisangani, after more than
> 30 community deaths, announced on 26 December 2026 by the provincial Minister of Health without
> the number of cases being communicated, so the extent of the transmission detected on the island
> is not reflected in the province's published figures, which still record no new confirmed case
> that day."* Tshopo's burial chain swabbed **no body at all** on 23 and on 26 December.

> **Net effect: cases flat, deaths marginally faster.** At the pure publication cut
> (`cut0_5_pure`, directly comparable with every earlier vintage) cases are **0.908** against last
> week's 0.906 and deaths **0.632** against 0.634. The published death median falls from 0.631 to
> 0.625 mostly because the complete week shows a **higher treatment-centre death share** (0.394
> against 0.378) and because the cut-4 branch is lighter.

> **What this is.** For the cohort of DRC cases whose **symptom onset** (and deaths whose **date of
> death**) falls inside ISO week 52 **and that will eventually be reported as confirmed**, this
> note estimates the fraction **not** yet in the national totals as of the end of that week
> (`unreported_this_week`, horizon 0), the **incremental** fraction arriving as late reports in
> each of the next four reporting weeks (`late_report_fraction`, +1…+4), and the **cumulative**
> fraction still missing at the end of each of those weeks (`still_unreported_fraction`).
>
> **Denominator.** Every fraction is of the **eventually-reported** week-52 cohort. Occurrences
> that are **never** reported are excluded; they belong to the separate permanent under-reporting
> task (`forecasts/underreporting/`). `still_unreported_fraction` at **+4** is the share of
> *recoverable* reports still in flight after four weeks — **very late reports, not
> never-reported ones**. The distinction does heavy work this week: of the Kisanga island deaths,
> some will be recovered administratively (this task) and some never will be (the other task),
> and **nothing in the repository separates them**. That is why `q_deaths` rose only 0.010.
>
> **What this is not.** Not a four-week count forecast. The counts in §7 are context only.

---

## 1. Sources

### 1.1 In-repo — every current-outbreak figure in this note traces to one of these

| File | What was used | Coverage used |
|---|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | national cumulative confirmed cases / deaths by INSP SitRep **data day**; every weekly total, every daily increment, the anchor, the backlog-dump screen and the revision check in §2–§3 | 2026-05-14 → **2026-12-27** (219 DRC rows; the 2026-12-26 and 2026-12-27 rows carry **blank** confirmed cases/deaths) |
| `data/processed/DRC_numerical_data_daily_metadata.json` | anchor provenance; the INSP fallback record for data day 2026-12-27 (SitRep N°227) | — |
| `data/spread-summaries/spread_summary.json` | the per-SitRep **national daily line** for **N°221–N°227** (data days 2026-12-21 → 2026-12-27) and for N°214–N°220 (complete W51): new confirmations, community deaths, treatment-centre deaths, stated day total, stated cumulative totals, affected health zones; the **Kayna / Alimbongo harmonisation highlight and the two revised zonal entries**; `report_history` (publication lag, **96** INSP data days since 2026-09-20) | INSP to **2026-12-27** |
| `data/context-summaries/context_summary.json` | the Ituri/Tshopo data-harmonisation record (§3.9); the national contact-follow-up series; the alert-table provincial coverage; the laboratory-pillar narrative; the **Kisanga island record**; Tshopo's blocked burial chain; the security, refusal and stoppage items; the Haut-Uélé and Bas-Uélé reporting-weakness records | to **2026-12-27** |
| `data/npi-summaries/npi_summary.json` | provincial samples **received / analysed** on every cohort and previous-week day; burial alerts, burials carried out, bodies **swabbed**, swab failures and alerts **postponed** for Ituri, North Kivu and Tshopo on every cohort day; the national alert table | to 2026-12-27 |
| `data/pharma-summaries/pharma_summary.json` | **only** the publication convention in INSP's own words — *"INSP reported for D (reported D+1)"* — present on **all seven** cohort data days, which fixes the publication-based cut (§2.3). Nothing else in this file is read or used | to 2026-12-27 |
| `data/web_research/flexible_summary.json` | the delay anchors (Ebengo *et al.*; the NEJM onset-to-sample statistic); the **epiforecasts BVDOutbreakSize** record, re-read at this cut-off (record 29); the **WHO 11 December 2026 Member-State briefing deck** (record 434), for the onset-to-notification average and the health-zone activity classification that dates the Kayna/Alimbongo backfill; the Preprints.org entry–exit-ratio preprint (record 388, v2 of 21 December 2026) with its lengthening outcome-recording lag | to 2026-12-29 |
| `data/web_research/acceptance_summary.json` | the **Kisanga island** cluster as reported by two Congolese outlets (records 260, 262) — community refusal preceding confirmation, post-mortem sampling blocked | to 2026-12-29 |
| `data/web_research/other_findings_summary.json` | the **CODECO attacks on Drodro of 18 and 22 December** and the suspension of seven humanitarian organisations (record 153) | to 2026-12-29 |
| `data/web_research/effectiveness_summary.json`, `screened_sources.json`, `flexible_screened_sources.json` | screened; no further reporting-delay content used | to 2026-12-29 |
| `data/raw/bdbv2026_mobility_data/` + `data/processed/README_bdbv2026_mobility_data.md` | manifest `checked_at` **2026-07-27T00:18:32Z**, unchanged; the mirror predates the cohort Monday by **21.0 weeks** | — |
| `forecasts/future_underreporting/2026-12-22_full.csv`, `2026-12-15_full.csv` and the matching reasoning and code files | the previous vintages, used as a **prior** and as an **ex-post test** (§8), not copied. **No `prior_forecasts/` mount is present** (checked; absent), so the in-repo copies were used | — |

**Revision check — nothing has been restated.** The processed series is monotone non-decreasing in
both metrics throughout, no row carries one metric only, and **every data day the 2026-12-22
vintage quoted is unchanged**: 2026-12-18 = 13 566 / 6 800, 2026-12-12 = 13 210 / 6 598,
2026-12-11 = 13 158 / 6 575, 2026-12-09 = 13 037 / 6 495, 2026-12-05 = 12 758 / 6 332,
2026-12-04 = 12 668 / 6 289, 2026-11-30 = 12 426 / 6 122, 2026-11-29 = 12 366 / 6 082,
2026-11-22 = 11 886 / 5 832, 2026-10-31 = 10 467 / 5 103, and the 2026-10-30 death cell still
carries the **pre-harmonisation** 5 058 (`frame.revision_check`, re-asserted independently in the
check script straight from the CSV). The 29 October Ituri harmonisation (+314 deaths) has now gone
**fifty-nine days** without being re-applied.

**Quotation discipline.** Every INSP sentence this note relies on for a number — every laboratory
line, every burial-queue reading, every contact-follow-up and alert-table figure, the two
harmonisation sentences and the Kisanga sentence — is asserted **verbatim present** in the in-repo
corpus by the frame builder before it is used (`frame.verified_quotations`, **74** fragments,
**0** failures). If a wording changes upstream, the frame builder stops rather than silently
mis-parsing.

**Mobility note.** The mirror carries **no cohort-week reporting signal** and contributes nothing
quantitative; it is **21.0 weeks** stale at the cohort Monday. Its only bearing is structural: the
corridors it maps are the same peripheral areas (Bas-Uélé, Nord-/Sud-Ubangi, Tshopo) where INSP
reports the weakest upward data flow — a qualitative argument for a fat right tail, not a model
input.

**Safety boundary.** Only population-level surveillance and reporting-delay statistics were taken
from any source. The pharma summary, which is largely clinical, was read **only** for the
publication-date wording. Records that are operational biological-methods material — trial
registrations, treatment or prophylaxis regimens, sequencing or diagnostic procedure — were
**not opened, summarised, transformed or used**, and nothing in this note or in the code depends
on them. From the laboratory narrative only aggregate counts of samples **received** and
**analysed** were taken; from the burial narrative only aggregate counts of bodies **swabbed** and
alerts **postponed**.

### 1.2 Web — methods, delay anchors and forecast context (no current-outbreak counts taken from here)

- **ECDC, communicable-disease-threat page for the 2026 multi-country Ebola event**,
  <https://www.ecdc.europa.eu/en/public-health-events/2026-eip-00026/2026-12-17>, page dated
  **17 December 2026**, fetched 2026-12-29. Two things are used, both qualitative. (i) ECDC states
  verbatim: *"Data reported by DRC on confirmed cases and deaths are under continuous review and
  harmonisation."* That is independent, dated confirmation that the batch/reconciliation channel
  modelled here is a real feature of this surveillance system and not an artefact of one SitRep.
  (ii) ECDC's own cut lags INSP's by two days (an update dated 17 December carries *"data up until
  15 December"*), which is a reminder that the downstream aggregator chain adds delay on top of
  the one estimated here. ECDC's quoted DRC totals at that cut (13 392 / 6 710 as of data day
  15 December) **agree exactly** with the in-repo series, so there is no disagreement to record.
- **epiforecasts, *BVDOutbreakSize*** — <https://epiforecasts.io/BVDOutbreakSize/dev/estimates/summary>.
  Read from the in-repo record `data/web_research/flexible_summary.json` #29, whose latest entry was
  **retrieved 2026-12-29** (page last updated 2026-12-22, data as of **2026-12-18**). Latest growth
  rate **−0.011 to +0.001 /day** (30 % CrI; −0.031 to +0.022 at 90 %), midpoint **−0.005**; its
  13 566 laboratory-confirmed cases at the cut-off reproduce the in-repo series at data day
  2026-12-18 exactly. Used only as the external anchor for `occurrence_tilt_r_mean`.
- **Nowcasting / reporting-delay method references** (no outbreak numbers taken):
  Höhle & an der Heiden, *Bayesian nowcasting during the STEC O104:H4 outbreak in Germany, 2011*
  (<https://staff.math.su.se/hoehle/pubs/hoehle_anderheiden2014-preprint.pdf>) — the
  occurred-but-not-yet-reported formulation used here; van de Kassteele *et al.* (bivariate
  P-splines with unimodality in delay and near-zero mass at a maximum delay — the shape
  constraints the lognormal components satisfy by construction); McGough *et al.* (occurrence
  intensity × delay PMF); Park *et al.* (double-interval-censoring continuity correction);
  and the *Nowcast-It* toolbox (<https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12737790/>), which
  demonstrates non-stationary delay estimation on publicly available weekly DRC Ebola data and is
  the reason the delay distribution here is re-estimated every week rather than carried forward.
  Akhmetzhanov *et al.* (North Kivu 2018-19, mean reporting delay **11.6 d**) remains the external
  upper bracket on the case-channel marginal delay; all searched 2026-12-29.
- Searched and found **nothing**: no published nowcast, right-truncation correction or reporting
  triangle for this outbreak exists at the cut-off. WHO's Disease Outbreak News plots cases by
  **date of notification**, not onset, so it adds no delay information.

### 1.3 Scripts written for this vintage (all under `reasoning/code/`)

| Script | What it does |
|---|---|
| `2026-12-29_future-underreporting-full_frame.py` | builds `…_frame.json` from in-repo files only; 74 verbatim quotation assertions |
| `2026-12-29_future-underreporting-full_model.py` | the estimator; writes the CSV and `…_diagnostics.json` (400 000 draws, seed 20261229) |
| `2026-12-29_future-underreporting-full_handcheck.py` | reproduces all 30 `p_k` by a different numerical route; `…_handcheck.json` |
| `2026-12-29_future-underreporting-full_sensitivity.py` | **64** scenarios, 120 000 draws each; `…_sensitivity.json` |
| `2026-12-29_future-underreporting-full_implied-counts.py` | §7 context counts; `…_implied-counts.json` |
| `2026-12-29_future-underreporting-full_check.py` | **2 038** independent assertions; re-derives the frame straight from the CSV |

---

## 2. Frame

### 2.1 Country
DRC only. No Uganda or other-country figure enters anything here.

### 2.2 Week and anchor

`forecast_date` 2026-12-29 is a **Tuesday**; the latest Sunday on or before it is **2026-12-27**,
which is `current_week_ending` and the end of **ISO week 2026-W52** (Mon 2026-12-21 → Sun
2026-12-27). The DRC series' last row carrying confirmed cases or deaths is **2026-12-25**, so
`anchor_date` = **2026-12-25** and `anchor` = **14 001 cases / 7 066 deaths**. The anchor is the
cohort week's **Friday**, four days after the cohort Monday.

| data day | SitRep | new cases | community deaths | treatment-centre deaths | stated day deaths | stated cumulative | series row |
|---|---|---|---|---|---|---|---|
| Mon 2026-12-21 | N°221 | 50 | 24 | 14 | 38 | 13 759 / 6 917 | 13 759 / 6 917 |
| Tue 2026-12-22 | N°222 | 69 | 26 | 12 | 38 | 13 828 / 6 955 | 13 828 / 6 955 |
| Wed 2026-12-23 | N°223 | 47 | 12 | 7 | 19 | 13 875 / 6 974 | 13 875 / 6 974 |
| Thu 2026-12-24 | N°224 | 71 | 28 | 15 | 43 | 13 946 / **7 021** | 13 946 / 7 021 |
| Fri 2026-12-25 | N°225 | 55 | 25 | 20 | 45 | 14 001 / 7 066 | **anchor** 14 001 / 7 066 |
| Sat 2026-12-26 | N°226 | 47 | 14 | 20 | 34 | **14 082 / 7 114** | **blank** |
| Sun 2026-12-27 | N°227 | 59 | 17 | 9 | 26 | 14 141 / 7 139 | **blank** |
| **Mon–Sun** | | **398** | **146** | **97** | **243** | Δ **+432 / +260** | — |

The community + treatment-centre split closes **exactly** against INSP's stated day total on
**7 of 7** cohort days (146 + 97 = 243), and the series agrees with the narrative cumulative on
every day it carries (Mon–Fri). The **announced-new** total (398 / 243) and the **cumulative
delta** (432 / 260) differ by **+34 cases and +17 deaths** — the silent-restatement channel of
§3.8, of which +33 / +14 is the Kayna/Alimbongo harmonisation.

Complete weeks for comparison (series cumulative deltas): **W51** (14–20 Dec) 431 / 244,
**W50** 438 / 251, **W49** 474 / 302, **W48** 480 / 250.

### 2.3 Cut convention — a **three-point mixture**, `cut_0 ∈ {4, 5, 6}` with weights 0.06 / 0.79 / 0.15

**The publication reading, `cut_0 = 5` (weight 0.79) — the base, as in every vintage.**
Everything INSP published on or before Sunday 2026-12-27 is everything through data day
**Saturday 2026-12-26**, five days after the cohort Monday. Four repository facts pin it, one of
them new and decisive:

1. the INSP publication lag is **1 day on 94 of the 96 data days since 2026-09-20**, the only
   exceptions being data days 2026-10-01 and 2026-10-11 (`frame.insp_publication_lag`);
2. the pharma summary states the convention in INSP's own words on **all seven** cohort days —
   *"INSP reported for D (reported D+1)"* (`frame.publication_convention_pharma`, 7/7);
3. **new:** the spread summary carries the publication date **inside the sentence that reports the
   cut day** — *"INSP's situation report N°226 for the reporting day of 26 December 2026
   (published 27 December 2026)"* — and for the following day *"N°227 … 27 December 2026
   (published 28 December 2026)"*. For the first time the cut is fixed by INSP's own explicit
   publication date rather than inferred from a lag distribution;
4. consequently the corpus now extends **one data day past the cut** (last data day 2026-12-27,
   published 2026-12-28), which is itself informative — see the cut-6 branch.

**The series reading, `cut_0 = 4` (weight 0.06, down from 0.10).** `anchor_date` is 2026-12-25
because the 2026-12-26 and 2026-12-27 rows have blank confirmed-count cells. A reader who takes the
processed series as the whole of "what has been reported" is at cut 4. The weight falls because the
previous vintage's stated justification has been **falsified in the direction of a lower weight**:
the 2026-12-19 blank row **filled** (§8.1). It is not dropped to zero because *two* cohort rows are
blank rather than one, and because 2026-10-07/08 still have not filled.

**The data-day reading, `cut_0 = 6` (weight 0.15, held).** "As of" data day 2026-12-27. Unlike at
every previous vintage, that row **is** observed (SitRep N°227, 14 141 / 7 139) — the branch is no
longer counterfactual. But it was published on 2026-12-28, after the week ended, so a reader at the
week's end demonstrably could not have had it. Those two cut in opposite directions and the weight
is held, as it has been since 2026-09-29.

Each draw carries **ONE** cut sequence, so the coherence identities are exact on every draw; the
mixture widens both tails. All three pure readings are published as scenarios:
`cut0_4_pure` (cases 0.944 / deaths 0.716), `cut0_5_pure` (**0.908 / 0.632** — the like-for-like
comparison with every earlier vintage), `cut0_6_pure` (0.864 / 0.544);
`cut0_mixture_as_prev` (0.907 / 0.629) shows what last vintage's 0.10 weight would give.

### 2.4 Horizons

| horizon | `horizon_week_ending` = `horizon_date` | cut, days after cohort Monday |
|---|---|---|
| 0 | 2026-12-27 | 5 (4 with prob 0.06; 6 with prob 0.15) |
| +1 | 2027-01-03 | 12 |
| +2 | 2027-01-10 | 19 |
| +3 | 2027-01-17 | 26 |
| +4 | 2027-01-24 | 33 |

---

## 3. Evidence

### 3.1 Corpus completeness — **seven of seven, a first**

All seven cohort data days are in the SitRep narrative; five of seven are in the numerical series.
No cohort day is missing a case count, a death split or a stated cumulative total. This removes the
completion rule from §7 and the partial-window correction from §3.7 entirely.

### 3.2 The case series still cannot be shown to be a laboratory-result-date series

INSP's national sentence *"of N samples analysed, M (x %) were positive"* appears for the last time
on data day **2026-12-05** and for **no cohort day** — a third consecutive vintage without it. What
survives is the death-split identity (7/7) and the cumulative reconciliation (5/5 on the days the
series carries). The consequence is handled in exactly two places: `case_specimen_to_count_sdlog` is
**widened** one notch to [0.55, 1.20] (§5.4 item 11) and the regime scorecard carries an
observability charge (§3.10f).

### 3.3 Magnitude of right-truncation

Under the publication cut the cohort **Sunday has −0.5 days of delay available**, so its
occurrences cannot be reported at horizon 0 under *any* delay shape. With the model's occurrence
weights that alone bounds `unreported_this_week` from below by **0.1407**
(`diagnostics.structural_floor_unreported_this_week`). Under the series cut (weight 0.06) the
Saturday is excluded too and the floor is **0.2822**. Under the data-day cut (weight 0.15) every
occurrence day has positive delay available and the floor is 0. All published headlines sit well
above their own floor (asserted in the check script).

This week the floor is directly corroborated rather than assumed: the cohort Sunday **is** observed
and carried **59 of 398 cases (14.82 %)** and **26 of 243 deaths (10.70 %)**. The case share is
almost exactly the W48–W51 Sunday mean of **14.83 %**; the death share is lower than the W48–W51
mean of 14.19 %, which is one reason the death headline is a little lower than last week's.

### 3.4 Is the week faster or slower on the laboratory side? — **flat volume at a higher yield, and Ituri goes dark at the cut**

Two-province (Ituri + North Kivu, ~94 % of confirmations) **received** counts, on the four weekdays
both provinces published a laboratory line in **both** weeks (Mon–Thu):

| | days | samples received / day | positivity proxy (national confirmations ÷ two-province receipts) |
|---|---|---|---|
| previous week (W51) | 14, 15, 16, 17 Dec | **528.25** | **10.18 %** |
| cohort week (W52) | 21, 22, 23, 24 Dec | **527.25** (**−0.2 %**) | **11.24 %** (**+1.06 pt**) |

North Kivu alone, across all six cohort Mon–Sat days: **300.5** receipts a day against **327.7** a
week earlier (**−8.3 %**). Daily two-province receipts across the days both published: 490, 504,
551, 564. **Ituri published no laboratory line on 25, 26 or 27 December**, so only **10 of 12**
province-days are observed against **12 of 12** last week, and the province is silent **at the
cut day**.

Flat screening volume at a *rising* positivity proxy is less screening per confirmation, i.e.
slower ascertainment. This reverses last week's −0.005 credit to a **+0.003 debit** (§5.4 item 6a).
The proxy's numerator is national and its denominator two-province, so only the week-over-week
direction is used.

### 3.5 Direct measurement of specimen-side right-truncation — **pooled better, the dominant province worse**

Pending share (received − analysed, as % of received), by day
(`frame.provincial_testing.cohort_mon_sat.pending_pct_by_day`):

| | 21 Dec | 22 Dec | 23 Dec | 24 Dec | 25 Dec | **26 Dec (cut)** | *27 Dec (beyond cut)* |
|---|---|---|---|---|---|---|---|
| North Kivu | 0.00 | 0.00 | 7.76 | 15.32 | 0.69 | **2.95** (7 of 237) | *12.61* (30 of 238) |
| Ituri | 0.00 | 0.00 | 0.00 | 0.00 | — | **—** | *—* |

Pooled over the week: North Kivu 92 of 1 803 = **5.10 %** (last week 4.37 %), Ituri 0 of 832 =
**0.00 %**, together 92 of 2 635 = **3.49 %** against last week's **3.81 %**. At the cut, North
Kivu **2.95 %** against last week's pooled 3.51 %.

So the pooled number improves while the province that carries most of the confirmations gets worse,
and the first day beyond the cut jumps to 12.61 %. INSP names the cause itself: *"A backlog
reappeared in North Kivu on 23 December 2026: of 335 samples received only 309 were analysed and
26 remained pending, INSP naming delays of transport and of processing of the samples…"*. Net
scorecard effect **+0.001**, essentially a wash (§5.4 item 6b).

Three smaller provinces remain the reason line (c) is a debit: **Bas-Uélé** had **13 of 26 samples
non-conforming** on 21 December with *"13 cases with non-conforming samples … awaiting the
clarification of their status"*, six of 20 haemolysed on 25 December and two of five non-conforming
on 27 December; **Haut-Uélé** stayed at **three of 13 laboratories (23 %)** on every cohort day,
with point-of-entry completeness falling to **five of 17 (29 %)** on 25–27 December and **no
contact-follow-up data at all** on 26 December; **Tshopo** sampled **10 of 35** suspected cases on
22 December with **five of 14** post-mortem swabs done.

### 3.6 Delay-shape evidence on the death channel — **the two provinces move in opposite directions**

Little's-law depth = (end-of-day postponed burial alerts) ÷ (bodies swabbed that day). INSP states
the queue two ways — explicitly (*"N alerts postponed at the end of the day"*) and from the other
side in the next day's sentence (*"including N postponed from the previous day"*). The
**augmented** reading uses both, with the **same rule on both weeks**; the **strict** reading uses
only the explicit statements. Every row carries the INSP wording it is read from, asserted present.

**Ituri** — W51 2/38, 7/62, 13/69, 13/68, 10/63, 9/62 → **54/362 = 0.149 d**;
W52 12/42, 7/58, 7/43, 13/49, 9/42, 11/58 → **59/292 = 0.202 d**.

**North Kivu** — W51 96/78, 110/75, 108/78, 101/65 → **415/296 = 1.402 d**;
W52 98/95, 46/88, 77/73, 76/65 → **297/321 = 0.925 d**.

**Three like-for-like readings of the week-over-week change:**

| reading | previous (W51) | cohort (W52) | change |
|---|---|---|---|
| (i) Ituri only, augmented on both weeks | 0.149 d | 0.202 d | **+0.053 d** |
| (ii) two provinces, strict parse on both weeks | 0.729 d | 0.622 d | **−0.107 d** |
| (iii) two provinces, augmented on both weeks | 0.713 d | 0.581 d | **−0.132 d** |
| **median** | | | **−0.107 d** |

The **median** is taken, exactly as at the three previous vintages, and it matters more than usual
this week because the two provinces genuinely disagree: North Kivu's queue drained hard (a
140-burial catch-up day on 23 December took its end-of-day stock from 93 to 46) while Ituri's rose.
Robustness: dropping the deepest single cohort row (North Kivu, 26 December) leaves the
two-province change at **−0.202 d**. Throughput is split the same way: matched Mon–Sat, Ituri fell
from **60.3 to 48.7** bodies swabbed a day (**−19.3 %**) and North Kivu rose from **74.0 to 80.25**
(**+8.4 %**).

**The counter-evidence, which is why the half-width stays at 2.00 d.** Tshopo is outside this
channel entirely and its chain stopped twice inside the cohort week — on 23 December *"of the
province's 16 burial alerts none gave rise to a safe and dignified burial and no body was
swabbed"*, and on 26 December *"the safe and dignified burial teams received 10 alerts in addition
to 80 carried over, carried out no burial and no swab, recorded 17 failures and postponed 73 alerts
to the following day"*. A safe-burial team refused to deploy at Banase/Zunguluka in Ituri on
24 December for insecurity. Beni's hospital morgue needed cross-cutting support on 23 December to
decongest **36 carried-over bodies**. And the measurement has now moved **−0.256, +0.271, −0.194,
−0.107 d** in four consecutive weeks.

### 3.7 Composition of the cohort week — **complete, so no correction**

| | cohort complete (7 days) | pooled with complete W51 | **70/30 value** |
|---|---|---|---|
| `w_pm` = community post-mortem ÷ cases | 146/398 = **0.36683** | 301/829 = 0.36309 | **0.3657** |
| `w_cte` = treatment-centre deaths ÷ day deaths | 97/243 = **0.39918** | 186/487 = 0.38193 | **0.3940** |

Complete-week readings across four weeks: `w_pm` 0.3271 (W48), 0.4093 (W49), 0.3432 (W50),
0.3596 (W51), **0.3668 (W52)**; `w_cte` 0.3720, 0.3576, 0.4000, 0.3648, **0.3992**.
Daily cohort `w_pm`: 0.480, 0.377, 0.255, 0.394, 0.455, 0.298, 0.288. Daily `w_cte`: 0.368, 0.316,
0.368, 0.349, 0.444, 0.588, 0.346.

**The partial-window correction is not applied.** Every previous vintage had to estimate the
missing Sunday's effect on these two shares; this week the Sunday is observed. The correction's
ex-post record is reported in §8.1 for completeness, and the two Beta concentrations are
**tightened one notch each** (20 → 22, 15 → 17) because one error source has been removed — one
notch and no more, because the complete-week shares still move by 0.02–0.03 week to week.

**External check on `w_cte`.** WHO's Director-General told the UN Security Council on 9 December
2026 that **six in ten** Ebola deaths occurred outside treatment centres, i.e. `w_cte` ≈ **0.40**.
At 0.394 the model now sits essentially on that figure, having been below it last week.

### 3.8 The batch channel — **a delivery, a silent-restatement screen, and a stock that went quiet**

**(a) The delivery.** SitRep N°226 (data day 26 December) states *"that the data of the Kayna and
Alimbongo health zones (North Kivu Province) have been harmonised"*, with Kayna revised **3 → 20**
cases and **2 → 7** deaths and Alimbongo **6 → 22** cases and **4 → 13** deaths, *"with no new
confirmed case notified in the zone in the past 24 hours"* in each case. That is **+33 cases and
+14 deaths**. WHO's 11 December deck had classified Alimbongo as *non-active* (last case 22–42 days
before 2 December) and Kayna as *controlled* (>42 days), so the delivered mass belongs to
occurrence weeks **at least three to six weeks** before it arrived.

**(b) The silent-restatement screen.** A new screen this vintage: for each consecutive pair of data
days, `gap(D) = stated cumulative(D) − stated cumulative(D−1) − stated new of the day`. Over the
**46** consecutive-day pairs the corpus supports (2026-11-05 → 2026-12-27) only **four** days carry
a non-zero gap: 2026-12-13 (+1 / +1), 2026-12-24 (0 / +4), **2026-12-26 (+34 / +14)** and
2026-12-27 (0 / −1). Totals **+35 cases, +18 deaths**, i.e. **5.3 cases and 2.7 deaths a week**.
Taken literally that would imply `q_cases` ≈ 0.013 and `q_deaths` ≈ 0.011 — far below the model's
0.175 / 0.240. That is **expected and not a contradiction**: this screen catches only mass that
enters *outside* the published daily line. A case confirmed today with onset five weeks ago is
counted in today's "new confirmed cases" and leaves **no gap at all**, so the screen is a strict
lower bound on the batch channel, not an estimate of it. It is published as the scenario
`q_at_observed_silent_gap_rate` (cases 0.886 / `still_+4` 0.059; deaths 0.509 / 0.020).

**(c) The stock that went quiet.** The Ituri/Tshopo reconciliation that had been announced on
fourteen consecutive data days to 19 December, with **493 confirmed deaths** on a separate
*"to be allocated"* line, is **not mentioned on any cohort data day**
(`frame.harmonisation_493_record.last_day_mentioned = 2026-12-19`; the string "493" does appear on
21 December, but as the day's count of validated alerts, which the frame explicitly excludes). It
has been neither delivered nor withdrawn. The 29 October Ituri exercise is **59 days** un-applied.

**(d) Backlog-dump screen — no flag in either metric.** On 1-day increments since 2026-08-01: cases
mean 70.5, sd 16.1, threshold mean + 2 sd = **102.7**; the cohort's largest announced increment is
**71**. Deaths mean 37.1, sd 9.2, threshold **55.6**; largest cohort value **45**. No cohort day is
flagged. Neither is any health-zone event: INSP states **no new health zone was affected** on
**all seven** cohort days and the national count stands unchanged at **69 of 178 zones and 249 of
3 104 areas**. Nord-Ubangi passed 42 days on 23 December; Sud-Ubangi and Bas-Uélé are at 96 and 79
days — a **shrinking** periphery, which argues against a new-zone batch.

### 3.9 The pending death stock that is NOT in the figures

INSP's record for 27 December: *"the salient point for Tshopo remains the confirmation of Ebola on
the island of Kisanga at Kisangani, after more than 30 community deaths, announced on 26 December
2026 by the provincial Minister of Health without the number of cases being communicated, so the
extent of the transmission detected on the island is not reflected in the province's published
figures, which still record no new confirmed case that day."*

Two Congolese outlets corroborate independently (`acceptance_summary` records 260 and 262, both
26 and 24 December 2026): the provincial governor describes **four to five community deaths a day**
in the preceding week, response teams meeting *"fierce opposition"*, bodies eventually collected at
the morgue, sampled and found positive; the provincial health minister describes rumours blocking
post-mortem sampling, relatives burying bodies quickly to avoid sampling, and suspected patients
kept at home unreported.

This is the clearest dated instance in the whole record of deaths that are **confirmed but not yet
counted**. It is the reason `q_deaths` rises 0.230 → 0.240, and the reason the rise is only 0.010:
part of that block is a **permanent** undercount, which belongs to the other task, and nothing in
the repository separates the two.

### 3.10 The reporting environment — alerts, contacts, security

**(a) Alert table — volume up, cascade down.** Daily alert volume 5 649, 5 665, 5 949, 5 362,
4 150, 5 006, 3 953 — Mon–Sat mean **5 296.8**, up **2.1 %** on 5 186. But the investigated share of
validated alerts ran 72.6, 85.1, 76.2, 68.9, 79.4, 82.0 % — mean **77.4 %** against **82.3 %** a
week ago — and the transferred share of investigated alerts fell from **66.5 %** to **60.0 %**.
Seven provinces transmitted on five of six Mon–Sat days (Bas-Uélé absent on 26 December), against
seven of seven last week. A clear **debit, +0.005**.

**(b) Contact follow-up — a partial recovery with a bad Sunday.** National rate 78.6, 80.9, 78.9,
80.2, (84.5 excl. North Kivu), 80.0, **71.2 %**. On the five comparable-scope cohort Mon–Sat days
the mean is **79.72 %** against **75.6 %** a week ago (+4.1 points) at a denominator only 1.8 %
smaller (27 690 against 28 207). Against that: it is still 2.2 points below the **81.9 %** of two
weeks ago; the denominator fell **15.7 %** in one day on 24 December (Ituri's listed contacts
−36.9 %), so part of the rate improvement is a shrinking denominator; Haut-Uélé transmitted nothing
on 26 December; and the cohort **Sunday collapsed to 71.2 %**, with North Kivu at **65.4 %**,
Mutwanga at 30.4 % and Beni at 60.1 % with 1 107 contacts never seen. Net **+0.004**, down from
+0.008.

**(c) Security and stoppage — diffuse rather than acute.** Inside the cohort week: **soldiers of
the national army assaulted the staff of an Ituri point of control and stripped it of its
equipment** on 25 December (Mambasa); a **safe-burial team refused to deploy** at Banase/Zunguluka
on 24 December for insecurity; the **Butsili health centre was vandalised and nurses threatened
with weapons** at Beni on 26 December; the **North Kivu points of control were on strike** on
20–21 December; the **drinking-water supply of 21 Ituri points of control was cut** on 26 December
by a partner-contract termination; Tshopo carries a staff strike and five months of PECH arrears;
and CODECO attacked Drodro on 18 and again on 22 December, after which **seven humanitarian
organisations suspended activities** (UN senior Ebola coordinator, Bunia, 22 December; WHO had
recorded 138 attacks on health care as of 18 December).

**Against all that**, and why the security line is **lower** than last week's +0.014: no new health
zone was affected on **any** of the seven cohort days, there was no province-wide response strike,
no treatment-centre arson and no `ville morte`. **+0.012**.

---

## 4. What the permitted evidence does **not** let me assess

1. **No reporting triangle.** The repository carries cumulative totals by **report date** only. No
   onset dates, no dates of death, no delay distribution by occurrence week. The delay distribution
   is therefore *constructed* from component intervals and *calibrated* against external anchors,
   not estimated from data. This is the single largest structural limitation and it does not
   change.
2. **No onset-to-report measurement for this week.** The only direct onset→report measurement for
   this outbreak is Ebengo *et al.*'s, from the line list to about 31 May 2026 — seven months old,
   from a different phase, and based on 119 records with an onset date. WHO's deck gives an average
   onset-to-**notification** delay of about 4 days as of 7 December, but notification is the alert
   step, not entry into the national confirmed count.
3. **No laboratory-result-date identity.** The national "of N analysed, M positive" sentence has
   not appeared since 2026-12-05, so it cannot be verified that the case series is keyed to the
   laboratory result date rather than to a validation date.
4. **The size of the Kisanga block cannot be quantified.** INSP says *"more than 30 community
   deaths"* and explicitly that no case number was communicated. How many are confirmed, how many
   will be entered late and how many never, cannot be determined from anything in the repository.
5. **The split between late and never cannot be made anywhere.** Bodies buried without safe and
   dignified burial, refused post-mortem swabs, Bas-Uélé's non-conforming samples that leave cases
   "awaiting the clarification of their status" — each of these produces some reports that arrive
   late and some that never arrive, and no source distinguishes them.
6. **Occurrence dates are inferred, not observed.** Everything here maps a report-date series onto
   an occurrence-date cohort through an assumed delay distribution and an assumed within-week
   occurrence tilt. Both are modelled.
7. **Mobility adds nothing.** The mirror is 21.0 weeks stale at the cohort Monday.
8. **No province-level or zone-level delay estimate.** The model is national; Ituri and North Kivu
   demonstrably differ (§3.6), and that heterogeneity is absorbed into the regime variance rather
   than modelled.
9. **The 2026-12-24 +4-death gap is unexplained.** It is too small to screen as a dump and no
   narrative in the corpus accounts for it.

---

## 5. Model

### 5.1 Why an analytic single-week nowcast rather than a fitted triangle

Because no triangle exists (§4.1). The estimator follows the Höhle / an der Heiden formulation —
treat `p_k` as a **right-truncated delay CDF** evaluated at the cut, not as an empirical completion
ratio — with the McGough *et al.* decomposition of occurrence intensity × delay PMF, and the
van de Kassteele shape constraints (unimodal in delay, effectively zero beyond a maximum delay),
which the lognormal components satisfy by construction.

### 5.2 Estimator

Per metric and per Monte-Carlo draw (400 000 draws, seed 20261229):

```
cut_0 ~ 4 w.p. 0.06 ; 5 w.p. 0.79 ; 6 w.p. 0.15      (ONE cut sequence per draw)
p_k   = (1 - q) * E_u[ F_routine(cut_0 + 7k - u + 0.5) ]  +  q * Hcum_k

unreported_this_week    = 1 - p_0
late_report_fraction_+k = p_k - p_{k-1}
still_unreported_+k     = 1 - p_k
```

with `u = 0 (Mon 2026-12-21) … 6 (Sun 2026-12-27)`, occurrence-day weights `w_u ∝ exp(r u)`, and
the +0.5-day double-interval-censoring continuity correction of Park *et al.* The coherence
identities hold **exactly on every draw** (asserted at `atol = 1e-9` inside the model); the
published numbers are **marginal quantiles** of that joint distribution.

Two channels are mixed. `F_routine` is the routine surveillance pathway. `q` is the share of the
eventually-reported cohort that reaches the national total only through database cleaning /
provincial reconciliation — a **batch** channel with no mass at lag 0 and its own weekly timing `H`
over (+1, +2, +3, +4, >+4).

### 5.3 Routine delay distributions

**Cases** — a mixture of a living channel and a post-mortem channel, weighted by `w_pm` = 0.366:

- living: onset → specimen (lognormal, median anchored at **4.4 d**, log-sd 0.19, clipped to the
  NEJM 95 % CrI on the median **[3.0, 7.8]**, component sd-log U(0.72, 1.05)), convolved
  (Fenton–Wilkinson) with specimen → national count (median U(0.55, 1.80) d, sd-log U(0.55, 1.20));
- post-mortem: onset → death (median U(7.2, 9.6) d, sd-log U(0.45, 0.75) — **biological, and the one
  component NOT scaled by the regime factor**), convolved with death → post-mortem result.

**Deaths** — a mixture weighted by `w_cte` = 0.394:

- intra-treatment-centre: death → report, median U(0.35, 1.00) d — same-day to next-day, because the
  community / intra-CTE split closes against INSP's own stated day total on **7 of 7** cohort days;
- community: death → post-mortem result, median **U(1.82, 5.82) d** (centre **3.82 d**), sd-log
  U(0.80, 1.38) — the shared physical channel, moved by the median queue reading (§3.6).

All reporting-side medians are multiplied by a **system-wide timeliness regime factor**
`g ~ LogNormal(0.035, 0.165)` clipped to [0.68, 1.50] (realised median **1.035**, 90 %
0.789–1.358). The onset→death component is excluded from `g` because it is biology, not reporting.

### 5.4 The judgement calls, and what each rests on

Every entry below is a named `PARAMS` key in the model script carrying its justification string and
its 2026-12-22 value; the isolated effect of each is the corresponding scenario in §9.

| # | parameter | 12-22 → **12-29** | rests on | isolated effect (median, cases / deaths) |
|---|---|---|---|---|
| 1 | `cut0_offset_days` | 5 → **5** | §2.3. For the first time the cut is fixed by INSP's **own explicit publication date** inside the corpus — "N°226 … 26 December 2026 (published 27 December 2026)" — not inferred. The 1-day lag holds on 94 of 96 data days and the "reported D+1" wording is present 7/7 | — |
| 2 | `cut0_plus1_prob` | 0.15 → **0.15** | §2.3. The cohort-Sunday row is now **observed** (14 141 / 7 139), so the branch is no longer counterfactual; but it was published 2026-12-28, after the week ended. The two cancel | `cut0_6_pure` 0.864 / 0.544 |
| 3 | **`cut0_minus1_prob`** | 0.10 → **0.06** | **the ex-post test that changed a parameter.** The 2026-12-19 blank row has **filled** (13 637 / 6 843), falsifying the premise that ingestion gaps do not self-heal. Not zero, because two cohort rows are blank now and 2026-10-07/08 still have not filled | `cut0_4_pure` 0.944 / 0.716; `cut0_mixture_as_prev` 0.907 / 0.629 |
| 4 | `occurrence_tilt_r_mean` | −0.005 → **−0.005** | the tightest external agreement yet. In-repo: W52/W51 announced-new cases **−0.01138**/day, deaths **−0.00059**; W52/W51 cumulative-delta cases **+0.00033**, deaths **+0.00907** (contaminated by the 26 Dec harmonisation); W51/W50 complete cases **−0.00230**, deaths **−0.00404**. Case mean **−0.00445**; uncontaminated death mean **−0.00231**. epiforecasts (data to 18 Dec, read 29 Dec) gives −0.011 to +0.001 at 30 %, **midpoint exactly −0.005** | 0.905/0.625 at the case mean; 0.906/0.626 at the death mean; 0.906/0.627 flat |
| 5 | `occurrence_tilt_r_sd` | 0.024 → **unchanged** | the six readings span −0.0114 to +0.0091/day; the daily case line swings 50…71 and the death line 19…45; epiforecasts' own 90 % interval spans −0.031 to +0.022 | — |
| 6 | `regime_log_mean` | +0.027 → **+0.035** | a named **scorecard** summing exactly to the value (asserted). **(a) testing +0.003** (matched receipts 528.25 → 527.25/day, −0.2 %, positivity proxy 10.18 → 11.24 %, +1.06 pt; North Kivu alone −8.3 %; §3.4) — a reversal of last week's −0.005 credit. **(b) measured specimen pending +0.001** (pooled 3.81 → 3.49 %, but North Kivu 4.37 → 5.10 %, INSP's own "a backlog reappeared in North Kivu on 23 December", 12.61 % the day after the cut, and only 10 of 12 province-days observed with Ituri silent at the cut; §3.5). **(c) peripheral laboratory and sampling network +0.006** (Haut-Uélé 3 of 13 laboratories all week and PoE completeness 5 of 17; Bas-Uélé 13 of 26 non-conforming with 13 cases awaiting status; Tshopo 10 of 35 sampled, 5 of 14 post-mortem swabs, zero swabs on two days; §3.5, §3.6). **(d) alert table +0.005** (investigated share 82.3 → 77.4 %, transferred share 66.5 → 60.0 %, seven provinces on 5 of 6 days; §3.10a). **(e) contact follow-up +0.004** (75.6 → 79.7 % but on a 15.7 %-smaller denominator, Haut-Uélé silent on 26 Dec, Sunday at 71.2 %; §3.10b). **(f) publication and observability +0.004** (first complete seven-day narrative week and a 7/7 death-split identity, against a still-absent national laboratory identity, **two** blank series rows and a published cumulative that no longer reconciles with the published daily line on two of seven days; §3.2, §3.8). **(g) security and stoppage +0.012** (§3.10c, down from +0.014). **Sum = +0.035** | 0.901/0.620 at `regime_at_zero`; 0.904/0.624 at last week's +0.027 |
| 7 | `regime_log_sd` | 0.165 → **unchanged** | the indicators remain discordant (pooled pending improving while North Kivu's worsens; contact follow-up recovering while the alert cascade deteriorates); neither widening nor narrowing is earned | 0.905/0.625 at both 0.140 and 0.190 |
| 8 | `w_pm_mean` | 0.359 → **0.366** | §3.7, and the first vintage with **no partial-window correction**: cohort complete 146/398 = 0.36683, pooled with complete W51 0.36309, 70/30 → **0.3657**. A higher post-mortem share is slower for cases | 0.905 at the cohort reading; 0.905 at the pooled; 0.905 at complete W51 |
| 9 | `w_pm_conc` | 20 → **22** | tightened one notch: the correction whose magnitude test kept failing is no longer used at all. One notch only — the complete-week share still moved 0.343 → 0.360 → 0.367 | `conc_as_prev` 0.906 / 0.626 |
| 10 | `case_specimen_to_count_median` | **unchanged** | §3.2. The identity that pinned this level is still unobservable and the provincial substitute says the same about the level as last week | 0.918 at `slow_aggregation` [0.80, 2.40] |
| 11 | `case_specimen_to_count_sdlog` | [0.55, 1.15] → **[0.55, 1.20]** | widened one notch. Last week the width was held *because* the provincial substitute had improved to 12 of 12 province-days; this week it degrades to **10 of 12**, with Ituri silent at the cut and on the two preceding days | 0.905 at last week's narrower range; 0.906 at a wider [0.55, 1.30] |
| 12 | `death_to_pm_result_median` | U(1.93,5.93) → **U(1.82,5.82)** | centre 3.927 → **3.820 (−0.107)**, the **median** of the three like-for-like queue readings (+0.053 / −0.107 / −0.132; §3.6), applied as an absolute move because that is what Little's law delivers. Half-width held at 2.00 d on four weeks of ±0.3 d instability and on Tshopo sitting outside the channel | deaths 0.629 at the previous value and at "unchanged"; 0.630 at the Ituri-only reading; 0.624 at the augmented reading; 0.622 excluding the deepest row |
| 13 | `w_cte_mean` | 0.378 → **0.394** | §3.7, again from a complete week: cohort 97/243 = 0.39918, pooled 0.38193, 70/30 → **0.3940**. A higher treatment-centre share is **faster** for deaths. Now essentially on WHO's "six in ten outside treatment centres" | deaths 0.631 at the previous value; 0.624 at the cohort reading and at WHO's 0.400; 0.629 at the pooled; 0.635 at complete W51 |
| 14 | `w_cte_conc` | 15 → **17** | tightened one notch for the same reason as item 9 | included in `conc_as_prev` |
| 15 | `cte_death_to_report_median` | **unchanged** | the community / treatment-centre split closes against INSP's stated day total on **7 of 7** cohort days, the identity this parameter rests on | — |
| 16 | `q_cases_mean` | 0.175 → **0.175** | **held**, now against a directly observed delivery. FOR: 33 cases delivered at once on 26 December = 8.3 % of the cohort week, and ECDC states the DRC data are "under continuous review and harmonisation". AGAINST: the observed silent-gap rate over 46 day-pairs is only ~5.3 cases a week, and that one event is the only large one. The legs cancel. Upper anchor unchanged (WHO 26 July: 272 of 839 = 32.4 %) | cases `still_+4` 0.058 with no batch channel; 0.059 at the observed silent-gap rate; 0.067 at the delivered-rate scenario; 0.095 at the WHO upper anchor |
| 17 | `q_deaths_mean` | 0.230 → **0.240** | **+0.010** on the Kisanga island block (§3.9) — more than 30 community deaths confirmed on 26 December and explicitly *not* in the province's published figures — plus Tshopo's chain swabbing no body on two cohort days. Only +0.010 because the 26 December harmonisation delivered 14 deaths, North Kivu's queue drained, and part of the Kisanga block is a permanent undercount belonging to the other task | deaths `still_+4` 0.017 with no batch channel; 0.040 at the 493/7 066 share; 0.091 at last week's 0.230; 0.137 at the WHO upper anchor |
| 18 | `H_cases` | (0.27,0.26,0.17,0.11,0.19) → **(0.28,0.26,0.17,0.11,0.18)** | 0.01 from >+4 back into +1. FOR earlier mass: the channel visibly delivered, the first non-withdrawn delivery in the record. AGAINST: what it delivered was **old** — WHO's deck had both zones as non-active or controlled, so the mass had waited weeks. 0.01 is the minimum move that records the delivery | cases `still_+4` 0.081 at last week's `H` |
| 19 | `H_deaths` | **held** at (0.14,0.17,0.19,0.14,0.36) | the two legs cancel exactly: 14 deaths delivered on 26 December against the Kisanga block and a twice-stopped Tshopo chain, with the only quantified finding about this system's administrative lag still saying it is **lengthening** (confirmation → recorded outcome, ~20 d to ~41 d, Aug–mid-Nov 2026) | included in `H_as_prev` |
| — | `case_onset_to_specimen_*`, `onset_to_death_*`, `cte_death_to_report_sdlog`, `death_to_pm_result_sdlog`, `regime_clip`, `q_cases_conc`, `q_deaths_conc` | **unchanged** | their anchors (NEJM, Ebengo, WHO) did not move; the batch concentrations stay wide because one delivery does not pin a rate | — |

### 5.5 Calibration

**(a) Against the NEJM onset→sample statistic.** The living channel's onset→specimen median draws
to **4.55 d** (NEJM point 4.8, 95 % CrI 3.5–7.8) — up from 4.52 last week, purely the regime factor.
The *pooled* case-side onset→specimen quantity, which mixes in the post-mortem channel's whole
onset-to-death interval, is necessarily longer and must not be compared with 4.8 directly.
WHO's deck reports an onset-to-**notification** average of about 4 days as of 7 December, the same
order of magnitude for the step before laboratory confirmation.

**(b) Against this outbreak's own direct onset→REPORT measurement.** Ebengo *et al.*'s
Gamma(5.335, 0.620) has mean **8.605 d**, median **8.074 d**. The model's marginal case delay has
median **8.55 d** — **0.47 d slower** than the Ebengo median and 0.06 d faster than its mean. The
check script asserts that the model is slower than the Ebengo median and within 1 d of its mean.
The two still differ in shape: the model's body is slower in the first days (CDF at 3.5 d: 0.156 vs
0.049) and its tail fatter (at 14.5 d: 0.736 vs 0.928). Taking the gamma literally is the
**`ebengo_shape`** scenario of §9 (headline **0.953**, `still_+4` **0.026**): more missing now,
recovered much faster.

**(c) Against the external delay range.** The model's case marginal (median 8.55 d) sits between
epiforecasts' Isiro-based ~4 d prior and Akhmetzhanov *et al.*'s 11.6 d mean for North Kivu 2018–19
/ Tariq *et al.*'s terminal 11.9 d — inside the DRC-EVD literature range, nearer its slow end,
which is where a system with a 77 % alert-investigation share belongs.

**(d) Deaths.** Marginal median **1.81 d** (last week 1.91) — same-day/next-day treatment-centre
deaths mixed with a community post-mortem channel whose central anchor is now 3.82 d. Of the deaths
announced in the cohort week, the model implies about **38 %** occurred in that same week (89 of the
231-death central cohort in §7 = 38.5 %), against 37.8 % a week ago.

**(e) Order-of-magnitude check on the >+4 death mass.** The model puts **9.4 %** of a week's eventual
deaths beyond four weeks. Applied to the 7 139 confirmed deaths accumulated to the cohort Sunday,
that is ≈ **673** deaths nationally arriving after four weeks. The withdrawn Ituri exercise alone
would have delivered **314**; the announced reconciliation works on a file carrying **493**
unattributed Ituri deaths; the delivered Kayna/Alimbongo harmonisation carried **14**; and the
Kisanga island block is **more than 30**. So the >+4 mass remains of the same order as what the
observed and announced exercises imply — which is why §11 again ranks the batch channel high and
why `big_batch` (`still_+4` = 0.148) remains the relevant upside scenario.

**(f) Burial-queue cross-check on the death channel.** At the cut day INSP's record gives **11**
postponed alerts in Ituri (read from the next day's "including 11 postponed from the previous day")
and **76** in North Kivu — **87 bodies in the visible end-of-day queue**. The cohort week's own
yield was 146 community post-mortem confirmations per 613 bodies swabbed in the two provinces =
**0.238 confirmations per body**, so the visible queue alone carries about **20.7 confirmed deaths**
that cannot have been reported by the cut — **8.5 %** of the week's 243 announced deaths. That is a
*floor* on the death channel's carry-over from one directly observed stock, comfortably inside the
model's 62.5 % headline, most of which is the death-to-result interval rather than a visible queue.
Tshopo's **73** deferred alerts on the same day sit entirely outside this channel.

### 5.6 An independent hand-check of the headline

`_handcheck.py` reproduces every `p_k` from three quantities only — the tabulated marginal delay
CDF, the cut, and `q`/`H` — using **log-linear interpolation** rather than the model's own lognormal
evaluation, i.e. a different numerical route. Because `cut_0` is a mixture, the comparison is
against the model's **pure-cut re-runs**. All **thirty** `p_k` values (two metrics × five horizons ×
three cut readings) reproduce within **0.0089**, and the check script asserts it:

| | `p_0` | `p_1` | `p_2` | `p_3` | `p_4` |
|---|---|---|---|---|---|
| cases, hand-check (cut 5) | 0.0958 | 0.4937 | 0.7371 | 0.8544 | 0.9160 |
| cases, model (cut 5) | 0.0918 | 0.4932 | 0.7406 | 0.8598 | 0.9208 |
| deaths, hand-check (cut 5) | 0.3705 | 0.6932 | 0.7878 | 0.8534 | 0.8968 |
| deaths, model (cut 5) | 0.3682 | 0.6976 | 0.7953 | 0.8621 | 0.9052 |
| cases, hand-check (cut 4) | 0.0593 | 0.4506 | 0.7179 | 0.8457 | 0.9116 |
| cases, model (cut 4) | 0.0560 | 0.4495 | 0.7208 | 0.8509 | 0.9165 |

The residual is a Jensen gap (the model's median of a non-linear function of the draws against the
function evaluated at the mean CDF), so a small positive bias is expected.

---

## 6. Results

### 6.1 Cumulative reported share of the week-52 cohort, `p_k` (medians, cut mixture)

| horizon | week ending | cases `p_k` | deaths `p_k` |
|---|---|---|---|
| 0 | 2026-12-27 | **0.095** | **0.375** |
| +1 | 2027-01-03 | 0.497 | 0.699 |
| +2 | 2027-01-10 | 0.742 | 0.796 |
| +3 | 2027-01-17 | 0.861 | 0.863 |
| +4 | 2027-01-24 | 0.921 | 0.906 |

### 6.2 The conditional weekly delay PMF (this *is* the delay distribution)

| | lag 0 | +1 | +2 | +3 | +4 | >+4 |
|---|---|---|---|---|---|---|
| **cases** | 0.095 | **0.398** | 0.241 | 0.115 | 0.057 | 0.079 |
| **deaths** | **0.375** | 0.317 | 0.090 | 0.059 | 0.036 | 0.094 |

Read: a week-52 case that is ever confirmed has about a 1-in-10 chance of being in the national
total by the end of its own week and a 2-in-5 chance of arriving in the single following week;
a week-52 death that is ever confirmed is nearly four times as likely to be in-week, because
two fifths of deaths occur inside treatment centres and enter the same day's table.

### 6.3 Deliverable fractions — medians and 90 % intervals (full 10 %…90 % bands in the CSV)

**Cases**

| quantity | horizon | week ending | median | 90 % interval |
|---|---|---|---|---|
| `unreported_this_week` | 0 | 2026-12-27 | **0.905** | 0.824 – 0.956 |
| `late_report_fraction` | +1 | 2027-01-03 | 0.398 | 0.317 – 0.475 |
| `late_report_fraction` | +2 | 2027-01-10 | 0.241 | 0.181 – 0.306 |
| `late_report_fraction` | +3 | 2027-01-17 | 0.115 | 0.075 – 0.167 |
| `late_report_fraction` | +4 | 2027-01-24 | 0.057 | 0.032 – 0.097 |
| `still_unreported_fraction` | +1 | 2027-01-03 | 0.503 | 0.375 – 0.628 |
| `still_unreported_fraction` | +2 | 2027-01-10 | 0.258 | 0.166 – 0.363 |
| `still_unreported_fraction` | +3 | 2027-01-17 | 0.139 | 0.076 – 0.221 |
| `still_unreported_fraction` | +4 | 2027-01-24 | **0.079** | 0.036 – 0.143 |

**Deaths**

| quantity | horizon | week ending | median | 90 % interval |
|---|---|---|---|---|
| `unreported_this_week` | 0 | 2026-12-27 | **0.625** | 0.470 – 0.759 |
| `late_report_fraction` | +1 | 2027-01-03 | 0.317 | 0.218 – 0.408 |
| `late_report_fraction` | +2 | 2027-01-10 | 0.090 | 0.043 – 0.159 |
| `late_report_fraction` | +3 | 2027-01-17 | 0.059 | 0.023 – 0.131 |
| `late_report_fraction` | +4 | 2027-01-24 | 0.036 | 0.011 – 0.099 |
| `still_unreported_fraction` | +1 | 2027-01-03 | 0.301 | 0.163 – 0.465 |
| `still_unreported_fraction` | +2 | 2027-01-10 | 0.204 | 0.098 – 0.351 |
| `still_unreported_fraction` | +3 | 2027-01-17 | 0.137 | 0.060 – 0.262 |
| `still_unreported_fraction` | +4 | 2027-01-24 | **0.094** | 0.036 – 0.199 |

**How fast it backfills.** Cases: four fifths of everything the delay will ever return arrives in the
first two weeks (0.398 + 0.241 = 0.639 of the 0.826 recovered in four weeks = **77 %**). Deaths: the
first week does most of the work (0.317 of 0.531 = **60 %**), but the tail is proportionally fatter —
the `still_+4` share of what is missing at horizon 0 is 0.079/0.905 = **8.7 %** for cases against
0.094/0.625 = **15.1 %** for deaths.

**Median coherence residuals** (the identities hold exactly per draw, only approximately for
marginal medians): cases **−0.015**, deaths **−0.029**
(`diagnostics.median_identity_residuals`), both well inside the 0.05 tolerance the check script
enforces.

---

## 7. Implied late counts (context only — the deliverable is fractions)

Nothing in the published CSV depends on anything in this section. **No completion rule is needed
this vintage**: the cohort week is announced on all seven days, at **398 cases and 243 deaths**
(announced-new) or **432 / 260** (cumulative delta, which includes the harmonisation).

The volume ANNOUNCED in a reporting week draws on several occurrence weeks, so with a weekly cohort
`C` growing at log rate ρ per week and the conditional weekly delay PMF `f_j` (the >+4 mass placed
at 5.5 weeks), `announced_W = C_W · Σ_j f_j e^{−ρ j}`, hence `C_W = announced_W / S`.

At the model tilt (ρ = 7 × −0.005 = −0.035/week), on the announced-new volume:

| | cohort | in-week | +1 | +2 | +3 | +4 | >+4 | **late total +1…+4** |
|---|---|---|---|---|---|---|---|---|
| cases | 372 | 36 | 150 | 91 | 43 | 22 | 30 | **306** |
| deaths | 231 | 89 | 76 | 21 | 14 | 9 | 22 | **120** |

At the metric-specific W52/W51 announced tilts the cohorts are 339 cases / 242 deaths with late
totals 280 and 125; at the mean of the in-repo readings, 375 / 246 with 309 and 127; flat growth
gives 398 / 243 with 328 and 126; on the cumulative-delta volume, 403 / 247 with 332 and 128.
These are **context**: a reader should take from them that roughly **280–330 week-52 cases and
120–130 week-52 deaths** are expected to arrive as late reports over the next four weeks, with
another ~30 cases and ~22–24 deaths arriving after that.

---

## 8. Comparison with the 2026-12-22 vintage, and what changed

**No `prior_forecasts/` mount is present**, so the in-repo copies of the previous vintages were used
as prior and as ex-post test.

### 8.1 What the series has since revealed — eight ex-post tests

1. **No restatement.** Every data day the 2026-12-22 vintage quoted is unchanged (§1.1). The
   pre-harmonisation 2026-10-30 death cell still reads 5 058, so the 29 October exercise is now
   **fifty-nine days** un-applied. **PASS** (that vintage assumed no restatement).
2. **The assumed cut existed and was published as assumed.** Data day 2026-12-19 was published
   2026-12-20, and data day 2026-12-26 was published 2026-12-27 — the latter stated verbatim in the
   corpus. **PASS.**
3. **The publication lag held for every new data day** 2026-12-20 … 2026-12-27. **PASS.**
4. **The previous cohort Sunday is now observable.** 2026-12-20 = 13 709 / 6 879, i.e. **+72 cases
   and +36 deaths** — 16.7 % and 14.8 % of complete W51 (431 / 244), both at or above the uniform
   14.3 %. That vintage's cut mixture rested on the Sunday report existing with substantial
   content: it did. **PASS.**
5. **The implied-count completion rule was accurate again.** That vintage predicted a completed W51
   of **418.8 cases / 242.2 deaths**; the realised complete week is **431 / 244** — errors of
   **−2.8 %** and **−0.7 %**. **PASS.** (The rule is retired this week because it is not needed.)
6. **The partial-window correction passed its sign test a third time and its magnitude test
   partially.** That vintage applied +0.0037 (`w_pm`) and −0.0069 (`w_cte`) at shrink 0.60. The
   realised Mon-Sat→complete corrections on W51 are **+0.0003** and **−0.0151** — right sign on
   both; the `w_cte` magnitude was about half what was realised and the `w_pm` magnitude about
   twelve times too large. **MIXED** — and moot, because the correction is not used this week.
7. **The burial-queue move did not persist in magnitude for a fourth week, but the SIGN persisted
   for the first time.** The readings are now −0.256, +0.271, −0.194, **−0.107 d**. Two consecutive
   negatives is new; the level has fallen 0.906 → 0.713 → 0.581 d on the augmented two-province
   reading. Still volatile at the ±0.3 d scale, so the half-width is held.
8. **The series ingestion gap HEALED — contradicting the previous vintage's explicit reasoning.**
   That vintage weighted the cut-4 branch at 0.10 partly because 2026-10-07 and 2026-10-08 never
   filled. 2026-12-19 filled within days. **FAIL of the stated premise**, and the one test that
   changed a parameter this week.

**A ninth observation, which no vintage anticipated:** INSP's published **cumulative** totals moved
by more than its published **daily line** on two of the cohort's seven days, for the first time in
the 46 day-pairs the corpus supports. It was disclosed (the Kayna/Alimbongo highlight), but it means
the two published series no longer reconcile, and it is now screened for every week (§3.8b).

### 8.2 What I changed as a result

- **`cut0_minus1_prob` cut 0.10 → 0.06**, because the premise behind it was falsified. This is the
  only change driven purely by an ex-post test.
- **The partial-window correction was retired for this vintage** (the window is complete), and the
  two Beta concentrations were tightened one notch each as a consequence.
- **A silent-restatement screen was added** to the frame and is now run on every consecutive pair of
  data days. It produced the `q_at_observed_silent_gap_rate` scenario, which is a strict lower
  bound on the batch channel and is published as such.
- **`q_deaths` raised 0.230 → 0.240** on the Kisanga island block; **`q_cases` held**; **`H_cases`
  moved 0.01 back from >+4**; **`H_deaths` held**. The two legs of the batch channel continue to be
  scored separately.
- **`case_specimen_to_count_sdlog` widened one notch**, reversing the reasoning of last week:
  the provincial substitute for the lost national identity degraded from 12 to 10 of 12
  province-days.
- **`regime_log_mean` raised 0.027 → 0.035**, driven mostly by the testing line flipping from a
  −0.005 credit to a +0.003 debit and by the alert cascade deteriorating.

### 8.3 Side by side

| | 2026-12-22 | **2026-12-29** | like-for-like at pure cut 5 |
|---|---|---|---|
| cases `unreported_this_week` | 0.905 (0.821–0.957) | **0.905** (0.824–0.956) | 0.906 → **0.908** |
| cases `still_+4` | 0.080 | **0.079** | 0.080 → **0.079** |
| deaths `unreported_this_week` | 0.631 (0.473–0.768) | **0.625** (0.470–0.759) | 0.634 → **0.632** |
| deaths `still_+4` | 0.092 | **0.094** | 0.092 → **0.095** |

**Architecture check.** Re-running this vintage's machine with the **entire** 2026-12-22 parameter
set (`ALL_as_prev`, §9) gives cases **0.905 / 0.080** and deaths **0.631 / 0.092** against that
vintage's published 0.905 / 0.080 and 0.631 / 0.092 — exact reproduction, i.e. the model has not
changed, only its inputs. The check script asserts this to 0.004.

**Why the deaths median fell 0.631 → 0.625 although six inputs moved.** Decomposing with the
single-parameter unwinds: `w_cte` (+0.016) is worth **−0.006**, the queue (−0.107 d) **−0.004**, the
lighter cut-4 branch **−0.004**, the regime (+0.008) **+0.001** and `q_deaths` (+0.010) **+0.005** —
net −0.008 against an observed −0.006, the remainder being interaction and Monte-Carlo noise.
Cases barely move because the regime debit (+0.001) and the higher `w_pm` are offset by the lighter
cut-4 branch (−0.002).

---

## 9. Sensitivity (`…_sensitivity.json`, **64** scenarios, 120 000 draws each)

Selected results (median `unreported_this_week` / median `still_unreported_+4`):

| scenario | cases | deaths |
|---|---|---|
| **base** | **0.905 / 0.079** | **0.625 / 0.094** |
| `cut0_4_pure` / `cut0_5_pure` / `cut0_6_pure` | 0.944 / 0.908 / 0.864 | 0.715 / 0.631 / 0.543 |
| `cut0_mixture_as_prev` (0.10 on the series branch) | 0.907 / 0.079 | 0.629 / 0.094 |
| `no_batch` (q = 0) | 0.885 / 0.058 | 0.503 / 0.017 |
| `q_at_observed_silent_gap_rate` (the directly measured lower bound) | 0.886 / 0.059 | 0.509 / 0.020 |
| `q_at_delivered_kayna_alimbongo_rate` | 0.894 / 0.067 | 0.531 / 0.034 |
| `q_deaths_at_unattributed_ituri_share` (493 / 7 066) | 0.905 / 0.079 | 0.539 / 0.040 |
| `big_batch` (q = 0.30 / 0.40) | 0.920 / 0.092 | 0.706 / 0.148 |
| `q_cases_at_who_upper_anchor` / `q_deaths_at_who_upper_anchor` | 0.923 / 0.095 | 0.691 / 0.137 |
| `fast_cases` / `slow_cases` (±25 % on onset→specimen) | 0.881 / 0.072 ; 0.924 / 0.088 | — |
| `slow_aggregation` (specimen→count 0.80–2.40 d) | 0.918 / 0.081 | — |
| `ebengo_shape` (this outbreak's own onset→report gamma) | **0.953 / 0.026** | — |
| `death_pm_queue_ituri_only` / `_augmented` / `_excl_deepest_row` | — | 0.630 / 0.624 / 0.622 |
| `w_cte_at_who_six_in_ten` (0.400) | — | 0.624 / 0.094 |
| `w_cte_at_complete_prev_week` (0.365) | — | 0.635 / 0.095 |
| `regime_at_zero` | 0.901 / 0.076 | 0.620 / 0.093 |
| `regime_without_security_line` | 0.904 / 0.078 | 0.623 / 0.094 |
| tilt scenarios (seven in-repo readings + three epiforecasts points) | 0.903–0.908 | 0.620–0.631 |
| `ALL_as_prev` (architecture check) | 0.905 / 0.080 | 0.631 / 0.092 |

The headline is **most sensitive** to the cut convention (±0.04 on cases, ±0.09 on deaths across the
three pure readings) and to the case-delay shape (`ebengo_shape` moves the case headline +0.048 and
`still_+4` −0.053 at once — more missing now, recovered much faster). It is **least sensitive** to
the occurrence tilt (±0.003) and to the composition shares (±0.01 on deaths, ±0.000 on cases).
`still_+4` is driven almost entirely by `q` and `H`: with no batch channel it falls to 0.058 /
0.017, at the WHO upper anchors it rises to 0.095 / 0.137.

---

## 10. Self-check

| check | result |
|---|---|
| every fraction ∈ [0, 1] | **pass** (all 342 values) |
| 18 rows, header matches the previous vintage's exactly | **pass** |
| quantile ordering `lo90 ≤ … ≤ median ≤ … ≤ hi90` | **pass** (every row) |
| `still_unreported` non-increasing in k, and ≤ `unreported_this_week`, **at every quantile level** | **pass** (19 levels × 2 metrics × 4 horizons) |
| per-draw identities `unreported = Σ late + still_+4` and `still_+k = unreported − Σ_{j≤k} late_j` | **pass** at `atol = 1e-9` on 400 000 draws and again on 40 000 fresh draws |
| median identity residuals | cases −0.015, deaths −0.029 (tolerance 0.05) |
| headline above its own structural floor at every pure cut | **pass** |
| hand-check of all 30 `p_k` by a different numerical route | max residual **0.0089** |
| `ALL_as_prev` reproduces the 2026-12-22 published medians | **pass** to 0.000 |
| frame re-derived independently from the CSV (anchor, week, totals, blanks, monotonicity) | **pass** |
| every quoted INSP fragment present verbatim in the corpus | **74 / 74** |
| NumPy replacements for SciPy against closed forms | **pass** |
| **total assertions in `_check.py`** | **2 038, 0 failures** |

---

## 11. Main uncertainties, ranked

1. **The cut convention.** Still the largest single lever: 0.864–0.944 for cases and 0.543–0.715 for
   deaths across the three defensible readings. It is a definitional question about what "reported
   by `current_week_ending`" means, and no amount of data resolves it.
2. **The absence of a reporting triangle.** The delay distribution is constructed and calibrated,
   never estimated. `ebengo_shape` shows that a different but equally defensible shape moves the
   case headline by +0.048 and the four-week residue by −0.053 simultaneously.
3. **The batch channel's size.** The directly measurable part (silent cumulative restatements) is
   about 1 % of a weekly cohort; the model carries 17.5 % for cases and 24 % for deaths, on the
   argument that most late administrative arrivals are folded into the published daily line and
   therefore invisible to that screen. If that argument is wrong, `still_+4` is too high by a
   factor of two or more (`no_batch`: 0.058 / 0.017).
4. **The Kisanga island block.** More than 30 community deaths, confirmed and explicitly absent from
   the published figures, with no case number released. How many are confirmed, and how many will be
   entered late rather than never, cannot be determined here — and the split between this task and
   the permanent under-reporting task turns on exactly that.
5. **Provincial heterogeneity in the death channel.** Ituri's burial queue worsened while North
   Kivu's drained hard; Tshopo's stopped altogether twice. A national median hides all of it.
6. **The missing national laboratory identity**, three vintages running, which is why the
   specimen→count width keeps being adjusted on a provincial substitute that itself fell from 12 to
   10 of 12 province-days.
7. **Ituri's three-day laboratory silence at the cut.** The province carrying the largest share of
   cumulative cases published no laboratory line on the last three cohort days, so the
   specimen-side truncation at the cut is measured on North Kivu alone.
8. **The regime scorecard is a judgement, not a measurement.** Seven named lines summing to +0.035;
   `regime_at_zero` moves the case headline by only −0.004 and the death headline by −0.005, so the
   exposure is small, but the lines are not independently verifiable.
9. **The occurrence tilt.** Six in-repo readings now span both signs, and one of them is
   contaminated by the harmonisation. The exposure is small (±0.003) but the disagreement is real.
10. **Whether the published daily line and the published cumulative will keep diverging.** Two of
    seven cohort days broke that identity. If it becomes routine, the "announced" volume this note
    reports and the national total will drift apart, and the frame's weekly totals will need to say
    which one they mean every time.
