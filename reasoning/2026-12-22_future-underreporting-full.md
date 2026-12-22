# Reporting-delay / backfill nowcast — most recent reporting week
## 2026 Bundibugyo virus disease outbreak, Democratic Republic of the Congo

| | |
|---|---|
| **forecast_date** | **2026-12-22** (Tuesday) |
| **information cutoff** | 2026-12-22T00:58:00Z |
| **current_week_ending** | **2026-12-20** (Sunday) — ISO week **2026-W51**, Mon 2026-12-14 → Sun 2026-12-20 |
| **anchor_date** | **2026-12-18** (**Friday — the cohort week's fifth day**), cumulative **13 566** confirmed cases / **6 800** confirmed deaths |
| **country** | DRC only |
| **output** | `forecasts/future_underreporting/2026-12-22_full.csv` — 18 rows (2 metrics × (1 + 4 + 4)) |

> **Headline.** Of the week-51 cohort that will eventually be reported as confirmed,
> **90.5 %** of cases (90 % interval 0.821–0.957) and **63.1 %** of deaths (0.473–0.768) were
> **not yet** in the national totals at the end of that week. Four weeks of backfill recover
> 0.905 − 0.080 = **0.825** of the cases (**91 %** of everything the delay will ever return) and
> 0.631 − 0.092 = **0.539** of the deaths (**85 %**).

> **The frame, and the one thing that is new about it.** `forecast_date` 2026-12-22 is a Tuesday,
> so `current_week_ending` = **2026-12-20**, the latest Sunday on or before it, and the cohort week
> is Mon 2026-12-14 → Sun 2026-12-20. The processed series' **last row is 2026-12-19**, and that
> row carries cumulative *recovered* (3 849) and *suspected in isolation* (909) but **blank**
> cumulative confirmed cases and deaths. By the task's own definition — *the latest date on which
> the series reports either cumulative confirmed cases or deaths* — `anchor_date` is therefore
> **2026-12-18**, at **13 566 / 6 800**, exactly as the launching message said and as the check
> script re-derives independently from the CSV. This is the **first vintage in which `anchor_date`
> is not the cut data day**, and §2.3 explains what was done about it.
>
> The INSP report for data day **2026-12-19** is nevertheless **in the repository**: SitRep
> **N°219**, published 2026-12-20, is in `data/spread-summaries/spread_summary.json` and states
> 71 new confirmed cases, 43 confirmed deaths (28 community, 15 in treatment centres) and
> cumulative **13 637 / 6 843** — which is exactly `13 566 + 71` and `6 800 + 43`. The two in-repo
> sources therefore do **not** contradict each other; the numerical series simply did not ingest
> the day. (It has done this twice before, on 2026-10-07 and 2026-10-08, and neither row was ever
> filled.) The cut is priced as a **three-point mixture** over that ambiguity.

> **What changed this week.**
> (1) **The burial channel improved sharply** — the two-province Little's-law queue went
> **0.906 d → 0.713 d**, all three like-for-like readings point the same way for the first time,
> and swab throughput rose in both provinces (§3.7).
> (2) **Contact follow-up collapsed** — the national rate fell 81.9 % → **75.6 %** and the
> denominator fell 8.9 %, which INSP attributes explicitly to a **strike of response providers**
> in several North Kivu health zones from 14 December, lifted the evening of 17 December (§3.11b).
> (3) **Beni had a bad week**: a multi-pillar responder protest on 14 December over seven months
> of arrears, a partly observed `ville morte` on 16 December, **two petrol-bomb attacks on the MSF
> Ebola treatment centre** the same night (the third time in 40 days), and a morgue holding
> **98 bodies against 26 places** on 18 December (§3.11c).
> (4) **Testing scaled up**: two-province sample receipts **506.8 → 563.8 a day (+11.3 %)** at a
> falling positivity proxy (12.33 % → 10.61 %), and for the first time in three vintages **both**
> epicentre provinces published a laboratory line on **all six** cohort days **including the cut
> day** (§3.5, §3.6).
> (5) **The announced Ituri/Tshopo reconciliation is slipping**: fourteen consecutive days
> announced, nothing delivered, 493 unattributed Ituri deaths unchanged, and on 18–19 December
> INSP's record **drops the "validation meeting" language altogether** (§3.10).
> (6) **The occurrence tilt turned clearly negative** — all four matched report-date readings are
> now negative, and epiforecasts has updated and agrees in sign (§5.4 item 4).

> **Net effect: cases flat, deaths flat, at the like-for-like cut.** At the pure publication cut
> (`cut0_5_pure`, directly comparable with every earlier vintage) cases are **0.906** against last
> week's 0.907 and deaths **0.634** against 0.635. The published medians are higher (0.905 / 0.631
> against 0.902 / 0.623) **only** because the new cut-4 branch carries 10 % of the mixture.

> **What this is.** For the cohort of DRC cases whose **symptom onset** (and deaths whose **date of
> death**) falls inside ISO week 51 **and that will eventually be reported as confirmed**, this
> note estimates the fraction **not** yet in the national totals as of the end of that week
> (`unreported_this_week`, horizon 0), the **incremental** fraction arriving as late reports in
> each of the next four reporting weeks (`late_report_fraction`, +1…+4), and the **cumulative**
> fraction still missing at the end of each of those weeks (`still_unreported_fraction`).
>
> **Denominator.** Every fraction is of the **eventually-reported** week-51 cohort. Occurrences
> that are **never** reported are excluded; they are the subject of the separate permanent
> under-reporting task (`forecasts/underreporting/`). `still_unreported_fraction` at **+4** is the
> share of *recoverable* reports still in flight after four weeks — **very late reports, not
> never-reported ones** — and must **not** be read as a permanent undercount. The distinction does
> real work again: INSP records bodies **buried without safe and dignified burial** in Tshopo on
> 17 and 18 December and refusals of post-mortem swabs in Tshopo and Haut-Uélé. Some of those will
> be recovered administratively (this task) and some never will be (the other task); nothing in
> the repository separates them, which is why `q_deaths` was held rather than raised (§5.4 item 16).
>
> **What this is not.** Not a four-week count forecast. The counts in §7 are context only.

---

## 1. Sources

### 1.1 In-repo — every current-outbreak figure in this note traces to one of these

| File | What was used | Coverage used |
|---|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | national cumulative confirmed cases / deaths by INSP SitRep **data day**; every weekly total, every daily increment, the anchor, the backlog-dump screen and the revision check in §2–§3 | 2026-05-14 → **2026-12-19** (211 DRC rows; the 2026-12-19 row carries **blank** confirmed cases/deaths) |
| `data/processed/DRC_numerical_data_daily_metadata.json` | anchor provenance | — |
| `data/spread-summaries/spread_summary.json` | the per-SitRep **national daily line** for N°214–N°219 (data days 2026-12-14 → **2026-12-19**) and for N°207–N°213 (the previous, now-complete week): new confirmations, community deaths, treatment-centre deaths, stated day total, stated cumulative totals, affected health zones and areas; `report_history` (publication lag, **88** INSP data days since 2026-09-20) | INSP to **2026-12-19** |
| `data/context-summaries/context_summary.json` | the **Ituri/Tshopo data-harmonisation record** (§3.10); the national contact-follow-up series; the alert-table provincial coverage; the burial-backlog narrative; the security, refusal and stoppage items; the Haut-Uélé reporting-weakness record | to **2026-12-19** |
| `data/npi-summaries/npi_summary.json` | provincial samples **received / analysed** on every cohort and previous-week day; safe-burial alerts, burials carried out, bodies swabbed, swab failures and burials **postponed** for Ituri, North Kivu, Tshopo, Bas-Uélé and Haut-Uélé on every cohort day and on the previous week's days; the national alert table | to 2026-12-19 |
| `data/pharma-summaries/pharma_summary.json` | **only** the publication convention in INSP's own words — *"INSP reported for D (reported D+1)"* — present on all six cohort data days, which fixes the publication-based cut (§2.3). Nothing else in this file is read or used | to 2026-12-19 |
| `data/web_research/flexible_summary.json` | the delay anchors (Ebengo *et al.*; the pooled EVD onset-to-death estimate); the **epiforecasts BVDOutbreakSize** record; the Preprints.org entry–exit-ratio preprint of 3 December 2026 with its lengthening outcome-recording lag | to 2026-12-22 |
| `data/web_research/other_findings_summary.json` | the **four-way national-total discrepancy of 14–21 December** (record 140); the WHO Director-General's third in-country visit, 18–20 December (139); the petrol-bomb attacks of 16 December (137); the presidential state-of-the-nation address of 14 December (136); the Beni Youth Council memorandum (138) | to 2026-12-22 |
| `data/web_research/effectiveness_summary.json` | the **Beni responder-pay protest of 14 December and the national pay commitment of 21 December** (record 181) | to 2026-12-22 |
| `data/web_research/acceptance_summary.json` | the **Beni morgue saturation, 98 bodies against 26 places** (record 241); the third arson attack on the MSF treatment centre (237); the `ville morte` of 16 December and its uneven observance (230) | to 2026-12-22 |
| `data/web_research/screened_sources.json`, `flexible_screened_sources.json` | screened; no further reporting-delay content | to 2026-12-22 |
| `data/raw/bdbv2026_mobility_data/` + `data/processed/README_bdbv2026_mobility_data.md` | manifest `checked_at` **2026-07-27T00:18:32Z**, unchanged; the mirror predates the cohort Monday by **20.0 weeks** | — |
| `forecasts/future_underreporting/2026-12-15_full.csv`, `2026-12-08_full.csv` and the matching reasoning and code files | the previous vintages, used as a **prior** and as an **ex-post test** (§8), not copied. **No `prior_forecasts/` mount is present** (checked `prior_forecasts`, `<repo>/prior_forecasts`, `/home/user/prior_forecasts`, `/prior_forecasts` — all absent), so the in-repo copies were used | — |

**Revision check — nothing has been restated.** The processed series is monotone non-decreasing in
both metrics throughout, no row carries one metric only, and **every data day the 2026-12-15
vintage quoted is unchanged**: 2026-12-12 = 13 210 / 6 598 (that vintage's anchor), 2026-12-11 =
13 158 / 6 575, 2026-12-09 = 13 037 / 6 495, 2026-12-05 = 12 758 / 6 332, 2026-12-04 = 12 668 /
6 289, 2026-11-30 = 12 426 / 6 122, 2026-11-29 = 12 366 / 6 082, 2026-11-22 = 11 886 / 5 832,
2026-10-31 = 10 467 / 5 103, and the 2026-10-30 death cell still carries the **pre-harmonisation**
5 058 (`frame.revision_check`, re-asserted independently in the check script from the raw CSV).
The 29 October Ituri harmonisation (+314 deaths) has now gone **fifty-one days** without being
re-applied while a *new* reconciliation remains announced and undelivered (§3.10).

**Quotation discipline.** Every INSP sentence this note relies on for a number — every laboratory
line, every burial-queue reading, every contact-follow-up and alert-table figure — is asserted
**verbatim present** in the in-repo corpus by the frame builder before it is used
(`frame.verified_quotations`, 55 fragments, 0 failures). If a wording changes upstream, the frame
builder stops rather than silently mis-parsing.

**Mobility note.** The mirror carries **no cohort-week reporting signal** and contributes nothing
quantitative; it is **20.0 weeks** stale at the cohort Monday. Its only bearing is structural: the
corridors it maps are the same peripheral areas (Bas-Uélé, Nord-/Sud-Ubangi, Tshopo) where INSP
reports the weakest upward data flow — a qualitative argument for a fat right tail, not a model
input.

**Safety boundary.** Only population-level surveillance and reporting-delay statistics were taken
from any source. The pharma summary, which is largely clinical, was read **only** for the
publication-date wording. Records in `flexible_summary.json` that are operational
biological-methods material — including a newly added Phase 1 antibody-trial registration (record
423) — were **not opened, summarised, transformed or used**, and nothing in this note or in the
code depends on them. The TUMAINI trial-footprint record (effectiveness 186) was likewise not used:
it is clinical-trial operations, not surveillance timeliness. Where any other source also contains
laboratory-method, diagnostic, clinical or other operational-protocol material, those portions were
not read or used; from the laboratory narrative only aggregate counts of samples **received** and
**analysed**, and aggregate counts of bodies **swabbed** and burials **postponed**, were taken.

### 1.2 Web — methods, delay anchors and forecast context (no current-outbreak counts taken from here)

- **epiforecasts, *BVDOutbreakSize*** — <https://epiforecasts.io/BVDOutbreakSize/dev/estimates/summary>,
  **re-fetched 2026-12-22** at this vintage's cut-off. It **has updated**: data as of **12 December
  2026**, page last updated **15 December 2026**, latest growth rate **−0.006 to +0.005 per day**
  (30 %; −0.024 to +0.025 at 90 %), latest R **0.92–1.07** (30 %; 0.7–1.38 at 90 %), **13 210
  laboratory-confirmed cases** at the cut-off — which reproduces this repository's series at data
  day 2026-12-12 **exactly** (asserted in the check script). It publishes **no numerical
  reporting-delay distribution, no nowcast of incomplete recent weeks and no backfill or
  right-truncation estimate** (confirmed again on the fetched page; its diagnostics table lists a
  "delay sensitivity" fit but shows no delay parameters and no adjusted counts). Its growth
  posterior is one of the two anchors for the occurrence tilt (§5.4 item 4).
- **A targeted search for an independent nowcast, backfill or right-truncation analysis of this
  outbreak returned none again** (WebSearch, **2026-12-22**: "Bundibugyo Ebola 2026 DRC nowcast
  reporting delay right-truncation backfill epidemiological week completeness", and a second search
  for WHO AFRO December situation-report data completeness and notification-date reporting) — the
  **tenth consecutive** vintage. The results were WHO AFRO weekly external situation reports, WHO
  Disease Outbreak News, ECDC event pages, UKHSA "Outbreaks under monitoring" and a CDC MMWR note;
  none supplies a delay distribution. Three points are corroborative and used as such only:
  ECDC states that DRC's confirmed case and death figures are **under continuous review and
  harmonisation** (support for the batch channel `q`, and corroborated in-repo by §3.10); ECDC's
  17 December page carries **13 392 confirmed cases and 6 710 deaths as of 15 December**, which is
  the repository series at data day 2026-12-15 **exactly**, an independent check that the series is
  the official one and that external trackers run one to two days behind it; and WHO plots
  confirmed cases and deaths **by date of notification**, i.e. by report date rather than onset.
  Representative URLs:
  <https://www.ecdc.europa.eu/en/public-health-events/2026-eip-00026/2026-12-17>,
  <https://www.ecdc.europa.eu/en/public-health-events/2026-eip-00026/2026-12-10>,
  <https://www.who.int/emergencies/disease-outbreak-news/item/2026-DON617>,
  <https://www.afro.who.int/outbreaks-and-emergencies-updates>,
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
  is why `H_deaths` keeps 0.36 of its mass beyond +4 (§5.4 item 18).
- **Reporting-delay / nowcasting method literature** (no outbreak figures taken): Höhle & an der
  Heiden (2014) right-truncated-delay formulation; McGough, Johansson, Lipsitch & Menzies (2020)
  occurrence-intensity × delay-PMF decomposition; van de Kassteele, Eilers & Wallinga (2019) shape
  constraints; Park *et al.* (2024) double-interval-censoring continuity correction.
- **The cohort-week operational findings taken from the in-repo web record** (each is a
  population-level response/surveillance fact, not an operational protocol):
  Radio Okapi, 15 December 2026
  (<https://www.radiookapi.net/2026/12/15/actualite/sante/les-agents-de-la-riposte-contre-ebola-beni-reclament-sept-mois-darrieres>)
  and Bénin Web TV relaying ACP and Bunia Actualité, 15 December 2026
  (<https://beninwebtv.bj/rdc-les-impayes-perturbent-la-riposte-contre-ebola-a-beni/>)
  — more than a hundred Beni response workers (risk communication, psychosocial, burial, logistics,
  security) protested on **14 December** over seven months of arrears; police fired warning shots;
  the burial contractors suspended their strike the same day on assurances alone.
  ACP, 21 December 2026
  (<https://acp.cd/province/ebola-lexecutif-national-reaffirme-son-soutien-aux-equipes-de-riposte-au-nord-kivu/>)
  — the health ministry's commitment to a **biometric register and regular payment** of response
  personnel (a pledge, not a confirmed disbursement).
  MSF, 17 December 2026
  (<https://www.msf.org/drc-attacks-healthcare-jeopardise-patient-and-staff-safety-north-kivu-province>),
  with Radio Okapi and ACP of the same day
  (<https://www.radiookapi.net/2026/12/17/actualite/securite/deux-tentatives-dincendie-contre-des-centres-de-traitement-ebola-beni>)
  — **two petrol-bomb attacks on the MSF Ebola treatment centre and one on a supported health
  centre on 16 December**, the third time that centre had been targeted in 40 days; four arrests.
  Radio Moto and Radio Okapi, 20 December 2026
  (<https://www.radiomoto.net/2026/12/20/beni-saturation-a-la-morgue-du-hgr-98-corps-recenses-pour-une-capacite-de-26-places/>,
  <https://www.radiookapi.net/2026/12/20/actualite/sante/saturation-de-la-morgue-de-beni-98-corps-conserves-pour-une-capacite-de>)
  — Beni general-hospital morgue holding **98 bodies against a 26-place capacity**, raised on
  **18 December**, with community leaders urging families not to delay burials. *Both sources state
  that most of the 98 are long-unclaimed non-Ebola bodies, so this is an upstream constraint on
  burial turnaround, not a measure of Ebola burial refusal, and it is used only that way.*
  Radio Moto, 16 December 2026
  (<https://www.radiomoto.net/2026/12/16/butembo-et-beni-pres-de-200-deces-chez-les-enseignants-et-eleves-en-14-jours-mouvements-citoyens/>)
  — the `ville morte` of 16 December was observed unevenly (economic activity slowed in Beni, normal
  in Butembo). *The organisers' claim of "nearly 200 deaths in 14 days" is an unverified activist
  figure and is **not** used as a count anywhere.*
  Associated Press via PBS NewsHour and Africanews, 18–21 December 2026
  (<https://www.pbs.org/newshour/world/violence-means-congos-ebola-outbreak-could-last-at-least-until-vaccine-is-ready-who-chief-says>,
  <https://www.africanews.com/2026/12/21/who-chief-warns-dr-congo-armed-violence-makes-ebola-fight-nearly-impossible/>)
  — the WHO Director-General's third in-country visit, Kinshasa, Bunia and Mabalako, 18–20 December.
- **A reporting-discrepancy flag, used as context only.** `other_findings_summary.json` record 140
  documents **four different national cumulative figures in circulation in the same week** —
  Actualité.cd attributing 13 346 / 6 678 to INSP as of 14 December and 13 566 / 6 800 to WHO as of
  18 December, the IRC compilation quoted by Al Jazeera giving "more than 6 600 killed and more than
  13 300 infected", Africanews publishing 6 800 / 13 566 with **no as-of date**, and AP rendering it
  as "more than 13 500". The forecast-relevant point is **not** the tally but that a roughly
  220-case gap opens between originators within four days and that at least two international
  outlets publish undated totals. The repository series agrees exactly with the INSP-dated figures;
  **no count was taken from any of those outlets.**

### 1.3 Scripts written for this vintage

| Script | What it does |
|---|---|
| `reasoning/code/2026-12-22_future-underreporting-full_frame.py` | **evidence extraction only.** Reads in-repo files and writes every observed current-outbreak quantity used below into `…_frame.json`, asserting each quoted INSP fragment verbatim present in the corpus and failing loudly wherever a fact the model relies on could silently stop being true |
| `reasoning/code/2026-12-22_future-underreporting-full_model.py` | the nowcast. Every judgement call is a named `PARAMS` entry carrying its justification string and its 2026-12-15 value. **Produces the published CSV.** 400 000 draws, seed 20261222 |
| `reasoning/code/2026-12-22_future-underreporting-full_handcheck.py` | reproduces all **fifteen** `p_k` (2 metrics × 5 horizons × 3 pure cuts) by a different numerical route (log-linear interpolation on the tabulated marginal CDF) and computes the structural right-truncation floors |
| `reasoning/code/2026-12-22_future-underreporting-full_sensitivity.py` | 58 scenarios × 120 000 draws, one named judgement call at a time, plus the `ALL_as_prev` architecture check |
| `reasoning/code/2026-12-22_future-underreporting-full_implied-counts.py` | the context-only count arithmetic of §7 and the burial-queue cross-check |
| `reasoning/code/2026-12-22_future-underreporting-full_check.py` | the self-check: **2 027 assertions, 0 failures** |

---

## 2. Frame

### 2.1 Country
DRC only. No Uganda or other-country figure enters anything here.

### 2.2 Week and anchor

`forecast_date` 2026-12-22 is a **Tuesday**; the latest Sunday on or before it is **2026-12-20**,
which is `current_week_ending` and the end of **ISO week 2026-W51** (Mon 2026-12-14 → Sun
2026-12-20). The DRC series' last row carrying confirmed cases or deaths is **2026-12-18**, so
`anchor_date` = **2026-12-18** and `anchor` = **13 566 cases / 6 800 deaths**. The anchor is the
cohort week's **Friday**, four days after the cohort Monday.

| | cases | deaths |
|---|---|---|
| cohort week Mon–Fri (2026-12-14…18), **in the series** | **288** | **165** |
| cohort week Saturday (2026-12-19), **narrative only** (SitRep N°219) | 71 | 43 |
| cohort week **Mon–Sat**, announced | **359** | **208** |
| previous week Mon–Sat (2026-12-07…12), announced | 370 | 214 |
| previous week **complete** (now observable) | **438** | **251** |
| W49 complete (2026-11-30…12-06) | 474 | 302 |
| W48 complete (2026-11-23…29) | 480 | 250 |

### 2.3 Cut convention — a **three-point mixture**, `cut_0 ∈ {4, 5, 6}` with weights 0.10 / 0.75 / 0.15

The cut is the latest information a reader has "by `current_week_ending`". This vintage three
readings are defensible, and all three are carried.

**The publication reading, `cut_0 = 5` (weight 0.75) — the base, as in every previous vintage.**
INSP publishes data day D on D+1, so everything published on or before Sunday 2026-12-20 is
everything through data day **Saturday 2026-12-19**, five days after the cohort Monday. Three
repository facts pin it:

1. the INSP publication lag is **1 day on 87 of the 88 data days since 2026-09-20**, the sole
   exception being data day 2026-10-11 published 2026-10-13 (`frame.insp_publication_lag`);
2. the pharma summary states the convention in INSP's own words on **all six** cohort days —
   *"INSP reported for D (reported D+1)"* (`frame.publication_convention_pharma`, 6/6);
3. the **last INSP report ingested anywhere in this repository** is the one published 2026-12-20
   for data day 2026-12-19, so the corpus boundary **is** the cut
   (`corpus_boundary_equals_week_end = true`).

**The series reading, `cut_0 = 4` (weight 0.10) — new this vintage.** `anchor_date` is 2026-12-18,
the cohort Friday, because the 2026-12-19 row has blank confirmed-count cells. A reader who takes
the processed series as the whole of "what has been reported" is at cut 4, with **both** the cohort
Saturday and the cohort Sunday carrying no available delay. The weight is 0.10, not more, because
(a) the blank is an ingestion gap rather than an INSP non-publication — SitRep N°219 is in the
corpus and its cumulative totals reconcile to the anchor exactly
(`frame.cut_day_row.narrative_cum_equals_anchor_plus_day = true`); (b) the same series has had this
kind of blank twice before (2026-10-07, 2026-10-08) without the underlying reports being missing;
and (c) switching the convention wholesale would break comparability with every earlier vintage.

**The data-day reading, `cut_0 = 6` (weight 0.15) — unchanged.** "As of" data day 2026-12-20 is a
row that exists **nowhere** in the repository, neither in the series nor in the narrative
(`dataday_reading_row_observed = false`). The weight is held at 0.15 for the same reason as last
week: the question is a definition, not a fact, and that Sunday report certainly exists at INSP.

Each draw carries **ONE** cut sequence, so the coherence identities are exact on every draw; the
mixture widens both tails. All three pure readings are published as scenarios:
`cut0_4_pure` (cases 0.943 / deaths 0.718), `cut0_5_pure` (0.906 / 0.634), `cut0_6_pure`
(0.862 / 0.547). `cut0_5_pure` is the like-for-like comparison with every earlier vintage;
`cut0_two_point_as_prev` (0.901 / 0.623) shows what last vintage's two-point mixture would give.

### 2.4 Horizons

| horizon | `horizon_week_ending` = `horizon_date` | cut, days after cohort Monday |
|---|---|---|
| 0 | 2026-12-20 | 5 (4 with prob 0.10; 6 with prob 0.15) |
| +1 | 2026-12-27 | 12 |
| +2 | 2027-01-03 | 19 |
| +3 | 2027-01-10 | 26 |
| +4 | 2027-01-17 | 33 |

---

## 3. Evidence

### 3.1 Daily reconstruction of the cohort week (SitReps N°214–N°219) — six of seven days

| data day | SitRep | new cases | community deaths | treatment-centre deaths | stated day deaths | series Δcases | series Δdeaths |
|---|---|---|---|---|---|---|---|
| Mon 2026-12-14 | N°214 | 68 | 26 | 17 | 43 | 68 | 43 |
| Tue 2026-12-15 | N°215 | 46 | 19 | 13 | 32 | 46 | 32 |
| Wed 2026-12-16 | N°216 | 53 | 20 | 11 | 31 | 53 | 31 |
| Thu 2026-12-17 | N°217 | 48 | 14 | 12 | 26 | 48 | 26 |
| Fri 2026-12-18 | N°218 | 73 | 22 | 11 | 33 | 73 | 33 |
| Sat 2026-12-19 | N°219 | 71 | 28 | 15 | 43 | **blank row** | **blank row** |
| **Mon–Sat** | | **359** | **129** | **79** | **208** | 288 (Mon–Fri) | 165 (Mon–Fri) |
| Sun 2026-12-20 | — | **not published / not ingested** | | | | | |

The community + treatment-centre split closes **exactly** against INSP's stated day total on
**6 of 6** cohort days (129 + 79 = 208), and that stated day total equals the series increment on
**5 of 5** days the series carries. On the sixth, the narrative cumulative 13 637 / 6 843 equals the
2026-12-18 anchor plus the stated day increment exactly. This is now the **only** daily identity the
cohort week supplies, the national laboratory one still being absent (§3.3).

### 3.2 Corpus completeness

Six of seven cohort data days are present in the SitRep narrative; five of seven are in the
numerical series. The cohort Sunday is absent from both. No cohort day is missing a case count, a
death split or a stated cumulative total in the narrative.

### 3.3 The case series still cannot be shown to be a laboratory-result-date series

INSP's national sentence *"of N samples analysed, M (x %) were positive"* appears for the last time
on data day **2026-12-05** and for **no cohort day** — a second consecutive vintage without it
(`frame.provincial_testing.national_positivity_line_present_anywhere_after_2026_12_05 = false`,
asserted). What survives is the death-split identity above and the cumulative reconciliation. The
consequence is handled in exactly two places and nowhere else: `case_specimen_to_count_sdlog` is
**held** at last week's widened [0.55, 1.15] (not widened further, because the provincial substitute
improved materially — §3.6), and the regime scorecard carries an observability charge (§3.11f).

### 3.4 Magnitude of right-truncation

Under the publication cut the cohort **Sunday has −0.5 days of delay available**, so its occurrences
cannot be reported at horizon 0 under *any* delay shape. With the model's occurrence weights that
alone bounds `unreported_this_week` from below by **0.1407**
(`handcheck.structural_floor…cut0_5`). Under the series cut (weight 0.10) the Saturday is excluded
too and the floor is **0.2822**. Under the data-day cut (weight 0.15) every occurrence day has
positive delay available and the floor is 0. All published headlines sit well above their own floor
(asserted in the check script).

The **ex-post** reading of the previous cohort week says the floor is not an artefact of a quiet
seventh day: complete W50 is now observable, and its Sunday carried **68 of 438 cases (15.5 %)** and
**37 of 251 deaths (14.7 %)**, both at or above the uniform 14.3 %. Over the three complete weeks
now available the Sunday share averages **14.27 %** (cases) and **14.12 %** (deaths).

### 3.5 Is the week faster or slower on the laboratory side? — **a clear scale-up at a falling yield**

Two-province (Ituri + North Kivu, ~94 % of confirmations) **received** counts on the days **both**
provinces published:

| | days both published | samples received / day | positivity proxy (national confirmations ÷ two-province receipts) |
|---|---|---|---|
| previous week Mon–Sat | 7, 8, 9, 11 Dec | **506.8** | **12.33 %** |
| cohort week Mon–Sat | **all six days** | **563.8** (**+11.3 %**) | **10.61 %** (**−1.72 pt**) |

Daily two-province receipts across the cohort week: 505, 477, 612, 519, 728, 542. Restricting to
the four weekdays the previous week published (Mon, Tue, Wed, Fri) gives **580.5 a day (+14.6 %)**
at **10.34 % (−2.0 pt)**, so the direction does not depend on which days are compared. More
screening per confirmation is faster ascertainment, and this is the largest laboratory credit any
vintage of this note has given (−0.005; §5.4 item 5a). The proxy's numerator is national and its
denominator two-province, so it is used only for the week-over-week **direction**.

### 3.6 Direct measurement of specimen-side right-truncation — **fully observed, slightly more clogged**

Pending share (received − analysed, as % of received), by day
(`frame.provincial_testing.cohort_mon_sat.pending_pct_by_day`):

| | 14 Dec | 15 Dec | 16 Dec | 17 Dec | 18 Dec | **19 Dec (cut)** |
|---|---|---|---|---|---|---|
| North Kivu | 11.92 | 0.36 | 2.08 | 0.00 | 5.84 | **6.11** (19 of 311) |
| Ituri | 0.00 | 21.18 | 0.00 | 0.00 | 0.00 | **0.00** (0 of 231) |

Pooled over the week: North Kivu 86 of 1 966 = **4.37 %**, Ituri 43 of 1 417 = **3.03 %**, together
129 of 3 383 = **3.81 %**. At the cut, pooled **3.51 %** (19 of 542).

For the first time in three vintages **both** provinces published a laboratory line on **all six**
cohort days **including the cut day** — 12 of 12 province-days, against 10 of 12 last week when
Ituri was silent at the cut. So the measurement is better observed; the *level*, though, is worse
than last week's 1.96 % at the cut. Better observed and slightly more clogged: the credit nearly
cancels (−0.001 against last week's −0.006; §5.4 item 5b). (North Kivu's 17 December line states
275 received and 277 analysed — more analysed than received, a carry-over — so `analysed` is capped
at `received` for the pending calculation and the published wording is kept verbatim in the frame.)

Three smaller provinces remain backlogged and are the reason line (c) of the scorecard is a debit:
**Bas-Uélé** returned **22 invalid results among 32 analysed** on 18 December, carried **21 samples
over** on 19 December, asked for authorisation to destroy samples held more than a month and
reported a shortage of analysers, with INSP naming *"the increase of invalid results linked to
sample conservation delays"* as a challenge; **Haut-Uélé** stayed at **three of 13 laboratories
(23.1 %)** on every cohort day and on 19 December published a sample table that does not reconcile
(62 samples against 55 positives); **Tshopo** sampled **six of 24** suspected cases on 16 December.

### 3.7 Delay-shape evidence on the death channel — **the queue drained**

Little's-law depth = (end-of-day postponed burial alerts) ÷ (bodies swabbed that day). INSP states
the queue two ways — explicitly (*"N alerts postponed at the end of the day"*) and from the other
side in the next day's sentence (*"including N postponed from the previous day"*). The
**augmented** reading uses both, with the **same rule on both weeks**; the **strict** reading uses
only the explicit statements. Every row carries the INSP wording it is read from, asserted present.

**Ituri** — previous week (W50) 8/35, 14/59, 27/79, 8/61, 8/52 → **65/286 = 0.227 d**;
cohort week 2/38, 7/62, 13/69, 13/68, 10/63, 9/62 → **54/362 = 0.149 d**.

**North Kivu** — previous week 99/77, 89/2, 76/83, 89/57, 76/68, 78/58 → **507/345 = 1.470 d**;
cohort week 96/78, 110/75, 108/78, 101/65 → **415/296 = 1.402 d**.

**Three like-for-like readings of the week-over-week change:**

| reading | previous (W50) | cohort (W51) | change |
|---|---|---|---|
| (i) Ituri only, augmented on both weeks | 0.227 d | 0.149 d | **−0.078 d** |
| (ii) two provinces, strict parse on both weeks | 0.972 d | 0.729 d | **−0.244 d** |
| (iii) two provinces, augmented on both weeks | 0.906 d | 0.713 d | **−0.194 d** |
| **median** | | | **−0.194 d** |

**All three point the same way for the first time in this series.** Robustness: dropping the
deepest single cohort row (North Kivu, 19 December) still leaves the two-province change at
**−0.286 d**, so the improvement does not rest on one day — and unlike last week there is no
extreme row such as North Kivu's two-bodies-swabbed on 8 December to worry about.

**Throughput rose as well.** Matched Mon–Sat, Ituri went from **57.2 to 60.3** bodies swabbed a day
(**+5.5 %**) and North Kivu from **57.5 to 74.0** (**+28.7 %**). The teams are swabbing more bodies
and ending the day with fewer alerts outstanding — a genuine, two-sided improvement, and the one
place where the week's stoppages did **not** show up, because the Beni burial contractors suspended
their strike on 14 December itself.

**The counter-evidence, which is why the half-width stays at 2.00 d.** Beni's general-hospital
morgue held **98 bodies against a 26-place capacity** on 18 December (most of them long-unclaimed
non-Ebola bodies, per both sources); INSP records bodies **buried without safe and dignified
burial** in Tshopo on 17 and 18 December and refusals of post-mortem swabs in Tshopo and Haut-Uélé;
Tshopo and Haut-Uélé remain outside the channel entirely; and this measurement has now moved
**−0.256, +0.271, −0.194 d** in three consecutive weeks, which is direct evidence that its level is
unstable at the ±0.3 d scale.

### 3.8 Backlog-dump screen — **no flag in either metric**

On 1-day increments since 2026-08-01: cases mean 71.2, sd 17.0, threshold mean + 2 sd = **105.2**;
the cohort's largest increment is **73** (18 December). Deaths mean 37.3, sd 9.7, threshold
**56.8**; largest cohort increment **43** (14 and 19 December). No cohort day is flagged
(`frame.backlog_dump_screen`). Neither is any health-zone event: INSP states **no new health zone
was affected** on each of the six cohort days and the national count stands unchanged at **69 of
178 zones and 249 of 3 104 areas**. Two provinces have now passed 42 days since their last confirmed
case (Sud-Ubangi 88 days, Bas-Uélé 71) with Nord-Ubangi four days short — a **shrinking** rather
than a growing periphery, which is an argument against, not for, a new-zone batch.

### 3.9 Composition of the cohort week — **the quietest week this parameter pair has had**

| | cohort raw | correction applied | corrected | pooled with complete W50 | **70/30 value** |
|---|---|---|---|---|---|
| `w_pm` = community post-mortem ÷ cases | 129/359 = **0.3593** | +0.0037 | 0.3630 | 0.3505 (796 cases) | **0.3593** |
| `w_cte` = treatment-centre deaths ÷ day deaths | 79/208 = **0.3798** | −0.0069 | 0.3729 | 0.3908 (458 deaths) | **0.3783** |

Daily cohort `w_pm`: 0.382, 0.413, 0.377, 0.292, 0.301, 0.394 — the tightest daily spread of any
cohort week so far. Daily cohort `w_cte`: 0.395, 0.406, 0.355, 0.462, 0.333, 0.349.
Weekly complete readings: W48 `w_pm` 0.3271 / `w_cte` 0.3720, W49 0.4093 / 0.3576,
W50 **0.3432 / 0.4000**.

**The partial-window correction is now estimated on three weeks and applied at shrink 0.60.**
The Mon-Sat→complete corrections observable in the series are W48 (−0.0039, +0.0104), W49 (+0.0062,
−0.0104) and W50 (**+0.0162, −0.0346**); their means are **+0.0062** and **−0.0115**.
**It passed its sign test this week and failed its magnitude test.** The 2026-12-15 vintage applied
+0.0031 and −0.0052 at half strength; the realised W50 corrections are +0.0162 and −0.0346 — the
**same direction on both shares**, but five to seven times larger. Raising the shrink from 0.50 to
0.60 is the minimal response to a sign test that has now passed two of three times; leaving both
concentrations where they are is the minimal response to a magnitude test that failed.

**External check on `w_cte`.** WHO's Director-General told the UN Security Council on 9 December
2026 that **six in ten** Ebola deaths occurred outside treatment centres, i.e. `w_cte` ≈ **0.40**.
At 0.378 the model sits just below WHO's framing rather than at odds with it. The fall is coherent
with the week's own story: the Beni treatment centre was fire-bombed twice on 16 December and a
`ville morte` was called the same day, both of which push deaths out of treatment centres.

### 3.10 **The batch channel, announced and slipping** — the Ituri/Tshopo reconciliation

`frame.data_harmonisation_exercise`, built from `context_summary.json` (record starting 2026-12-06,
category `surveillance_data_quality`, location `national`):

- stated on **every one of the fourteen data days from 2026-12-06 to 2026-12-19**, i.e. on every
  cohort data day;
- on 14–17 December, the full formula: a *"work of harmonisation and reconciliation of the data
  between the team of the data-management pillar and the provinces of **Ituri and Tshopo**"*, with
  *"a harmonisation meeting with the stakeholders … held for validation"*, **493 confirmed deaths**
  still carried on a separate *"to be allocated"* line in Ituri, and explicitly that *"the series
  published for the two provinces **may still be revised**"*;
- on **18 and 19 December the language changes**: INSP reports only that *"the backlog of
  unattributed deaths was unchanged … the Ituri health-zone table again carries 493 confirmed
  deaths as 'to be allocated', with no health zone of attribution, so the province's zonal series
  remains incomplete"* — **the validation meeting is no longer mentioned**
  (`last_two_cohort_days_drop_the_validation_meeting = true`, asserted).

So the **size** of the channel is unchanged or growing — a reconciliation that keeps not happening
does not shrink the stock it is meant to clear, and the 29 October exercise is now **51 days**
un-applied — while its **timing** has got worse. That is why `q_cases` and `q_deaths` are **held**
and the move is in `H` instead, 0.02 back out of (+1, +2) into >+4 on both metrics (§5.4 items
17–18). The counter-pressure is real and dated, which is why the move is only 0.02: the President
put the outbreak in his state-of-the-nation address on 14 December, the WHO Director-General visited
Kinshasa, Bunia and Mabalako on 18–20 December, and the health ministry committed on 21 December to
a biometric register and regular payment of response personnel.

### 3.11 The reporting environment — alerts, contacts, stoppage

**(a) Alert table — complete, cascade better, investigation gap persisting.** Seven provinces
transmitted alert data on **all six** cohort days. Daily alert volume 4 724, 5 793, 4 531, 5 533,
5 361, 5 172 — mean **5 186**, up **5.4 %** on the previous week's 4 921. The transfer share of
investigated suspects ran 67.6, 65.4, 57.9, 68.9, 68.6, 70.8 % — mean **66.5 %**, against 52.5 %
and 68.0 % on the only two days the previous week stated it. Against that, the gap one step earlier
persisted and widened slightly: **358/473 (75.7 %)**, 434/556 (78.1 %), 478/492 (97.2 %), 379/459
(82.6 %), 436/542 (80.4 %) and 356/447 (79.6 %) of validated alerts investigated — mean **82.3 %**
against 83.7–86.1 % a week ago.

**(b) Contact follow-up — a clear collapse, with a turn at the end.** National rate 74.4, 74.4,
74.4, 73.5, 77.8, 78.9 % — mean **75.6 %** against **81.9 %** a week ago, a fall of **6.3 points**.
Denominator 28 842, 31 873, 30 910, 25 055, 26 575, 25 986 — mean **28 207**, down **8.9 %** on
30 959. INSP attributes the fall explicitly to *"a strike of the response providers"* in several
North Kivu health zones: Beni saw only **32 %** of its contacts on 17 December (2 059 of 6 465) with
**2 293 lost to follow-up for more than 72 hours**, and concentrated 73 % of the province's
unseen contacts. Haut-Uélé's Rungu health zone saw **12 of 131** contacts on 18 December, 119 of
them having moved after armed exactions. The strike was **lifted on the evening of 17 December**
and the series turned immediately: 73.5 → 77.8 → 78.9 %, with Beni recovering 32 → 43 → 55 %. That
turn is why the debit is +0.008 rather than larger.

**(c) Security and stoppage — concentrated, severe, and time-limited.** Inside the cohort week:
more than a hundred Beni response workers protested on **14 December** over seven months of arrears,
spanning the risk-communication, psychosocial, burial, logistics and security pillars, with police
warning shots and vandalism at the health-zone office; **seven points of control** in Beni, Oicha
and Mabalako struck from 14 December; the Masereka transit-centre providers struck; INSP records
Beni's infection-prevention and safe-burial activities **paralysed by demonstrators on 16 December**;
**two petrol-bomb attacks hit MSF's Ebola treatment centre and a third a supported health centre**
on 16 December, the third time that centre had been targeted in 40 days, with four arrests; a
`ville morte` was called for 16 December and partly observed in Beni (not in Butembo); and Beni's
general-hospital morgue was reported saturated on 18 December.

**Against all that**, and why the security line is **lower** than last week's: the burial
contractors suspended their strike on 14 December itself, the wider provider strike was lifted on
the evening of 17 December with measurable recovery on 18–19 December in three separate indicators
(contact follow-up, North Kivu burials, daily confirmations 48 → 73 → 71), **no new health zone was
affected** on any cohort day, **no open-ended cut-off of health zones** is recorded inside this week
(last week's seven cut-off Ituri zones have no successor record — see §4.6 for why that is not read
as restoration), the WHO Director-General visited on 18–20 December, and the national health
ministry committed on 21 December to pay registered responders.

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
4. **The national laboratory identity is unavailable for a second week.** The national
   samples-analysed/positives line is published for no cohort day, so the daily check that pinned
   the case channel in eight earlier vintages cannot be run at all. It is replaced by a
   two-province pending measurement that is now complete but is not the same quantity.
5. **The series/narrative divergence cannot be resolved from inside the repository.** I can see that
   the 2026-12-19 row is blank and that SitRep N°219 exists and reconciles; I cannot tell whether
   the blank is a parse failure, a deliberate withholding, or a provisional figure awaiting
   validation. That is exactly why it is carried as a 0.10 mixture weight rather than resolved.
6. **Whether the seven cut-off Ituri health zones of last week were restored.** No in-repo source
   says they were; the absence of a successor record is not evidence of restoration. The improvement
   in Ituri's own queue and laboratory lines is consistent with partial restoration but does not
   demonstrate it, and nothing in the model was moved on the assumption that it happened.
7. **Whether the strike-suppressed case-finding of 14–17 December will be recovered.** Contact
   follow-up, alert investigation and burials were all depressed mid-week. Some of what was missed
   will be found retrospectively (this task) and some never (the other task). The repository does
   not separate them.
8. **The batch channel's SIZE is announced but not quantified.** INSP says the Ituri/Tshopo figures
   may be revised; it does not say by how much, in which direction, or when. The 493 unattributed
   Ituri deaths are already in the national total, so they are not a stock of unreported deaths.
9. **No independent nowcast exists** for this outbreak (tenth consecutive negative search), so there
   is no external estimate of these quantities to calibrate against.
10. **Mobility data is 20 weeks stale** and contributes nothing quantitative.

---

## 5. Model

### 5.1 Why an analytic single-week nowcast rather than a fitted triangle

Because no triangle exists (§4.1). The estimator follows the Höhle / an der Heiden formulation —
treat `p_k` as a **right-truncated delay CDF** evaluated at the cut, not as an empirical completion
ratio — with the McGough *et al.* decomposition of occurrence intensity × delay PMF, and the
van de Kassteele shape constraints (unimodal in delay, effectively zero beyond a maximum delay),
which the lognormal components satisfy by construction.

### 5.2 Estimator

Per metric and per Monte-Carlo draw (400 000 draws, seed 20261222):

```
cut_0 ~ 4 w.p. 0.10 ; 5 w.p. 0.75 ; 6 w.p. 0.15      (ONE cut sequence per draw)
p_k   = (1 - q) * E_u[ F_routine(cut_0 + 7k - u + 0.5) ]  +  q * Hcum_k

unreported_this_week    = 1 - p_0
late_report_fraction_+k = p_k - p_{k-1}
still_unreported_+k     = 1 - p_k
```

with `u = 0 (Mon 2026-12-14) … 6 (Sun 2026-12-20)`, occurrence-day weights `w_u ∝ exp(r u)`, and
the +0.5-day double-interval-censoring continuity correction of Park *et al.* The coherence
identities hold **exactly on every draw** (asserted at `atol = 1e-9` inside the model); the
published numbers are **marginal quantiles** of that joint distribution.

Two channels are mixed. `F_routine` is the routine surveillance pathway. `q` is the share of the
eventually-reported cohort that reaches the national total only through database cleaning /
provincial reconciliation — a **batch** channel with no mass at lag 0 and its own weekly timing `H`
over (+1, +2, +3, +4, >+4).

### 5.3 Routine delay distributions

**Cases** — a mixture of a living channel and a post-mortem channel, weighted by `w_pm` = 0.359:

- living: onset → specimen (lognormal, median anchored at **4.4 d**, log-sd 0.19, clipped to the
  NEJM 95 % CrI on the median **[3.0, 7.8]**, component sd-log U(0.72, 1.05)), convolved
  (Fenton–Wilkinson) with specimen → national count (median U(0.55, 1.80) d, sd-log U(0.55, 1.15));
- post-mortem: onset → death (median U(7.2, 9.6) d, sd-log U(0.45, 0.75) — **biological, and the one
  component NOT scaled by the regime factor**), convolved with death → post-mortem result.

**Deaths** — a mixture weighted by `w_cte` = 0.378:

- intra-treatment-centre: death → report, median U(0.35, 1.00) d — same-day to next-day, because the
  community / intra-CTE split closes against INSP's own stated day total on **6 of 6** cohort days;
- community: death → post-mortem result, median **U(1.93, 5.93) d** (centre **3.93 d**), sd-log
  U(0.80, 1.38) — the shared physical channel, sped up by the median queue reading (§3.7).

All reporting-side medians are multiplied by a **system-wide timeliness regime factor**
`g ~ LogNormal(0.027, 0.165)` clipped to [0.68, 1.50] (realised median **1.028**, 90 %
0.783–1.348). The onset→death component is excluded from `g` because it is biology, not reporting.

### 5.4 The judgement calls, and what each rests on

Every entry below is a named `PARAMS` key in the model script carrying its justification string and
its 2026-12-15 value; the isolated effect of each is the corresponding scenario in §9.

| # | parameter | 12-15 → **12-22** | rests on | isolated effect (median, cases / deaths) |
|---|---|---|---|---|
| 1 | `cut0_offset_days` | 5 → **5** | §2.3. The publication cut is observed on all three legs again — the 1-day lag on 87 of 88 data days, INSP's own "reported D+1" wording 6/6, and the corpus boundary being exactly 2026-12-20. It is **no longer** equal to `anchor_date`, which is handled by item 3, not by moving this value | — |
| 2 | `cut0_plus1_prob` | 0.15 → **0.15** | §2.3. The 2026-12-20 data-day row exists nowhere in the repository; the question remains a definition rather than a fact | `cut0_6_pure` 0.862 / 0.547 |
| 3 | **`cut0_minus1_prob`** | 0.00 → **0.10** | **the only structural change this vintage.** `anchor_date` = 2026-12-18 because the series' 2026-12-19 row has blank confirmed-count cells, so the series reading is cut 4. Held to 0.10 because the blank is an ingestion gap (SitRep N°219 is in the corpus and reconciles exactly), because the series has blanked rows twice before without the reports being missing, and because switching convention would break comparability | `cut0_4_pure` 0.943 / 0.718; `cut0_two_point_as_prev` 0.901 / 0.623 |
| 4 | `occurrence_tilt_r_mean` | +0.001 → **−0.005** | all four matched report-date readings are now negative: W51/W50 Mon–Sat cases **−0.00431**/day and deaths **−0.00406**/day; W50/W49 complete cases **−0.01128** and deaths **−0.02642**. Mean **−0.01152**/day. epiforecasts **has updated** (data to 12 December, page 15 December) and now gives −0.006 to +0.005 at 30 %, midpoint **−0.0005**, and its 13 210 cases reproduce the series at 2026-12-12 exactly. −0.005 is near the midpoint of the two anchors and inside both | 0.904/0.630 at the in-repo mean; 0.906/0.634 at epiforecasts; 0.906/0.634 flat |
| 5 | `occurrence_tilt_r_sd` | 0.024 → **unchanged** | the four readings span −0.026 to −0.004/day; the cohort's daily case line swings 68, 46, 53, 48, 73, 71 and its death line 43, 32, 31, 26, 33, 43; epiforecasts' 90 % interval alone spans −0.024 to +0.025 | — |
| 6 | `regime_log_mean` | +0.021 → **+0.027** | a named **scorecard** that sums exactly to the value (asserted). **(a) testing −0.005** (two-province receipts 506.8 → 563.8/day, +11.3 %, positivity proxy 12.33 → 10.61 %, −1.72 pt; §3.5). **(b) measured specimen pending −0.001** (12 of 12 province-days published including the cut, against 10 of 12 last week — but pooled pending 3.81 % and 3.51 % at the cut, worse than last week's 1.96 %; §3.6). **(c) laboratory and sampling network +0.005** (Haut-Uélé 3 of 13 laboratories all week and a table that does not reconcile; Bas-Uélé 22 invalid of 32 analysed, 21 carried over, month-old samples, analyser shortage, INSP naming rising invalid results from conservation delays; Tshopo 6 of 24 suspected cases sampled; §3.6). **(d) alert table and investigation +0.001** (seven provinces 6/6, volume +5.4 %, transfer share up to 66.5 %; against a persisting 82.3 % investigation share; §3.11a). **(e) contact follow-up +0.008** (81.9 → 75.6 %, denominator −8.9 %, Beni at 32 % with 2 293 lost >72 h, Rungu at 9.2 %; partly offset by the 73.5 → 77.8 → 78.9 % turn after the strike was lifted; §3.11b). **(f) publication and observability +0.005** (national laboratory identity still missing; cohort Sunday absent; **and the series itself failing to ingest the cut day**; §3.3, §2.3). **(g) security and stoppage +0.014** (§3.11c, down from +0.016 because the disruption was severe but demonstrably time-limited). **Sum = +0.027** | 0.901/0.628 at `regime_at_zero`; 0.904/0.631 at last week's +0.021 |
| 7 | `regime_log_sd` | 0.160 → **0.165** | widened a third notch: the indicators are more discordant than at any previous vintage — testing up 11–15 % and both laboratories reporting every day, against a 6.3-point fall in contact follow-up, a mid-week strike and fire-bombed treatment centres | negligible on the medians; widens both tails |
| 8 | `w_pm_mean` | 0.361 → **0.359** | §3.9. Cohort raw **0.3593**, corrected (shrink 0.60) 0.3630, pooled with complete W50 0.3505, 70/30 → **0.3593**. Effectively unchanged | 0.905 at the cohort raw; 0.904 at the pooled; 0.903 at complete W50 |
| 9 | `w_pm_conc` | 20 → **20** | held: the sign test passed (argues for tightening), the magnitude test failed by a factor of five (argues for loosening) | — |
| 10 | `case_specimen_to_count_median` | **unchanged** | §3.3. The identity that pinned this level is still unobservable; the weaker aggregation check holds 6/6. Moving the level with no positive evidence would be guessing | 0.918 at the `slow_aggregation` scenario [0.80, 2.40] |
| 11 | `case_specimen_to_count_sdlog` | **[0.55, 1.15] held** | the identity is still missing, so the width stays; it is **not** widened further because the provincial substitute improved materially (12 of 12 province-days, both provinces at the cut) | 0.904 at last week's narrower [0.55, 1.05] |
| 12 | `death_to_pm_result_median` | U(2.12,6.12) → **U(1.93,5.93)** | central anchor 4.121 → **3.927 (−0.194)**, the **median of the three like-for-like queue readings** (−0.078 / −0.244 / −0.194; §3.7), applied as an absolute move because that is what Little's law delivers — and note that applying the weekly change is equivalent to tracking the level. Half-width held at 2.00 d on the demonstrated instability | deaths 0.638 at the previous value; 0.636 at the Ituri-only reading; 0.630 at the strict reading; 0.629 excluding the deepest row |
| 13 | `w_cte_mean` | 0.400 → **0.378** | §3.9. Cohort raw **0.3798**, corrected (shrink 0.60) 0.3729, pooled 0.3908, 70/30 → **0.3783** — a **slower** setting for deaths, coherent with the treatment-centre arson and the `ville morte` of 16 December | deaths 0.625 at the previous value and at WHO's "six in ten"; 0.632 at the cohort raw; 0.628 at the pooled |
| 14 | `w_cte_conc` | 15 → **15** | held for the same two-sided reason as `w_pm_conc`; the share has moved +0.024 then −0.022 in two weeks | — |
| 15 | `q_cases_mean` | 0.175 → **0.175** | **held.** SIZE unchanged or larger (fourteen days announced, nothing delivered, 493 unattributed deaths unchanged, the 29 October exercise 51 days un-applied); against, no new or reactivated health zone 6/6, two provinces past 42 days, no dump-screen exceedance (largest case increment 73 against 105.2), a complete alert table. What moved is the TIMING, so the change is in `H_cases`. Upper anchor unchanged (WHO 26 July: 272 of 839 cases = 32.4 %) | cases `still_+4` 0.058 with no batch channel; 0.098 at the WHO upper anchor |
| 16 | `q_deaths_mean` | 0.230 → **0.230** | **held**, with the legs cancelling. SIZE DOWN: queue 0.906 → 0.713 d, swab throughput +5.5 % / +28.7 %, no cut-off zones recorded this week. SIZE UP: the saturated Beni morgue, bodies buried without safe and dignified burial in Tshopo on two days, refusals of post-mortem swabs in Tshopo and Haut-Uélé, North Kivu still ending every reported day with about 100 alerts postponed, and the arson pushing deaths towards the community route. DELIVERY DOWN (taken in `H_deaths`). Upper anchor unchanged (WHO 26 July: 174 of 470 deaths = 37.0 %) | deaths `still_+4` 0.018 with no batch channel; 0.138 at the WHO upper anchor; 0.042 at the 493/6 800 share |
| 17 | `H_cases` | (0.28,0.27,0.17,0.11,0.17) → **(0.27,0.26,0.17,0.11,0.19)** | 0.02 back out of +1 and +2 into >+4, reversing most of last week's move: the exercise has now been announced on fourteen consecutive days, delivered nothing, and on 18–19 December INSP's record no longer mentions the validation meeting. Only 0.02 because of the dated counter-pressure (presidential address 14 Dec, WHO DG visit 18–20 Dec, ministerial pay commitment 21 Dec) | cases `still_+4` 0.077 at the previous `H` |
| 18 | `H_deaths` | (0.15,0.18,0.19,0.14,0.34) → **(0.14,0.17,0.19,0.14,0.36)** | same reason and same size. The mass stays heavily beyond +4 (0.36 against 0.19 for cases) because an unswabbed death can only enter by administrative reconciliation, the one previous exercise was withdrawn within a day, and the lengthening-outcome-lag finding points the other way | deaths `still_+4` 0.088 at the previous `H` |
| — | `case_onset_to_specimen_*`, `onset_to_death_*`, `cte_death_to_report_*`, `death_to_pm_result_sdlog`, `regime_clip`, `q_cases_conc`, `q_deaths_conc` | **unchanged** | their anchors (NEJM, Ebengo, WHO) did not move; the death split still closes 6/6, so `cte_death_to_report_median` is deliberately left alone; the batch concentrations stay wide because nothing has been **delivered** | — |

### 5.5 Calibration

**(a) Against the NEJM onset→sample statistic.** The living channel's onset→specimen median draws
to **4.52 d** (NEJM point 4.8, 95 % CrI 3.5–7.8) — up from 4.49 last week, purely the regime factor.
The *pooled* case-side onset→specimen quantity, which mixes in the post-mortem channel's whole
onset-to-death interval, is necessarily longer and must not be compared with 4.8 directly.

**(b) Against this outbreak's own direct onset→REPORT measurement.** Ebengo *et al.*'s
Gamma(5.335, 0.620) has mean **8.605 d**, median **8.074 d**. The model's marginal case delay has
median **8.45 d** — **0.37 d slower**, essentially unchanged from last week's 0.38 d. The check
script asserts that the model is slower than the Ebengo median and within 1 d of its mean. The two
still differ in shape: the model's body is slower in the first days (CDF at 3.5 d: 0.160 vs 0.049)
and its tail fatter (at 14.5 d: 0.739 vs 0.928). Taking the gamma literally is the **`ebengo_shape`**
scenario of §9 (headline **0.953**, `still_+4` **0.027**): more missing now, recovered faster.

**(c) Against the external delay range.** The model's case marginal (median 8.45 d) sits between
epiforecasts' Isiro-based ~4 d prior and Akhmetzhanov *et al.*'s 11.6 d mean for North Kivu 2018–19
/ Tariq *et al.*'s terminal 11.9 d — inside the DRC-EVD literature range, nearer its slow end, which
is where a system whose contact follow-up fell to 75.6 % belongs.

**(d) Deaths.** Marginal median **1.91 d** (last week 1.86) — same-day/next-day treatment-centre
deaths mixed with a community post-mortem channel whose central anchor is now 3.93 d. Of the deaths
announced in the cohort week, the model implies about **38 %** occurred in that same week (87 of the
230-death central cohort in §7 = 37.8 %), against 38.7 % a week ago.

**(e) Order-of-magnitude check on the >+4 death mass.** The model puts **9.2 %** of a week's eventual
deaths beyond four weeks. Applied to the 6 843 confirmed deaths accumulated over the epidemic's
~31.3 weeks (2026-05-14 to 2026-12-19), that is ≈ **630** deaths nationally arriving after four weeks. The withdrawn Ituri
exercise alone would have delivered **314**, and the announced reconciliation is working on a file
that carries **493** unattributed Ituri deaths. So the >+4 mass remains of the same order as what
the observed exercises imply — which is why §11 again ranks the batch channel high and why
`big_batch` (`still_+4` = 0.148) remains the relevant upside scenario.

**(f) Burial-queue cross-check on the death channel.** On the cut day INSP states **9** postponed
alerts in Ituri and **101** in North Kivu — **110 bodies in the visible end-of-day queue**. The
cohort week's own yield was 129 community post-mortem confirmations per 658 bodies swabbed =
**0.196 confirmations per body**, so the visible queue alone carries about **21.6 confirmed deaths**
that cannot have been reported by the cut — **8.9 %** of the week's completed announced deaths
(242.2). That is a *floor* on the death channel's carry-over from one directly observed stock, and
it is comfortably inside the model's 63.1 % headline, most of which is the onset/death-to-result
interval rather than a visible queue.

### 5.6 An independent hand-check of the headline

`_handcheck.py` reproduces every `p_k` from three quantities only — the tabulated marginal delay
CDF, the cut, and `q`/`H` — using **log-linear interpolation** rather than the model's own lognormal
evaluation, i.e. a different numerical route. Because `cut_0` is a mixture, the comparison is
against the model's **pure-cut re-runs**. All **thirty** `p_k` values (two metrics × five horizons ×
three cut readings) reproduce within **0.0087**, and the check script asserts it:

| | `p_0` | `p_1` | `p_2` | `p_3` | `p_4` |
|---|---|---|---|---|---|
| cases, hand-check (cut 5) | 0.0978 | 0.4960 | 0.7373 | 0.8535 | 0.9146 |
| cases, model (cut 5) | 0.0938 | 0.4960 | 0.7414 | 0.8593 | 0.9196 |
| deaths, hand-check (cut 5) | 0.3677 | 0.6951 | 0.7914 | 0.8564 | 0.8991 |
| deaths, model (cut 5) | 0.3661 | 0.6996 | 0.7990 | 0.8649 | 0.9076 |
| cases, hand-check (cut 4) | 0.0607 | 0.4530 | 0.7183 | 0.8449 | 0.9102 |
| cases, model (cut 4) | 0.0574 | 0.4522 | 0.7218 | 0.8506 | 0.9153 |

The residual is a Jensen gap (the model's median of a non-linear function of the draws against the
function evaluated at the mean CDF), so a small positive bias is expected.

---

## 6. Results

### 6.1 Cumulative reported share of the week-51 cohort, `p_k` (medians, cut mixture)

| horizon | week ending | cases `p_k` | deaths `p_k` |
|---|---|---|---|
| 0 | 2026-12-20 | **0.095** | **0.369** |
| +1 | 2026-12-27 | 0.497 | 0.700 |
| +2 | 2027-01-03 | 0.742 | 0.799 |
| +3 | 2027-01-10 | 0.859 | 0.865 |
| +4 | 2027-01-17 | 0.920 | 0.908 |

### 6.2 The conditional weekly delay PMF (this *is* the delay distribution)

| | lag 0 | +1 | +2 | +3 | +4 | >+4 |
|---|---|---|---|---|---|---|
| **cases** | 0.095 | **0.398** | 0.240 | 0.115 | 0.057 | 0.080 |
| **deaths** | **0.369** | 0.324 | 0.092 | 0.058 | 0.036 | 0.092 |

Read: a week-51 case that is ever confirmed has about a 1-in-10 chance of being in the national
total by the end of its own week and a 2-in-5 chance of arriving in the single following week;
a week-51 death that is ever confirmed is nearly four times as likely to be in-week, because
two fifths of deaths occur inside treatment centres and enter the same day's table.

### 6.3 Deliverable fractions — medians and 90 % intervals (full 10 %…90 % bands in the CSV)

**Cases**

| quantity | horizon | week ending | median | 90 % interval |
|---|---|---|---|---|
| `unreported_this_week` | 0 | 2026-12-20 | **0.905** | 0.821 – 0.957 |
| `late_report_fraction` | +1 | 2026-12-27 | 0.398 | 0.316 – 0.476 |
| `late_report_fraction` | +2 | 2027-01-03 | 0.240 | 0.179 – 0.306 |
| `late_report_fraction` | +3 | 2027-01-10 | 0.115 | 0.074 – 0.167 |
| `late_report_fraction` | +4 | 2027-01-17 | 0.057 | 0.032 – 0.097 |
| `still_unreported_fraction` | +1 | 2026-12-27 | 0.503 | 0.372 – 0.630 |
| `still_unreported_fraction` | +2 | 2027-01-03 | 0.258 | 0.166 – 0.365 |
| `still_unreported_fraction` | +3 | 2027-01-10 | 0.141 | 0.077 – 0.224 |
| `still_unreported_fraction` | +4 | 2027-01-17 | **0.080** | 0.037 – 0.145 |

**Deaths**

| quantity | horizon | week ending | median | 90 % interval |
|---|---|---|---|---|
| `unreported_this_week` | 0 | 2026-12-20 | **0.631** | 0.473 – 0.768 |
| `late_report_fraction` | +1 | 2026-12-27 | 0.324 | 0.224 – 0.420 |
| `late_report_fraction` | +2 | 2027-01-03 | 0.092 | 0.045 – 0.160 |
| `late_report_fraction` | +3 | 2027-01-10 | 0.058 | 0.024 – 0.129 |
| `late_report_fraction` | +4 | 2027-01-17 | 0.036 | 0.011 – 0.097 |
| `still_unreported_fraction` | +1 | 2026-12-27 | 0.300 | 0.162 – 0.461 |
| `still_unreported_fraction` | +2 | 2027-01-03 | 0.201 | 0.096 – 0.346 |
| `still_unreported_fraction` | +3 | 2027-01-10 | 0.135 | 0.058 – 0.256 |
| `still_unreported_fraction` | +4 | 2027-01-17 | **0.092** | 0.036 – 0.194 |

**How fast it backfills.** Cases: four fifths of everything the delay will ever return arrives in the
first two weeks (0.398 + 0.240 = 0.638 of 0.825 recovered in four weeks = **77 %**). Deaths: the
first week does most of the work (0.324 of 0.539 = **60 %**), but the tail is proportionally fatter —
the `still_+4` share of what is missing at horizon 0 is 0.080/0.905 = **8.8 %** for cases against
0.092/0.631 = **14.6 %** for deaths.

---

## 7. Implied late counts (context only — the deliverable is fractions)

Nothing in the published CSV depends on anything in this section. The cohort week is announced for
six of seven days, so the volume is completed with an explicit rule: the **Sunday share of a
complete reporting week**, averaged over the three weeks where both windows exist (W48 0.100 cases /
0.104 deaths, W49 0.173 / 0.172, W50 0.155 / 0.147), mean **0.1427** and **0.1412**. Applied to the
observed Mon–Sat totals: announced 7-day ≈ **418.8 cases** and **242.2 deaths**.

The volume ANNOUNCED in a reporting week draws on several occurrence weeks, so with a weekly cohort
`C` growing at log rate ρ per week and the conditional weekly delay PMF `f_j` (the >+4 mass placed
at 5.5 weeks), `announced_W = C_W · Σ_j f_j e^{−ρ j}`, hence `C_W = announced_W / S`.

At the model tilt (ρ = 7 × −0.005 = −0.035/week):

| | cohort | in-week | +1 | +2 | +3 | +4 | >+4 | **late total +1…+4** |
|---|---|---|---|---|---|---|---|---|
| cases | 391 | 38 | 158 | 95 | 46 | 23 | 32 | **321** |
| deaths | 230 | 87 | 77 | 22 | 14 | 8 | 22 | **121** |

At the metric-specific W51/W50 Mon–Sat tilts the cohorts are 395 cases / 233 deaths with late totals
324 and 122; at the mean of the four readings, 356 / 215 with 293 and 113; flat growth gives
419 / 242 with 344 and 127. These are **context**: a reader should take from them that roughly
**300–340 week-51 cases and 115–125 week-51 deaths** are expected to arrive as late reports over the
next four weeks, with another ~30 cases and ~22 deaths arriving after that.

---

## 8. Comparison with the 2026-12-15 vintage, and what changed

**No `prior_forecasts/` mount is present** (four candidate paths checked, all absent), so the
in-repo copies of the previous vintages were used as prior and as ex-post test.

### 8.1 What the series has since revealed — seven ex-post tests

1. **No restatement.** Every data day the 2026-12-15 vintage quoted is unchanged (§1.1). The
   pre-harmonisation 2026-10-30 death cell still reads 5 058, so the 29 October exercise is now
   **fifty-one days** un-applied. **PASS** (that vintage assumed no restatement).
2. **The assumed +1 cut existed and was published as assumed.** Data day 2026-12-12 is in the
   series (SitRep N°212) and was published 2026-12-13. **PASS.**
3. **The publication lag held for every new data day** 2026-12-13 … 2026-12-19. **PASS.**
4. **The previous cohort Sunday is now observable.** 2026-12-13 = 13 278 / 6 635, i.e. **+68 cases
   and +37 deaths** — 15.5 % and 14.7 % of complete W50, both at or above the uniform 14.3 %. That
   vintage's cut mixture rested on the Sunday report existing with substantial content: it did.
   **PASS.**
5. **The implied-count completion rule was accurate.** That vintage predicted a completed W50 of
   **428.5 cases / 248.3 deaths**; the realised complete week is **438 / 251** — errors of **−2.2 %**
   and **−1.1 %**. **PASS**, and the rule is kept unchanged (now averaged over three weeks).
6. **The partial-window correction PASSED in sign and FAILED in magnitude — on both shares.** That
   vintage applied +0.0031 (`w_pm`) and −0.0052 (`w_cte`) at half strength. The realised W50
   corrections are **+0.0162** and **−0.0346**: same direction on both, five to seven times larger.
   **MIXED**, and the one place where the ex-post record changes the method rather than the inputs.
7. **The one-week burial-queue move did not persist, for the third week running.** The 2026-12-08
   vintage read −0.256 d, the 2026-12-15 vintage +0.271 d, this one **−0.194 d**. Nothing in those
   vintages predicted persistence, so this is not a scoring failure, but it is direct evidence that
   the measurement is volatile at the ±0.3 d scale and mean-reverting in sign.

**An eighth observation, which no vintage anticipated:** the processed numerical series **failed to
ingest the cut day's confirmed counts** (2026-12-19 blank), so `anchor_date` and the cut data day
diverged for the first time. The series has blanked rows before (2026-10-07, 2026-10-08) and neither
was ever filled, so this is a recurring, non-self-healing failure mode of the reference file.

### 8.2 What I changed as a result

- **The cut became a three-point mixture** (`cut0_minus1_prob = 0.10`), the only structural change.
  The alternative — switching the convention to cut 4, or ignoring the gap — would have been either
  a 0.038-point jump in the case headline on an ingestion artefact or a silent assumption that the
  repository's reference file is complete when it demonstrably is not.
- **The partial-window correction's shrink was raised 0.50 → 0.60** and its estimate changed from
  "the most recent complete week" to "the mean of the three observable complete weeks", because the
  sign test has now passed twice in three weeks while the magnitude test failed badly. Both
  concentrations were **held**, not tightened, for exactly that reason.
- **`H_cases` and `H_deaths` moved back towards >+4** (0.02 each), because the announced
  reconciliation has slipped for two weeks and lost its validation-meeting language, while `q` was
  held because the *stock* has not shrunk. Last week's `H` move is thus mostly unwound while last
  week's `q` move is kept — the two legs of that channel are being scored separately.
- **`regime_log_sd` widened a third notch** (0.160 → 0.165), on indicators that now disagree more
  sharply than ever.
- **`case_specimen_to_count_sdlog` was NOT widened again**, because the provincial substitute for
  the lost identity improved from 10 to 12 of 12 province-days.

### 8.3 Side by side

| | 2026-12-15 | **2026-12-22** | like-for-like at pure cut 5 |
|---|---|---|---|
| cases `unreported_this_week` | 0.902 (0.822–0.951) | **0.905** (0.821–0.957) | 0.907 → **0.906** |
| cases `still_+4` | 0.078 | **0.080** | 0.079 → **0.080** |
| deaths `unreported_this_week` | 0.623 (0.473–0.752) | **0.631** (0.473–0.768) | 0.635 → **0.634** |
| deaths `still_+4` | 0.088 | **0.092** | 0.089 → **0.092** |

**Architecture check.** Re-running this vintage's machine with the **entire** 2026-12-15 parameter
set (`ALL_as_prev`, §9) gives cases **0.902 / 0.078** and deaths **0.623 / 0.089** against that
vintage's published 0.902 / 0.078 and 0.623 / 0.088 — reproduction to 0.001, i.e. the model has not
changed, only its inputs. The check script asserts this to 0.004.

**Why the like-for-like headlines barely moved although six inputs did.** Cases: the tilt
(−0.006) is worth about −0.001, `w_pm` (−0.002) about −0.000, the regime (+0.006) about +0.001,
`H_cases` about +0.000 on the headline — they cancel almost exactly. Deaths: the queue (−0.194 d) is
worth about −0.006 and `w_cte` (−0.022) about +0.006, which also cancel; the regime adds +0.001.
**The published medians rose only because of the new cut-4 branch** (`cut0_two_point_as_prev` gives
0.901 / 0.623, within noise of last week's published values).

---

## 9. Sensitivity (`…_sensitivity.json`, 58 scenarios, 120 000 draws each)

Selected rows (`unreported_this_week` / `still_+4` medians):

| scenario | cases | deaths |
|---|---|---|
| **base** | **0.905 / 0.081** | **0.632 / 0.093** |
| `cut0_5_pure` (comparable with every earlier vintage) | 0.906 / 0.081 | 0.634 / 0.093 |
| `cut0_4_pure` (the processed-series reading) | 0.943 / 0.085 | 0.718 / 0.094 |
| `cut0_6_pure` (the data-day reading) | 0.862 / 0.077 | 0.547 / 0.092 |
| `cut0_two_point_as_prev` (last vintage's cut mixture) | 0.901 / 0.080 | 0.623 / 0.092 |
| `no_batch` (`q` = 0) | 0.884 / 0.058 | 0.519 / 0.018 |
| `big_batch` (`q` = 0.300 / 0.400) | 0.920 / 0.095 | 0.716 / 0.148 |
| `q_deaths_at_who_upper_anchor` (0.370) | — | 0.701 / 0.138 |
| `q_deaths_at_unattributed_ituri_share` (493/6 800) | — | 0.554 / 0.042 |
| `q_cases_at_who_upper_anchor` (0.324) | 0.922 / 0.098 | — |
| `fast_cases` / `slow_cases` (±25 % on the onset→specimen median) | 0.881 / 0.924 | — |
| `slow_aggregation` ([0.80, 2.40] d) | 0.918 / 0.083 | — |
| `death_pm_queue_ituri_only` (−0.078 d) | — | 0.636 / 0.093 |
| `death_pm_queue_two_province_strict` (−0.244 d) | — | 0.630 / 0.092 |
| `death_pm_queue_excl_deepest_row` (−0.286 d) | — | 0.629 / 0.092 |
| `death_pm_queue_unchanged_from_prev` (±0.000 d) | — | 0.638 / 0.094 |
| `w_pm_at_cohort_raw` (0.359) / `w_pm_at_complete_prev_week` (0.343) | 0.905 / 0.903 | — |
| `w_cte_at_cohort_raw` (0.380) / `w_cte_at_who_six_in_ten` (0.400) | — | 0.632 / 0.625 |
| `composition_full_correction` / `composition_no_correction` | 0.906 / 0.905 | 0.635 / 0.632 |
| `regime_at_zero` | 0.901 / 0.079 | 0.628 / 0.092 |
| `flat_growth` | 0.906 / 0.081 | 0.634 / 0.093 |
| `tilt_mean_of_four_readings` (−0.0115/day) | 0.904 / 0.080 | 0.630 / 0.093 |
| `tilt_intraweek_reported_cases` (+0.0429/day, a report-date slope) | 0.913 / 0.081 | 0.651 / 0.093 |
| `H_as_prev` | 0.905 / 0.077 | 0.632 / 0.088 |
| `ebengo_shape` (this outbreak's own onset→report gamma) | **0.953 / 0.027** | — |
| `ALL_as_prev` (architecture check) | 0.902 / 0.078 | 0.623 / 0.089 |

**What the scenario set says.** The case headline is robust: every scenario except the cut
convention and `ebengo_shape` keeps it inside 0.881–0.924. The death headline spans 0.519–0.718,
and almost all of that range is the **cut convention** and the **batch channel** — the two
quantities this repository measures least well. The composition and queue readings, which moved a
lot in absolute terms, move the headline by less than 0.01 between their extreme defensible values.
The `still_+4` values are batch-dominated: 0.018 with no batch channel against 0.148 with a large
one.

---

## 10. Self-check

`reasoning/code/2026-12-22_future-underreporting-full_check.py` — **2 027 assertions, 0 failures.**

- **Frame re-derived independently** of the frame builder, straight from
  `DRC_numerical_data_daily.csv` and the summary JSONs: `current_week_ending` 2026-12-20 (a Sunday,
  ISO week 51), cohort Monday 2026-12-14, `anchor_date` 2026-12-18 at 13 566 / 6 800, the anchor is
  the cohort **Friday**, the series' last row is 2026-12-19 with blank counts, and the full set of
  blank-count rows is exactly {2026-10-07, 2026-10-08, 2026-12-19}.
- **Series integrity:** monotone in both metrics on all 211 DRC rows; no row carries one metric
  only; no data day quoted by the 2026-12-15 vintage has been restated; the 2026-10-30 death cell
  still reads 5 058.
- **The cut:** the cut data day's SitRep was published on or before `current_week_ending`; it is in
  the narrative and NOT in the series; the corpus boundary equals the week end; the data-day row is
  not observed; the three offsets are exactly 4, 5 and 6; the realised mixture weights are 0.0997
  and 0.1506 against targets 0.10 and 0.15; and both the pure cut-5 and pure cut-4 headlines sit
  above their own structural floors (0.1407 and 0.2822).
- **Identities:** INSP's stated cumulative reconciles to the series with a gap of zero on all five
  cohort series days; the stated day total equals the series increment on all five; the cut day's
  narrative cumulative equals anchor + day; the community/CTE split closes 6/6; the only
  narrative-vs-series day-total mismatch anywhere in the two weeks is 2026-12-13 (67 stated against
  68 in the series, and 36 against 37).
- **CSV:** header matches the specification exactly; 18 data rows; all 18 metric × quantity ×
  horizon combinations present exactly once; every value matches `\d\.\d{3}` and lies in [0, 1];
  the 19 quantile columns are ascending in every row; `still_unreported` is non-increasing in k and
  ≤ `unreported_this_week` **at every one of the 19 quantile levels**; the median coherence residual
  is −0.015 (cases) and −0.029 (deaths), well inside the tolerance that quantile non-additivity
  requires.
- **Per-draw coherence** re-verified on 40 000 fresh draws at a different seed: the identity
  `unreported = Σ late + still_+4` holds to 1e-9 on every draw, `still` is non-increasing on every
  draw, and the re-run headline is within 0.01 of the published median.
- **Numerics:** the NumPy replacements for the SciPy functions reproduce closed forms —
  `ncdf(0) = 0.5`, `ncdf(1.96) = 0.975`, `ncdf(−3) = 0.001349898`, `P(1, x) = 1 − e^{−x}` and
  `P(2, x) = 1 − (1+x)e^{−x}` — to 1e-10.
- **Hand-check:** all thirty `p_k` reproduced by log-linear interpolation within 0.0087.
- **Architecture:** `ALL_as_prev` reproduces the 2026-12-15 published medians to 0.001.
- **Provenance:** all **55** quoted INSP fragments were found verbatim in the in-repo corpus.

---

## 11. Main uncertainties, ranked

1. **The cut convention, now three-way.** It is worth 0.08 on the case headline (0.862 at cut 6 to
   0.943 at cut 4) and 0.17 on deaths (0.547 to 0.718) — far more than any epidemiological
   parameter. It is a question about what "reported by `current_week_ending`" means, made worse this
   week by a reference file that stopped one day short of its own narrative.
2. **No reporting triangle, and no way to score horizon 0.** The delay distribution is constructed
   from component anchors measured on May onsets, not fitted to this outbreak's December triangle.
3. **The batch channel.** `q` and `H` are the single largest driver of `still_+4` (0.018 to 0.148
   across the scenario set) and the least well measured quantity here. INSP has announced a
   reconciliation for fourteen days and delivered nothing; the one previous exercise was published
   and withdrawn within a day.
4. **Whether the mid-week strike suppressed occurrences or only their reporting.** Contact
   follow-up, alert investigation and infection-prevention activity were all depressed 14–17
   December and recovered after. If what was missed is mostly *reporting*, the cohort's backfill is
   larger than modelled; if it is mostly *ascertainment that will never happen*, it belongs to the
   under-reporting task instead. Nothing in the repository separates the two.
5. **Burial-queue volatility.** Three consecutive weekly moves of −0.256, +0.271 and −0.194 d, with
   the three defensible readings of this week spanning −0.078 to −0.286 d. The level is tracked, but
   the tracking is noisy, which is why the half-width stays at 2.00 d.
6. **Never-reported versus very-late in Tshopo and Haut-Uélé.** Bodies buried without safe and
   dignified burial on two cohort days, and refusals of post-mortem swabs, are partly a
   never-reported phenomenon. `q_deaths` was held rather than raised because of it.
7. **A lost observable, two weeks running.** The national laboratory identity cannot be evaluated,
   so `case_specimen_to_count_median` rests on a weaker aggregation check than in any vintage before
   2026-12-15.
8. **Composition volatility.** `w_cte` has moved +0.024 then −0.022 in two weeks; the partial-window
   correction that is supposed to tame the six-day window is right in sign but out by a factor of
   five to seven in magnitude.
9. **An external picture assembled from undated copy.** Four different national totals circulated in
   the cohort week from four originators, two of them undated. The repository series agrees with the
   INSP-dated figures and with ECDC's 15 December reading exactly, but anyone cross-checking this
   nowcast against news copy will find gaps of 200+ cases that are pure as-of-date artefacts.
