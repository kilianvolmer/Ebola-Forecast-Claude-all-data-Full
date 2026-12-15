# 2026 Bundibugyo virus disease, DR Congo — combined five-deliverable forecast
### forecast_date 2026-12-15 · information cutoff 2026-12-15T01:07Z · anchor 2026-12-12

The five deliverables are produced in **one pass on one shared frame**. The Numbers
distribution and the turning-point probabilities are read off the **same 400 000 simulated
paths**; the underreporting nowcast and the late-reporting backfill are the two halves of one
partition of the missing reports and are computed in one script from one posterior; the
spillover table is scaled by the same anchor-week incidence and allocated by the **same
measured province split** that sets the death:case ratio in the Numbers.

---

## 0. The frame (derived once, reused everywhere)

Produced by `reasoning/code/2026-12-15_all-forecast-full_frame.py` → `_frame.json`.

| item | value | how |
|---|---|---|
| `forecast_date` | **2026-12-15** | pipeline runtime contract |
| information cutoff | **2026-12-15T01:07Z** | shared issue time; nothing published later is used |
| `anchor_date` | **2026-12-12** | latest date ≤ cutoff on which `data/processed/DRC_numerical_data_daily.csv` reports either cumulative confirmed cases or deaths |
| anchor, cases | **13 210** | `national_cumulative_confirmed_cases` on 2026-12-12 |
| anchor, deaths | **6 598** | `national_cumulative_confirmed_deaths` on 2026-12-12 |
| horizons `+1..+4` | **2026-12-20, 2026-12-27, 2027-01-03, 2027-01-10** | the first four Sundays strictly after 2026-12-15 (a Tuesday) |
| `days_from_anchor` | **8, 15, 22, 29** | 2026-12-12 → each horizon |
| window lengths | **8, 7, 7, 7** days | the anchor is a **Saturday**, so the `+1` bridging interval is eight days |
| day-of-week exposures | cases **7.997, 7.001, 7.001, 7.001**; deaths **8.004, 7.002, 7.002, 7.002** | day-of-week factors shrunk 70 % toward 1 |
| `current_week_ending` | **2026-12-13** | latest Sunday ≤ `forecast_date`; cohort week 2026-12-07 … 2026-12-13 |
| `horizon_week_ending` | = `horizon_date` at the same `+k` | by construction |
| country | **DRC** only | other countries enter only through 3.3 |

Neighbour set (3.3): **Angola, Burundi, Central African Republic, Republic of the Congo,
Rwanda, South Sudan, Tanzania, Uganda, Zambia** — DRC's nine land-border neighbours, plus the
`ANY_NEIGHBOUR` aggregate. DRC is never a neighbour row. Kenya and Nigeria (importations;
Nigeria declared Ebola-free on 2026-12-07) and Germany, Czechia, France, the United Kingdom,
the Netherlands and Switzerland (medical evacuations and one travel-associated case) share no
land border with DRC and are not neighbours.

Intervals everywhere: median plus the central 10 %…90 % intervals, `loX`/`hiX` = the
(50 − X/2)th / (50 + X/2)th percentiles, ascending.

### 0.1 The anchor is a Saturday and the cohort week ends one day after it

The series ends at **2026-12-12** (Saturday), which is the genuine edge of the in-repo record:
the INSP extraction metadata (`DRC_numerical_data_daily_metadata.json`) records SitRep N°212
for reporting day 2026-12-12 as the latest fetched, and the in-repo INSP summaries quote INSP
"for 12 December 2026" throughout. Three consequences are carried openly:

1. **`+1` is an 8-day window** (2026-12-13 → 2026-12-20 inclusive), so its `new` medians are
   ~8/7 of a weekly rate. Every weekly-equivalent reading below divides by the window's
   day-of-week exposure (7.997 for cases, 8.004 for deaths), not by 7.
2. **The trend windows end on Saturdays**, so the weekly table in §3.1 is Saturday-aligned and
   is directly comparable with the previous round's (whose anchor was also a Saturday).
3. **The late-reporting cohort week (2026-12-07 … 2026-12-13) extends one day past the
   anchor.** 3.5 reports *fractions of a cohort*, derived from the delay model and the
   within-week onset geometry, never from an observed count for that week, so the missing day
   does not bias them; restated in §8.

---

## 1. Sources

### 1.1 Current-outbreak counts — in-repo only

* `data/processed/DRC_numerical_data_daily.csv` — **the reference for every count in this
  forecast**. Last row 2026-12-12: **13 210 confirmed cases, 6 598 confirmed deaths**, 3 721
  recovered, 1 082 suspected cases in isolation. The series is unrevised at the previous
  round's anchor (2026-12-05 is still 12 758 / 6 332), so no restatement has to be absorbed.
* `data/processed/uganda/numerical_data_uganda_cases.csv` — Uganda's May–July 2026 cases in
  this outbreak: cumulative 20 confirmed, **last new case 2026-06-21**, dashboard as of
  2026-07-28. This fixes the spillover base rate.
* `data/processed/uganda/numerical_data_uganda_numerical_values.csv` — Uganda's 2026-07-21/28
  snapshot: 20 cases, **15 imported / 5 local**, 2 deaths, 831 contacts listed, 2 105 inbound
  and 1 714 outbound travellers, 5 465 travellers screened. The 15:5 split calibrates
  `P_onward` for Uganda.
* `data/spread-summaries/spread_summary.json` — the active / silent / ended register of 98
  locations (**58 active** at the cutoff, against 59 last round; entries run to data of
  2026-12-12), which gives the border geography of §3.3 and §6.2.
* `data/context-summaries/context_summary.json`, `data/npi-summaries/npi_summary.json`,
  `data/pharma-summaries/pharma_summary.json` — the daily INSP record quoted throughout §3–§8
  (laboratory throughput and positivity by province, burial and swabbing completion, contact
  follow-up, community-death split, bed occupancy, strikes, access, vaccination coverage).
  In-repo INSP reports run through **data of 2026-12-12**.
* `data/web_research/{acceptance,effectiveness,other_findings,flexible}_summary.json` — the
  screened public record, each item carrying its outlet, URL and publication date.
* `data/raw/bdbv2026_mobility_data/` with `data/processed/README_bdbv2026_mobility_data.md` —
  the only **measured** cross-border volumes in the repository: DRC→Uganda point-of-entry
  passengers, 7 health zones, ≈ **30 500 per week** (Kamango/Busunga 9 158, Mutwanga/Mpondwe
  7 326, Mahagi/Goli 4 150, Aru/Vurra 3 964, Ariwara/Odramacaku 3 137, Boga/Ntoroko 1 846,
  Binza/Busanza 919; Ituri 13 097, North Kivu 17 403). Retrieved 2026-05-18; unchanged.
* `reasoning/2026-12-08_all-forecast-full.md` and `forecasts/all/*/2026-12-08_full.csv` — the
  previous round, treated as a prior to be **scored**, not copied (§2).

### 1.2 Method, parameter and context inputs from the web (cited; arithmetic in `_externals.py`)

| input | used for | source, date |
|---|---|---|
| **ECDC CDTR event register, update of 2026-12-10 (data to 2026-12-08)**: DRC 12 956 confirmed / 6 445 deaths; province table **Ituri 8 491/4 032, Nord-Kivu 3 716/2 116, Haut-Uélé 601/252, Tshopo 120/38, Bas-Uélé 13/4, Nord-Ubangi 10/1, Sud-Ubangi 2/1, Sud-Kivu 3/1**; 69 of 178 health zones affected; 1 073 hospitalised; 3 658 recovered; 81.6 % of identified contacts under follow-up. Retrieved 2026-12-15 | the **province incidence split** (§3.3, §6.2) and the **province-mix death:case ratio** that sets `rho_bar` (§4.4) | https://www.ecdc.europa.eu/en/public-health-events/2026-eip-00026/2026-12-10 |
| ECDC same register, updates of **2026-12-03** (data to 2026-12-01: 12 484/6 162; Ituri 8 320/3 932, Nord-Kivu 3 431/1 941) and **2026-11-26** (data to 2026-11-24: 12 021/5 904) | the previous ECDC week's province shares; the staleness check on epiforecasts | https://www.ecdc.europa.eu/en/public-health-events/2026-eip-00026 and its dated sub-pages |
| ECDC: "given the gaps in epidemiological information and limited follow-up of contacts, it is likely that the outbreak in DRC is **larger than currently reported**"; "Data reported by DRC on confirmed cases and deaths are **under continuous review and harmonisation**" | the retrospective-reconciliation term (§4.5) and a qualitative check on §7 | same page, 2026-12-10 |
| ECDC, outside DRC: Uganda 20 cases, Kenya 9 (2 deaths, 7 recovered by 2026-11-11), Nigeria 1 (evacuated to Switzerland; **Nigeria declared Ebola-free 2026-12-07**); secondary transmission in Uganda and Kenya only | spillover base rate and `P_onward` (§6.1, §6.3) | same page, 2026-12-10 |
| **WHO press conference, 2026-12-08** — Catherine Smallwood, WHO Ebola incident manager: clashes on the Bunia road made medical officials flee and **blocked medical supplies for two weeks**, cutting off **seven health zones**; violence **completely shut 18 health facilities in the Nizi area** and displaced **~80 % of the local population**; **"Over 1 000 contacts were lost to follow-up. The lab received no samples to test, and the safe and dignified burials that were happening in all deaths in the community stopped"**; **"What we expect to see is a surge in these areas that had previously come under control, and that's because of this armed conflict."** WHO chief Tedros, 2026-12-07: armed conflict is making containment "nearly impossible". Two workers for a WHO contractor transporting Ebola supplies killed on 2026-12-05 | `RESURGENCE_EFFECT`, `DISRUPT`, the Ituri under-ascertainment multiplier (§6.2), `q_c` (§7.1) and the case delay mixture (§8.1) | https://www.aljazeera.com/news/2026/12/8/ebola-outbreak-set-to-worsen-in-drc-amid-ongoing-clashes-who-warns ; Reuters via https://www.timeslive.co.za/news/africa/2026-12-08-who-warns-of-ebola-flare-up-in-parts-of-eastern-drc-after-fighting/ |
| **DRC situation report of 2026-12-09, reported 2026-12-10**: 12 888 confirmed cases and 6 416 deaths as of Monday 2026-12-07, CFR 49.8 %; **48 new infections on 2026-12-07, of which 36 in North Kivu and 21 in Beni alone**; two Beni treatment centres overstretched with a third centre, a transit centre and a training centre under construction, expected to add space "within about two weeks"; UNICEF: ~3 800 children infected, ~2 300 deaths under 18, CFR 71 % under-5 against 45 % among adults; **Tumaini vaccine trial at Bunia had enrolled >300 volunteers as of 2026-12-02 with an interim efficacy analysis planned for Q1 2027** | corroborates the in-repo series and the North Kivu concentration; fixes the pharmaceutical effect at zero inside the window (§4.6) | China Daily HK, 2026-12-10, https://www.chinadailyhk.com/hk/article/644037 |
| epiforecasts **BVDOutbreakSize** posterior, **data as of 2026-11-24**, page last updated **2026-11-27** — i.e. **still not refreshed**, 18 days stale at this anchor; latest R 0.92–1.05 (30 % CrI), 0.72–1.36 (90 %); growth rate −0.006…+0.003/day (30 %); cumulative infections 17 228–36 013 (90 %) against 12 021 confirmed; CFR 0.49–0.55 (30 %) | external growth anchor at reduced weight (§4.1), underreporting box (§7.2), benchmark (§4.9) | https://epiforecasts.io/BVDOutbreakSize/stable/estimates/summary |
| **Imperial College London / INRB** modelled Rt 1.25 (1.09–1.42), ascertainment 46 % (45–48 %), data as of 2026-11-08 | underreporting likelihood (§7.2), weight cut for age | WHO Member State briefing deck, 2026-11-11, https://apps.who.int/gb/MSPI/pdf_files/2026/11/Item1_11-11.pdf |
| gamma generation time **mean 15.3 d, SD 9.3** | the Rt proxy and R-based benchmarks | New Microbes and New Infections, 2026-06-12; INRB/INSP zone-invasion model, 2026-07-13 |
| **phylodynamic R**: P1 1.94, P2 1.27, P3 (15 Jun – 27 Sep) 0.86 (0.73–0.99), 0.70 after 1 Aug | independent benchmark | Virological.org, INRB Kinshasa-led consortium, posted 2026-10-25 (838 genomes to 2026-10-05) |
| **EClinicalMedicine** meta-analysed historical BDBV CFR **32.8 % (95 % CI 25.8–40.2)** | `CFR_true` prior (§7.2) | EClinicalMedicine, 2026-09-03 |
| BMC Infect Dis scoping review: historical BDBV CFR **25–51 %**; **no licensed vaccine or therapeutic for BDBV** | `CFR_true` prior; pharmaceutical effect = 0 (§4.6) | BMC Infectious Diseases, 2026-07-09; US CDC MMWR, 2026-06-11 (25–50 %) |
| modelled **IFR 0.46**, R0 2.63 | upper end of `CFR_true`; context | medRxiv 10.64898/2026.09.29.26364338, posted 2026-10-05 |
| WHO "true scale **two to four times** official figures"; Africa CDC "only **30 to 40 percent** of cases detected"; AP "confirmed cases are only about **a third**" | direct likelihoods on the case reporting rate (§7.2) | STAT/AP 2026-07-22; AP 2026-08-21 and 2026-09-02; restated by Reuters via Daily Maverick 2026-11-29 |
| Africa CDC, November 2026 (Director-General Jean Kaseya): **more than 80 % of new cases arise outside contact lists**; **more than 65 % of deaths occur in the community outside health centres** | the "fast" share of the case delay mixture (§8.1) and a qualitative check on §7.1 | Al Jazeera 2026-11-15, https://www.aljazeera.com/news/2026/11/15/africa-cdc-says-ebola-outbreak-in-dr-congo-still-not-under-control ; Reuters via The Business Standard 2026-11-23 |
| **Reuters satellite-cemetery excess-mortality analysis**: Bunia excess deaths >1 000 in early November against an official Bunia Ebola toll of **707** | a soft one-sided floor on the **death** reporting rate (§7.1) | Reuters via The Business Standard 2026-11-23; via Daily Maverick 2026-11-29 |
| US CDC CFA scenario assessment: **Scenario C most likely, moderate confidence**, five indicators consistent only with C, one only with B, two with both; indicators as of 2026-10-30, page published/updated 2026-11-02 and unchanged at this cutoff; projection window **through January 2027** | sanity check on the central trend and on `CONTROL_EFFECT` / `RESURGENCE_EFFECT` (§4.6) | https://www.cdc.gov/cfa-qualitative-assessments/php/data-research/eboladrc2026-scenarioassessment.html |
| **Third IHR Emergency Committee**, meeting 2026-11-17, PHEIC maintained 2026-11-18, Temporary Recommendations dated 2026-11-25: **all nine DRC land-border neighbours in group 3, risk "High"** | the regional risk posture (§6), `entry_restriction` | WHO Temporary Recommendations PDF 2026-11-25; WHO news release 2026-11-27 |
| Gavi advance purchase commitment with the Serum Institute of India for 1.5 m doses of the ChAdOx1 BDBV candidate, conditional on trial success; Uganda's Moderna mRNA BDBV Phase 1 trial opened 2026-11-27 | pharmaceutical effect assessed and set to **zero** (§4.6) | Al Jazeera with AFP 2026-11-28; AFP via Free Malaysia Today 2026-12-01 |
| UNHCR DRC refugee dashboard, October 2026: 1 320 375 Congolese refugees and asylum-seekers in the region (Uganda 658 984, Burundi 148 489, Rwanda 45 432, Zambia 42 667) | `movement` weights (§6.2) | UNHCR via ReliefWeb, posted 2026-11-30 |

Searches run at the cutoff found **no confirmed BDBV case in any DRC land-border neighbour**
since Uganda's last case of 2026-06-21. ECDC's register, re-read on 2026-12-10, lists only
Uganda (over, 20 cases), Kenya (9, last case 2026-10-20) and Nigeria (1, declared Ebola-free
2026-12-07) outside DRC, plus medical evacuations to the EU/EEA and Switzerland.

**The external province tables are only ever used as shares.** `_externals.py` asserts that
each ECDC snapshot's national totals equal the in-repo series on the same date — 12 021 / 5 904
at 2026-11-24, 12 484 / 6 162 at 2026-12-01 and **12 956 / 6 445 at 2026-12-08** (all three
assertions pass, and the eight 2026-12-08 province rows sum exactly to the national totals) —
so no current-outbreak *level* is taken from the web; only the decomposition of a level the
repository already carries.

### 1.3 Safety boundary

Everything used here is population-level: reported counts, aggregate laboratory throughput and
positivity, burial and contact-follow-up completion rates, bed occupancy, cumulative numbers of
persons vaccinated, published epidemiological parameters (CFR, IFR, generation time, R),
reporting-delay structure, mobility and refugee volumes, and public response / access /
security context. No laboratory method, sampling or handling procedure, diagnostic protocol,
clinical management, dose or regimen, or experimental design is used, summarised or stored, and
none is needed for any quantity in the five CSVs. Where an in-repo summary or a web source
mixes operational detail with a population-level finding, only the finding is used — for
example the vaccination and trial lines are used only for the population-level statements that
a given cumulative number of people has been vaccinated in a province and that a trial has
enrolled a given number of volunteers with an interim analysis planned for Q1 2027; their
product, schedule, handling and protocol content is not read, summarised or stored. Items whose
substance is operational biology are skipped entirely rather than partially read.

### 1.4 Code (all under `reasoning/code/`, prefix `2026-12-15_all-forecast-full_`)

| script | output | what it does |
|---|---|---|
| `_frame.py` | `_frame.json` | the shared frame; day-of-week factors; weekly windows; NB log-linear fits over seven look-back windows and the BMA; log-slopes; realised log sd; death:case ratios; recent increments and the isolation census |
| `_lagscan.py` | (stdout) | the death:case lag scan that justifies the contemporaneous ratio formulation (§4.4) |
| `_externals.py` | `_externals.json` | all web-derived arithmetic plus the in-repo laboratory line: the ECDC province increments and shares, the INSP province positives for the anchor week, the blended province split, the province death:case ratios, the mix-implied ratio and its one-week drift, the epiforecasts read-outs and the spillover base rate |
| `_score_prior.py` | (stdout) | scores every previous round's `new` rows against the series as it now stands; the calibration regression |
| `_model.py` | `forecasts/all/numbers/…`, `forecasts/all/turning_points/…`, `_sim.json` | **3.1 and 3.2 from one 400 000-path simulation** |
| `_sensitivity.py` | `_sensitivity.json` | 43 one-at-a-time variants of the named judgment calls, plus independent benchmarks for the `+4` week |
| `_bands.py` | (stdout) | the turning-point bands expressed as net level changes; Rt proxies; the interval-width table |
| `_spread.py` | `forecasts/all/spread/…`, `_spread.json` | **3.3** |
| `_underreporting.py` | `forecasts/all/underreporting/…`, `forecasts/all/future_underreporting/…`, `_underreporting.json` | **3.4 and 3.5**, and the bridge between them |
| `_validate.py` | `_validate.json` | the self-check, run on the written CSVs |

Run with `/usr/local/bin/python3.13` (numpy 2.5.3; scipy is not installed and is not used).
Seeds: **20261215** everywhere; `N_PATHS = 400 000` for 3.1/3.2 (120 000 for the sensitivity
variants), 600 000 for 3.3, 400 000 posterior draws for 3.4 and 60 000 delay scenarios for 3.5.

---

## 2. Scoring the previous rounds, and what changed as a result

### 2.1 The score (`_score_prior.py`)

Every `type = new` row of the rounds 2026-09-29 … 2026-12-08 is compared with the series as it
now stands. `+1` rows are the anchor→horizon bridging interval, `+k ≥ 2` the 7 days ending
`horizon_date`; partial windows are scaled by their elapsed **day-of-week exposure** share and
scored only at ≥ 0.80 elapsed.

```
all 84      mean percentile 64.6   median 70.0   90% coverage 0.940   median obs/median 1.108
  cases 42  mean 62.2   coverage 1.000   median ratio 1.093
  deaths 42 mean 67.0   coverage 0.881   median ratio 1.110
  +1  24    mean 66.3   cov 0.917   ratio 1.063
  +2  22    mean 63.2   cov 0.955   ratio 1.105
  +3  20    mean 64.9   cov 0.950   ratio 1.140
  +4  18    mean 63.6   cov 0.944   ratio 1.156
```

Round by round (mean percentile / 90 % coverage / median obs ÷ median):

| round | n | mean pct | cov90 | median ratio |
|---|---|---|---|---|
| 2026-09-29 | 8 | 90.0 | 0.88 | 1.348 |
| 2026-10-06 | 16 | 81.7 | 0.94 | 1.272 |
| 2026-10-13 | 8 | 78.4 | 0.88 | 1.164 |
| 2026-10-20 | 8 | 59.0 | 0.88 | 1.063 |
| 2026-10-27 | 8 | 25.6 | 1.00 | 0.851 |
| 2026-11-03 | 8 | 23.6 | 1.00 | 0.892 |
| 2026-11-10 | 8 | 69.8 | 1.00 | 1.132 |
| 2026-11-17 | 8 | 66.1 | 1.00 | 1.093 |
| 2026-11-24 | 6 | 73.4 | 1.00 | 1.110 |
| 2026-12-01 | 4 | 63.4 | 0.75 | 1.054 |
| **2026-12-08** | **2** | **61.4** | **1.00** | **1.041** |

**The previous round (2026-12-08) in detail.** Its `+1` window was 2026-12-06 → 2026-12-13
(8 days, because its anchor was Saturday 2026-12-05). The series now covers **seven of those
eight days** (2026-12-06 … 2026-12-12), an exposure share of 0.875, so the comparison is made
on the elapsed part:

| metric | published median (8 d) | observed 7 d | scaled to 8 d | ratio | percentile |
|---|---|---|---|---|---|
| cases | **502** | **452** | 516.3 | **1.029** | **59.6** |
| deaths | **292** | **266** | 304.1 | **1.041** | **63.1** |

**Both metrics landed just above the median and well inside the 50 % interval.** The published
`+1` cumulative medians were 13 260 cases and 6 624 deaths at 2026-12-13; the series stands at
13 210 / 6 598 at 2026-12-12 with one day to go, and at the week's realised pace (≈ 52–55
cases, ≈ 23–30 deaths a day) that is on track for ≈ 13 265 / 6 625.

**The deaths repair held.** The 2026-12-08 round rebuilt `rho_bar` from a 13-week EWMA alone
into a three-estimator blend after four consecutive rounds of under-forecast deaths. Its
deaths intercept in the calibration regression is **+0.019**, against +0.121, +0.112, +0.070
and +0.096 in the four rounds before it. The realised death:case ratio over the scored window
was 266 ÷ 452 = **0.588** against the 292 ÷ 502 = **0.582** the round implied — a **+1.0 %**
ratio miss, against **+22.7 %** a round earlier. **The structural change is validated and is
kept.**

Scoring the other four deliverables of 2026-12-08:

* **Turning points.** Its `+1` call for cases was `continued_trend` 0.72 with the band running
  −13.2 % … +12.8 % of `W_now` = 452.2/wk. The realised weekly-equivalent rate over the
  elapsed part of that window was 452 ÷ 7 × 8 ÷ 7.993 × 7 = **452.4/wk**, i.e. r = +0.000 —
  **inside `continued_trend`**, the modal call. For deaths the band ran −17.5 % … +6.4 % of
  `W_now` = 272.3/wk; the realised rate was 266 ÷ 7 × 8 ÷ 7.997 × 7 = **266.1/wk**, r = −0.023
  — again **inside `continued_trend`**. Both modal calls were right.
* **Spillover.** It put `ANY_NEIGHBOUR` imported at **0.039** by 2026-12-13. **No land-border
  neighbour reported a confirmed case**, so the low call was right; the week adds one more
  event-free week to the base rate.
* **Underreporting.** Not directly resolvable (no serological or capture–recapture study
  exists). The one indirect check available moved **against** last round's direction: the
  community share of reported deaths fell 0.632 → 0.590 while the operational record shows
  community-death ascertainment getting *worse*, not better (§7.1). That is why the death
  reporting rate comes down this round rather than continuing to rise.
* **Late reporting.** Also not directly resolvable at this cutoff — the cohort week
  2026-11-30 … 2026-12-06 would need a later revision of that week's counts to score, and the
  series is unrevised. What *is* checkable is the sign: the previous round read the case dip
  of its anchor week (497 → 440) as real rather than as a pending-confirmation backlog, and
  **the following week came in at 452, not at a catch-up spike**, which is consistent with
  that reading.

### 2.2 The calibration regression

Regressing `log(observed ÷ published median)` on weeks from the round's anchor to the window
centre, with round fixed effects:

| metric | pooled b (/wk) | post-block (rounds ≥ 2026-10-27) |
|---|---|---|
| cases | **+0.0040** | **−0.0143** (19 windows) |
| deaths | **+0.0384** | **+0.0282** |

Round intercepts, **cases**: +0.298, +0.210, +0.139, −0.037, −0.129, −0.109, +0.071, +0.036,
+0.061, −0.018, **+0.026**; **deaths**: +0.253, +0.128, +0.108, +0.047, −0.217, −0.220,
+0.075, +0.049, +0.095, +0.112, **+0.019**.

* **Cases.** The intercepts have no stable sign, the newest is +0.026, and the pooled and
  post-block slopes straddle zero (+0.0040 and −0.0143). **`CALIB_GROWTH_SHIFT_WK = 0.0`
  again**; the sensitivity table prices the two candidate shifts at **−4.9 %** and **+1.8 %**
  on the `+4` median — small, and of opposite sign.
* **Deaths.** The post-block slope is still +0.028/wk, but it is now carried entirely by the
  pre-repair rounds: the only round fitted after the `rho_bar` rebuild scores +0.019. No
  deaths calibration shift is applied.
* **Coverage.** The one genuinely sub-nominal statistic is the **deaths 90 % coverage of
  0.881**. That is the reason `RHO_BAR_SD` is set *above* its computed value this round
  (§4.4), and it is the only place where a calibration finding changes a parameter.

### 2.3 Eight changes carried into this round

1. **The province split is measured from three estimators, not two**, and the in-repo INSP
   laboratory line is now one of them (§3.3): it is the only estimator that covers the whole
   anchor week.
2. **`rho_bar`'s structure is kept** (0.45 realised-4wk / 0.40 province-mix / 0.15 EWMA) —
   validated in §2.1 — but every input is refreshed: **0.5616 / 0.5827 / 0.5327 → 0.5655**.
3. **`RHO_BAR_SD` is derived, then widened for coverage**: computed 0.0448 = √(estimator
   spread² + implied weekly dispersion²); **used 0.055**, because deaths coverage is 0.881.
4. **The ratio drift damping is cut 0.40 → 0.30**, because the raw one-week province-mix shift
   nearly doubled (+2.05 %/wk against +1.11 %/wk) and part of it is Ituri's case-finding being
   cut off rather than a true epidemiological mix shift.
5. **The named effects tilt UP**, where last round they tilted down: `P_CONTROL` 0.50 → **0.40**
   and `P_RESURGENCE` 0.44 → **0.55**, on WHO's explicit statement that it expects a surge in
   the previously controlled Ituri areas and on North Kivu's bed saturation (§3.4).
6. **`DISRUPT` is raised** (0.57 → **0.62**, central loss 4.5 % → **5.5 %**) and **`P_BACKLOG`
   with it** (0.17 → **0.22**), because the cut-off is dated, quantified and described as
   having lasted "two weeks", i.e. plausibly ending inside the window.
7. **A named end-of-year notification term is added** (`P_HOLIDAY` 0.30, 3 ± 2 % loss in the
   windows containing 25 December and 1 January, 60 % catch-up). New this round and specific
   to this window; no in-repo precedent exists, so it is small and is flagged as judged.
8. **`P_HARMON_STEP` 0.07 → 0.09** on a new dated in-repo statement: INSP reports on 10, 11 and
   12 December that the harmonisation and reconciliation of the data between the data-management
   pillar and the provinces of Ituri and Tshopo is under way with a validation meeting pending,
   and that **493 deaths remain unattributed to any health zone in Ituri**.

---

## 3. Current state — the read that drives everything

### 3.1 Seven-day windows ending **Saturday** (identical to the forecast windows)

| week ending | confirmed cases | confirmed deaths | deaths ÷ cases |
|---|---|---|---|
| 2026-09-19 | 472 | 224 | 0.475 |
| 2026-09-26 | 395 | 202 | 0.511 |
| 2026-10-03 | 477 | 213 | 0.447 |
| 2026-10-10 | 434 | 222 | 0.511 |
| 2026-10-17 | 477 | 225 | 0.472 |
| 2026-10-24 | 509 | 280 | 0.550 |
| 2026-10-31 | 503 | 262 | 0.521 |
| 2026-11-07 | 453 | 220 | 0.486 |
| 2026-11-14 | 456 | 245 | 0.537 |
| 2026-11-21 | 445 | 242 | 0.544 |
| 2026-11-28 | 497 | 246 | 0.495 |
| 2026-12-05 | 440 | 276 | 0.627 |
| **2026-12-12** | **452** | **266** | **0.589** |

Log-slopes of the weekly counts (`_frame.json → slopes`):

| window | cases | deaths |
|---|---|---|
| 3 weeks | **−4.63 %/wk** | **+3.99 %/wk** |
| 4 weeks | −0.75 | +4.07 |
| 5 weeks | −0.29 | +3.00 |
| 6 weeks | −0.02 | +3.85 |
| 8 weeks | −1.47 | +0.27 |
| 10 weeks | −0.41 | +1.39 |
| 13 weeks | +0.17 | +1.86 |

Day-of-week-neutral rates at the anchor: cases **64.56/day** over 7 d, **63.71** over 14 d,
66.14 over 21 d, 65.49 over 28 d, 65.42 over 35 d; deaths **37.99**, 38.71, 37.52, 36.78,
36.42. Realised five-week log sd of the weekly counts: **U_cases = 0.0482, U_deaths = 0.0585**
(0.0481 / 0.0805 last round — the deaths dispersion has fallen by a third).

**The headline fact of this round: the two metrics have converged again.** Cases rose 440 → 452
(+2.7 %) and deaths fell 276 → 266 (−3.6 %), so the reported death:case ratio came back from
0.627 to **0.589** — and that is almost exactly where the province mix says it should be
(§3.3: mix-implied 0.583). The previous round forecast a ratio of 0.583 at `+1` and got 0.588.
The ratio jump of a week ago was, as diagnosed, a province-mix effect plus window noise, and it
has now resolved.

### 3.2 Is it real? The laboratory line and the mortality line

The INSP daily laboratory line by province, anchor week (positives on new samples from the
living + positives on post-mortem swabs; repeat samples for virological follow-up of *known*
positives are excluded because they are not new confirmations):

| date | North Kivu | Ituri | Haut-Uélé | Tshopo | total | series increment |
|---|---|---|---|---|---|---|
| 2026-12-06 | 26 + 22 | 19 + 13 | 1 | 0 | 81 | 82 |
| 2026-12-07 | 22 + 13 | 7 + 4 | 6 | 0 | 52 | 48 |
| 2026-12-08 | 30 + 10 | 25 + 14 | 0 | 1 | 80 | 68 |
| 2026-12-09 | 21 + 21 | 24 + 15 | 0 | 1 | 82 | 81 |
| 2026-12-10 | 15 + 14 | 14 + 10 | 3 | 0 | 56 | 68 |
| 2026-12-11 | 16 + 10 | 15 + 7 | 0 | 0 | 48 | 53 |
| 2026-12-12 | 13 + 12 | 13 + 1 | 0 | 0 | 39 | 52 |
| **total** | **245** | **181** | **10** | **2** | **438** | **452** |

The laboratory line reproduces **96.9 %** of the week's confirmations with a one-day
registration offset on individual days — close enough to use its *province shares* (§3.3) and
far too close to be a testing artefact. Throughput is high and rising where the cases are:
North Kivu received and analysed 290/290 (8 Dec), 299/301 (9 Dec), 259/293 (11 Dec) and
300/306 (12 Dec) samples; Ituri tested all 206 received on 10 Dec and all 259 on 11 Dec. New-
sample positivity in North Kivu fell across the week (15 % → 11 % → 15 % → 9.5 % → **6.7 %**),
in Ituri it ran 15.6 % → 26.1 % → 24.1 % → 12.9 % → 12.7 %. **The case curve's flatness is not
a testing artefact, and the week's modest rise is not a testing-driven artefact either.**

The mortality line, same week (INSP daily confirmed deaths with the community split):

| date | confirmed deaths | community deaths | share |
|---|---|---|---|
| 2026-12-06 | 52 | 36 | 69.2 % |
| 2026-12-07 | 32 | 15 | 46.9 % |
| 2026-12-08 | 29 | 15 | 51.7 % |
| 2026-12-09 | 50 | 35 | 70.0 % |
| 2026-12-10 | 50 | 27 | 54.0 % |
| 2026-12-11 | 30 | 15 | 50.0 % |
| 2026-12-12 | 23 | 14 | 60.9 % |
| **total** | **266** | **157** | **59.0 %** |

These seven daily totals reproduce the series' death increments exactly (6 598 − 6 332 = 266).
The community share fell from 0.632 to **0.590** — and §7.1 reads that fall as community deaths
being *missed* rather than as a change in where people die, because the same week's burial line
deteriorated: North Kivu postponed **76** then **78** death alerts to the following day on 10
and 12 December and failed to secure three bodies at Musienene and Kalunguta on a body-bag
refusal; Ituri carried out 62 of 108 alerts (57.4 %) on 10 December and 50 of 67 (74.6 %) on
12 December with 8–16 sampling failures; Tshopo took **one** swab of 17 burial alerts on
11 December and **three** of 12 on 12 December with **no complete burial on either day**;
Haut-Uélé lost a body taken away before the team arrived; and a lifeless body at the PK15
control point on the Banalia axis could not be intercepted because the taxi drivers refused to
collaborate.

### 3.3 Where the cases are — the province split, now from three measured estimators

`_externals.py` combines three reads (national totals asserted equal to the in-repo series):

| estimator | window | North Kivu | Ituri | Haut-Uélé | Tshopo |
|---|---|---|---|---|---|
| ECDC province tables, latest week | 2026-12-02 → 12-08 | **0.604** | 0.362 | 0.034 | 0.000 |
| **in-repo INSP laboratory line** | 2026-12-06 → 12-12 (the anchor week) | **0.559** | 0.413 | 0.023 | 0.005 |
| ECDC province tables, previous week | 2026-11-25 → 12-01 | 0.540 | 0.389 | 0.054 | 0.017 |
| **blend 0.45 / 0.40 / 0.15** | | **0.576** | **0.387** | **0.032** | **0.004** |

The latest ECDC week's increments are **Nord-Kivu 285 cases / 175 deaths, Ituri 171 / 100,
residual (Haut-Uélé + Tshopo) 16 / 8**, on a national 472 / 283. Pooling the two ECDC weeks
(2026-11-24 → 12-08) gives each province's own death:case ratio:

| province | cases, 2 wk | deaths, 2 wk | ratio |
|---|---|---|---|
| **Nord-Kivu** | 535 | 337 | **0.630** |
| Ituri | 351 | 189 | **0.538** |
| Haut-Uélé | 41 | 13 | 0.317 |
| Tshopo | 8 | 2 | 0.250 |

**Mix-implied national ratio** = 0.576 × 0.630 + 0.387 × 0.538 + 0.032 × 0.317 + 0.004 × 0.250
= **0.5827**, against **0.5709** on the previous ECDC week's mix — a one-week log shift of
**+0.0205**. The anchor week's *observed* ratio is 0.5885. **The mix now explains the ratio
essentially in full**, which it did not a week ago (0.546 modelled against 0.627 observed).

INSP's own daily readings corroborate the split: North Kivu 59.8 % of new cases on 6 December
against Ituri's 39.0 %; Ituri + North Kivu 97.9 %, 97.0 % and 98.8 % of new cases on 7, 8 and
9 December; North Kivu's cumulative confirmed-case fatality 56.9 % (6 Dec), 57.0 % (7 Dec) and
57.1 % (9 Dec) against a national 49.7–49.8 % and an Ituri 47.5 %, with Beni at 65.4–65.7 %;
and the external report of 2026-12-10 that **36 of the 48 confirmations of 7 December were in
North Kivu, 21 of them in Beni alone**.

Zone geography at the cutoff (`spread_summary.json`, 58 active locations):

* **North Kivu — the pressure centre, and the ward is no longer easing.** Beni, Oicha,
  Mutwanga, Kalunguta, Vuhovi, Mabalako, Butembo and Katwa all active to **2026-12-12**;
  Musienene, Masereka and Lubero to 12-11; Kyondo to 12-10; Biena 12-02; Kibirizi (Rutshuru)
  still carried active on its 2026-11-22 case; Alimbongo 10-30. **Patients at beds rose
  613 → 616 → 652 → 679 → 685 → 682 → 673 over 5–12 December** with overall occupancy
  63 % → 76 % → 80 % → 80 % → 79.7 % → 77 % and **suspect beds at 90–98 % — effectively full**.
  Infection-prevention scorecards ran 32.5–44.5 % with only 4 of 21 establishments having a
  one-way triage circuit.
* **Ituri — the largest cumulative burden, second for incidence, and now partly unobserved.**
  Bunia, Rwampara, Bambu, Nizi, Mambasa, Mandima and **Lolwa** active to 12-12; Mongbwalu and
  Mangala to 12-11; Lita 12-10; **Komanda and Fataki 12-09**; Nia-Nia 12-03; Rimba 12-02;
  Mahagi and Drodro 12-01; Aru 11-27; Ariwara 11-24; Tchomia still 10-29. Bed occupancy
  27–30 % throughout. **Seven health zones were cut off by fighting on the Bunia road for about
  two weeks, 18 facilities are closed in the Nizi area with ~80 % of the local population
  displaced, >1 000 contacts were lost to follow-up, the serving laboratory received no samples
  and community burials stopped** (WHO, 2026-12-08). Only **23 of the province's 36 health
  zones reported to the surveillance pillar on 12 December**, and 18 of its 38 ambulances were
  operational on 9 December.
* **Haut-Uélé** — Watsa and Isiro active to 12-12, Wamba to 12-11, Pawa 12-07, Boma Mangbetu
  12-02, Rungu 11-25. **3 of 13 laboratories functional (23.1 %)** every day of the week;
  contact follow-up the weakest in the country (63.9 % on 10 Dec, 73.9 % and 75.4 % after);
  **point-of-entry reporting completeness collapsed to 29.4 % (5 of 17 points) on 12 December
  with no alert raised at its crossings at all**; only 5 % of the day's 127 alerts came from the
  community; security constraints keeping community relays out of villages in Pawa and Boma
  Mangbetu; a febrile traveller's investigation and transfer **refused** at Mangwene on 11 Dec.
* **Tshopo** — Makiso-Kisangani to 12-09, Kabondo 12-05. **46 samples collected and received
  over 7–11 December for ONE analysed with a valid result**; no complete burial on 11 or
  12 December; bed occupancy 2.3–11 %; a pre-stock-out of protective equipment; a duplication
  of names on the payment lists.
* **Nord-Ubangi** — still **10 cumulative confirmed cases** at the 2026-12-08 ECDC snapshot, as
  at 11-16, 11-24 and 12-01; 30 days past its last confirmed case with no contact under
  follow-up; no confirmed case in care; **no traveller at all recorded at its crossings on
  11 December**.
* **Bas-Uélé** — 62 days without a confirmed case; 36 samples carried in transit between the
  health-zone offices and the laboratory with none analysed on 11 December; 16 of 20 priority
  establishments without functional triage; the national border-hygiene programme services
  non-functional; **a pay administration commission sequestered at the Ganga health-zone
  office on 11–12 December** and escorted out by the security pillar.
* **Sud-Ubangi** (79 days) and **South Kivu** — silent; South Kivu absent from the national
  alert table on 8 and 9 December.

Border-relevant active transmission therefore sits on: the **Uganda** axis (North Kivu's
Mutwanga–Beni–Oicha–Butembo–Katwa corridor, which carries the two largest measured crossings —
Busunga 9 158 and Mpondwe 7 326 passengers a week); the **South Sudan** axis (Haut-Uélé's
Watsa/Isiro, with its border surveillance newly collapsed); and, now much reduced, the
**Uganda-facing Ituri** axis (Mahagi, Aru, Ariwara all 11–18 days without a case) and the
**CAR** axis (Nord-Ubangi three weeks without a confirmed case).

### 3.4 What pulls each way inside the four-week window

**Up — and this is the heavier side this round.** WHO states it **expects a surge** in the
Ituri areas that had previously come under control, because of the armed conflict (2026-12-08);
Tedros calls containment "nearly impossible" under the conflict (2026-12-07). North Kivu's
treatment network filled through the week (613 → 685 patients at beds, suspect beds 90–98 %
full) and its two Beni centres are described as overstretched with a third still under
construction. Beni alone took 21 of the 48 national confirmations of 7 December and 33–53 % of
the day's community deaths on several days. Three Ituri zones entered or re-entered the active
register (Komanda and Fataki on 12-09, Lolwa on 12-12). North Kivu's post-mortem positivity
ran **23.1 % against 6.7 %** on new samples from the living on 12 December — detection still
arriving late. Displaced groups are living inside two active urban health zones (Butembo,
Katwa). Two WHO-contractor workers were killed on 5 December and aggressions against response
actors are named as a *standing operating condition*.

**Down.** 19 health zones have reached ≥ 42 days without a new confirmed case and five more
22–42 days; **five of the eight affected provinces notified no case** on both 11 and
12 December; Bas-Uélé (62 d), Nord-Ubangi (30 d) and Sud-Ubangi (79 d) are past the incubation
period with no contact left under follow-up and no secondary case. The national contact
denominator **recovered from 28 319 to 31 353** and the follow-up rate to 82.0 %, with Ituri at
90.7–93.0 % and Tshopo at 95.6–96.0 %. Ituri's bed occupancy held at 27–30 % and its alert
investigation was 155 of 159 validated suspects on 10 December. A third Beni treatment centre,
a transit centre and a training centre are expected to add capacity "within about two weeks".
Vaccination of frontline workers and contacts continues at scale (Haut-Uélé 7 263 of 8 087
pre-registered, 89.8 % coverage, at 11 December; Ituri cumulative 6 118; Tshopo 14 968).

**Reporting rather than transmission.** The seven cut-off Ituri health zones with no samples
reaching the laboratory and burials stopped; only 23 of Ituri's 36 health zones reporting on
12 December; Haut-Uélé's point-of-entry completeness at 29.4 % with no alerts; Tshopo's
46-samples-for-one-result week and two days with no complete burial; Bas-Uélé's 36 samples in
transit; South Kivu absent from the alert table on 8–9 December; a health-personnel strike
named among the pillars' major challenges on 8, 10, 11 and 12 December alongside delayed
payment of community relays; the Ganga pay-mission sequestration; and the Ituri/Tshopo database
harmonisation under way with **493 Ituri deaths unattributed to any health zone** and the
published series for those provinces liable to revision.

---

## 4. Deliverable 3.1 — Numbers

`forecasts/all/numbers/2026-12-15_full.csv` — 16 rows. Produced by `_model.py`, 400 000 paths
over the 29 days 2026-12-13 → 2027-01-10, seed 20261215.

### 4.1 Trend: a BMA on the series, then a **mixture** with two external anchors

`_frame.py` fits, for each look-back window W ∈ {14, 21, 28, 35, 42, 56, 70} days, a
negative-binomial log-linear model on the **interval** increments, E[y] = exp(a + b·t)·E, where
E is the window's day-of-week exposure — so the 2026-10-07/08 nulls and the missing 2026-11-02
row enter as longer intervals and are never interpolated. Day-of-week factors come from 1-day
increments since 2026-08-06, shrunk 70 % toward 1 (cases: Mon 0.990, Tue 0.999, Wed 1.026,
Thu 0.990, Fri 0.999, Sat 1.001, Sun 0.997). The 2026-07-22 reconciliation (+369 cases,
+236 deaths in one day) is excluded from every window. Estimated NB dispersion on the last
56 days: **k_cases 29.7, k_deaths 49.0**.

Each slope is shrunk toward flat by a normal–normal update at `GROWTH_PRIOR_SD_WK = 0.055`, and
the windows are weighted half equally, half by a softmax of each fit's log-likelihood evaluated
on one common set (the increments of the last 21 days):

| window | raw %/wk | se %/wk | weight | shrunk %/wk | intercept /day |
|---|---|---|---|---|---|
| 14 d | +3.99 | 10.32 | 0.090 | +0.87 | 66.39 |
| 21 d | −3.40 | 5.58 | 0.166 | −1.69 | 62.61 |
| 28 d | −1.08 | 3.62 | 0.153 | −0.75 | 64.03 |
| 35 d | −0.51 | 2.59 | 0.149 | −0.42 | 64.54 |
| 42 d | −0.18 | 2.03 | 0.146 | −0.16 | 64.88 |
| 56 d | −1.72 | 1.28 | 0.145 | −1.63 | 62.42 |
| 70 d | −0.77 | 0.94 | 0.150 | −0.75 | 64.24 |

Weighted mean of the shrunk slopes: **BMA = −0.753 %/week** (posterior log sd 0.0289/wk,
inflated ×1.30 to 0.0376 in the simulation).

That BMA is then **mixed** (not linearly blended) with two anchors. On each path one source is
drawn:

| source | weight | centre | sd | why |
|---|---|---|---|---|
| BMA on the in-repo series | **0.70** (held) | −0.753 %/wk | 0.0376 /wk | the reported series is the forecast target, and it is the only estimator that sees December |
| epiforecasts BVDOutbreakSize latest growth rate (data to 2026-11-24) | **0.10** (was 0.15) | −1.05 %/wk (−0.0015/day, centre of its 30 % CrI) | **0.090 /wk** (was 0.085), trimmed from the 0.100/wk its 90 % CrI implies | an independent nowcast, but its page has **still not been refreshed**: its data stop **18 days** before this anchor |
| flat anchor | **0.20** (was 0.15) | 0 %/wk | 0.040 /wk | thirteen weeks of oscillation about a plateau, and the calibration record punishes every round that trusted a short slope |

A mixture rather than a blend: the three disagree, and a blend would report a *narrower* band
than the widest of them. Mixture mean **−0.632 %/wk**.

Two named, evidence-tied, one-sided effects are added on top:

| effect | probability | size | evidence |
|---|---|---|---|
| `CONTROL_EFFECT` | **0.40** (was 0.50) | **−1.5 %/wk** | 19 health zones ≥ 42 days without a case and five more at 22–42; five of eight provinces notifying nothing on both 11 and 12 December; Bas-Uélé/Nord-Ubangi/Sud-Ubangi past incubation with no contacts left; national contact denominator back to 31 353 and follow-up to 82.0 % (Ituri 90.7–93.0 %, Tshopo 95.6–96.0 %); Ituri's bed occupancy held at 27–30 % and 155 of 159 validated suspects investigated on 10 December; a third Beni treatment centre, a transit centre and a training centre due "within about two weeks"; vaccination of frontline workers at 89.8 % coverage in Haut-Uélé |
| `RESURGENCE_EFFECT` | **0.55** (was 0.44) | **+1.5 %/wk** | WHO expects **a surge** in the previously controlled Ituri areas because of the armed conflict (2026-12-08); Tedros on containment being "nearly impossible" (12-07); North Kivu's beds filling 613 → 685 with suspect beds 90–98 % full and the two Beni centres overstretched; Beni taking 21 of 48 national confirmations on 12-07; Komanda, Fataki and Lolwa newly active; post-mortem positivity 23.1 % against 6.7 % among the living in North Kivu on 12-12; infection-prevention scorecards at 32.5–44.5 % with 4 of 21 establishments having a one-way triage circuit; displaced groups inside Butembo and Katwa; two WHO-contractor workers killed on 12-05 and aggressions named a standing operating condition |

Their means now tilt **up** (−0.60 + 0.83 = **+0.23 %/wk**), where last round they tilted down.

**Central weekly growth of reported confirmed cases: g = −0.409 %/week.**
Rt proxy at the published generation time (gamma, mean 15.3 d, sd 9.3), from `_bands.py`:
**Rt ≈ 0.991** centrally, 0.902 at the 3-week slope, 0.984 at the 4-week, 0.994 at the 5-week,
1.000 at the 6-week, 0.968 at the 8-week, 0.991 at the 10-week and 1.004 at the 13-week. The
implied **halving time at the central growth is 169 weeks** — flat, not a decline. The external
case-based nowcast puts latest R at 0.92–1.05 (30 % CrI) and 0.72–1.36 (90 %); the genome-based
estimate is 0.86 for 15 Jun – 27 Sep. The US CDC CFA assessment of 2026-11-02 places the
outbreak in **Scenario C** (very large, sustained, high-intensity transmission in multiple
areas) with moderate confidence through January 2027 — a description of level, not of slope,
and consistent with a flat curve at ~450 confirmations a week.

### 4.2 Level

```
L0 = 0.35 × BMA intercept (64.01) + 0.40 × 7-day rate (64.56) + 0.25 × 14-day rate (63.71)
   = 22.404 + 25.824 + 15.928 = 64.154 cases per day-of-week-neutral day
   = 449.1 confirmed cases/week
```
against **452** observed in the anchor week — a 0.6 % trim, which is all that the three
estimators' disagreement supports: they span only **63.71–64.56/day (1.3 %)** this week,
against 6.5 % last week. The weights are **unchanged** for the third round running; the case
level intercept has now scored −0.002, +0.026 in the two most recent rounds. Multiplicative
uncertainty `LEVEL_LOG_SD = 0.060`, trimmed from 0.065 but not below the standing floor,
because the Ituri access cut-off makes the observed level a noisier read of the underlying one
than the estimator spread alone suggests.

### 4.3 Simulation

Per path: a growth draw from the §4.1 mixture; a daily growth random walk
(`GROWTH_RW_SD_DAY = 0.0075`); a one-off regime step somewhere in the window
(`P_REGIME_STEP = 0.33`, sd **7.5 % → 8.5 %/wk**, raised because WHO states it expects a step
change in the Ituri areas); a shared daily reporting-activity multiplier
(`SHARED_DAY_LOG_SD = 0.055`) applied to both metrics, which reproduces their observed same-day
co-movement on the SitRep; an ascertainment drift (`ASCERT_DRIFT_MEAN_DAY = 0`, sd
**0.0028/day** — **stable ascertainment assumed**, ±2.0 %/wk at 1 sd, raised from 0.0024
because the two sides are further apart this week); day-of-week factors; negative-binomial
observation noise at k_cases 29.7 and k_deaths 49.0. Window day counts asserted as
**[8, 7, 7, 7]**, exposures **[7.997, 7.001, 7.001, 7.001]** for cases and
**[8.004, 7.002, 7.002, 7.002]** for deaths.

### 4.4 Deaths = cases × a mean-reverting death:case ratio

Why the contemporaneous relationship and not a lag (`_lagscan.py`): a lag scan on 7-day rolling
windows over the last ten weeks gives the tightest log sd of deaths ÷ cases at **lag 0**
(0.0901), rising monotonically to 0.1055 at 7 days and 0.1180 at 14 days. Last round the
minimum sat at 2–3 days; this round it is exactly contemporaneous. There is no lagged structure
to exploit at weekly resolution, and the contemporaneous formulation stands.

```
λ_D(d) = λ_C(d) · ρ(d)
log ρ(d) = log ρ̄ + (log ρ₀ − log ρ̄)·exp(−φ·d/7) + δ·d/7
```

| quantity | value | how |
|---|---|---|
| ρ₀ | **0.5996** | 0.35 × log(38.85/64.01) + 0.40 × log(37.99/64.56) + 0.25 × log(38.71/63.71), the same weights as the level |
| realised 4-week ratio | **0.5616** | (242+246+276+266) ÷ (445+497+440+452) = 1 030 ÷ 1 834 |
| province-mix ratio | **0.5827** | Σ (blended case share) × (province pooled 2-week death:case): 0.576×0.630 + 0.387×0.538 + 0.032×0.317 + 0.004×0.250 |
| 13-week EWMA (6-wk half-life) | **0.5327** | the pre-2026-12-08 rounds' sole estimator |
| **ρ̄** | **0.5655** | geometric blend at weights 0.45 / 0.40 / 0.15 |
| δ (drift) | **+0.00614 /wk** | log(0.5827 ÷ 0.5709) × 0.30 — the one-week province-mix shift, damped (damping cut 0.40 → 0.30, §2.3(4)) |
| sd on ρ̄ | **0.055** | computed √(0.0303² + 0.0330²) = **0.0448** (estimator spread ⊕ implied weekly dispersion √(U_D² − U_C²)); **widened to 0.055** because deaths 90 % coverage over all scored rounds is 0.881 |
| φ | ~ U(0.30, 1.50) /wk | held |
| sd on δ | 0.022 /wk | held |

ρ₀ sits **above** ρ̄ (0.5996 vs 0.5655), so the transient is downward, but it is only
**0.0586 in log terms** this round against 0.102 last round — the two have converged. Median
reported death:case by horizon: **0.591, 0.583, 0.582, 0.584** — settling essentially *on* the
mix-implied 0.5827, because the mix and the realised ratio now agree.

A plain cross-check that the result is not an artefact of the machinery: the anchor week's
266 deaths against 452 cases at a flat ratio of 0.5655 would have been 256; the `+1` window's
deaths at the `+1` case rate of 433/wk and a ratio of 0.59 should sit near 256/week — which is
what the model produces (256.3).

### 4.5 Reporting-layer events priced into the window

| event | probability | size | where |
|---|---|---|---|
| **`DISRUPT`** — Ituri access cut-off + strike + province reporting gaps | **0.62** (was 0.57) | 5.5 ± 3.0 % of notifications (clipped 0–18 %) | week `+1` |
| … persisting into `+2` | 0.55 | the same loss | week `+2` |
| … catch-up when it ends | 0.45 of what was lost, weights (0.45, 0.35, 0.20) over the following windows, weight past `+4` dropped | | `+2…+4` |
| **`HOLIDAY`** — end-of-year notification gap (new) | **0.30** | 3.0 ± 2.0 % loss in `+2` (contains 25 Dec) and `+3` (contains 1 Jan), 60 % catch-up in the next window | `+2`, `+3` |
| backlog / reconciliation release (both metrics) | **0.22** (was 0.17) | +10 ± 5 % | any one week |
| **retrospective mortality reconciliation (deaths only)** | **0.09** (was 0.07) | **+220 × lognormal(0, 0.35)**, one week, arrival weights (0.30, 0.27, 0.23, 0.20) | any one week |

`DISRUPT` is **forward-looking** and every piece of its evidence is dated inside the cutoff:
seven Ituri health zones cut off from supplies and outside help for about two weeks with the
serving laboratory receiving no samples and community burials stopped, 18 facilities closed at
Nizi, >1 000 contacts lost (WHO, 12-08); only 23 of Ituri's 36 health zones reporting to
surveillance on 12-12; Haut-Uélé's point-of-entry completeness at 29.4 % with no alert raised
and 3 of 13 laboratories covered; Tshopo's 46 samples over 7–11 December for one valid result
with no complete burial on 11 or 12 December; Bas-Uélé's 36 samples stuck in transit; South
Kivu absent from the alert table on 8–9 December; a health-personnel strike named on 8, 10, 11
and 12 December with delayed payment of community relays; the Ganga pay-mission sequestration.

A bottom-up check on the 5.5 % central loss, *incremental to what the anchor week already
shows*: Ituri is ~0.39 of national confirmations and has lost roughly a seventh of its
case-finding reach (7 of 36 health zones, 13 of 36 not reporting on 12-12) → ~3–6 % of national;
Haut-Uélé is ~3 % of national and heavily affected → ~1.5 %; Tshopo (~0.5 %) and
Bas-Uélé/Ubangis (<1 %) are near-total but tiny. A plausible central loss of 4–7 %.
Mean weekly reporting multiplier: **0.971, 0.981, 1.012, 1.018** (four-window mean 0.996).

Realised arrival probabilities for the mortality reconciliation: P(step by `+k`) = 0.022, 0.041,
0.057, **0.071**.

### 4.6 Intervention effects: assessed, not assumed

* **Non-pharmaceutical — included, inside `CONTROL_EFFECT` and `RESURGENCE_EFFECT`.** A
  transmission change reaches the *reported* confirmed series after about one generation
  interval (15.3 d) plus the onset-to-report delay (median mean 10.2 d, §8), i.e. ~25 days, so
  the North Kivu package in force since 19 October and the burial work of November are already
  inside the fitted trend and are not double-counted. What is still ahead is, on the control
  side, the recovery of the contact denominator to 31 353, the new Beni treatment, transit and
  training centres due within about two weeks, and the 24 health zones now at or near 42 days
  without a case; and on the other side the conflict-driven loss of control in Ituri that WHO
  says it expects to produce a surge. The pair is priced at 0.40 × (−1.5 %/wk) and
  0.55 × (+1.5 %/wk).
* **Pharmaceutical — assessed and set to ZERO** (`PHARMA_GROWTH_EFFECT_WK = 0.0`). There is no
  licensed vaccine or therapeutic against Bundibugyo virus (BMC Infect Dis 2026-07-09; US CDC
  MMWR 2026-06-11; ECDC restates it on 2026-12-10). The vaccination programme in the field uses
  a product licensed against a *different* ebolavirus species, is directed at frontline
  providers and listed contacts, and INSP records it under operational research. Coverage keeps
  growing (Haut-Uélé 7 263 of 8 087 pre-registered, 89.8 %, at 11 December; Ituri cumulative
  6 118; Tshopo 14 968) but against an estimated ~36 700 true cases (§7) and a population at
  risk in the millions. The one candidate specific to this virus — the Tumaini trial at Bunia —
  had enrolled just over 300 volunteers at 2 December with its **interim efficacy analysis
  planned for the first quarter of 2027**, i.e. after this forecast window closes. **No
  efficacy signal against BDBV can emerge inside four weeks.** A zero mean is the honest call;
  the sensitivity table prices a −2 %/wk pharmaceutical effect at **−6.9 %** on the `+4` median,
  well inside the published band.

### 4.7 Ascertainment inside the window

The Numbers forecast **reported** counts, so ascertainment enters only as drift:
`ASCERT_DRIFT_MEAN_DAY = 0.0` — **stable ascertainment assumed** — with sd 0.0028/day, a
symmetric ±2.0 %/wk band at 1 sd. Up: laboratory throughput of 259–306 samples/day in North
Kivu and 206–270 in Ituri with essentially everything received analysed; the national contact
denominator back to 31 353 at 82.0 % follow-up; North Kivu honouring 38 of 38 and 40 of 40
ambulance calls on 11 and 12 December; a Starlink kit delivered to the Tshopo treatment centre.
Down: the seven cut-off Ituri zones and only 23 of 36 Ituri health zones reporting on 12-12;
Haut-Uélé at 3/13 laboratories with point-of-entry completeness at 29.4 %; Tshopo's sampling
collapse; Bas-Uélé's samples in transit; the health-personnel strike. The two sides are close
to balanced but further apart than last round, which is why the mean drift is zero and the sd
is raised.

### 4.8 Result (medians; all nineteen quantiles are in the CSV)

| metric | type | `+1` (12-20, **8 d**) | `+2` (12-27) | `+3` (01-03) | `+4` (01-10) |
|---|---|---|---|---|---|
| cases | new | **495** [90 %: 408–598] | **436** [340–555] | **448** [329–607] | **449** [302–661] |
| cases | cumulative | **13 705** [13 618–13 808] | **14 143** [13 985–14 329] | **14 593** [14 343–14 901] | **15 044** [14 669–15 530] |
| deaths | new | **293** [240–367] | **254** [194–342] | **261** [186–377] | **263** [171–414] |
| deaths | cumulative | **6 891** [6 838–6 965] | **7 148** [7 048–7 310] | **7 414** [7 250–7 661] | **7 683** [7 436–8 035] |

Because `+1` is eight days, its `new` median is **not** a weekly rate. Divided by the window
exposure and re-expressed per week the medians are: cases **433.3, 436.0, 448.0, 449.0** against
`W_now` = 449.1 and the anchor week's 452; deaths **256.3, 253.9, 260.9, 262.9** against
`W_now` = 269.3 and the anchor week's 266. The case path dips ~3.5 % at `+1`–`+2` on the
`DISRUPT` and `HOLIDAY` terms and then returns to the anchor level as the catch-up arrives; the
deaths path steps down ~5 % and then drifts back up with the ratio.

**Interval width.** The 90 % width of `new` cases, as a share of the median, goes
**0.38 → 0.49 → 0.62 → 0.80**; for deaths **0.43 → 0.58 → 0.73 → 0.92**. Five things widen it
with horizon: trend uncertainty compounds linearly in log space; the growth random walk
accumulates as √days; the one-off regime step has more room to act; the `HOLIDAY` and catch-up
terms act at `+2`–`+4`; and the reconciliation step's arrival probability rises from 0.022 to
0.071. The negative-binomial observation noise is the only component that does *not* grow.
Deaths are wider than cases at every horizon by the death:case ratio's own dispersion
(`RHO_BAR_SD` 0.055 plus the drift sd 0.022/wk) plus the reconciliation tail.

**Joint distribution, not added quantiles.** `new` and `cumulative` come from the same paths: on
every path cumulative = anchor + Σ new. At `+1` that makes each cumulative quantile exactly
anchor + the `new` quantile (verified at all 19 levels for both metrics in `_validate.py`:
cases lo90 13 618 = 13 210 + 408, hi90 13 808 = 13 210 + 598; deaths lo90 6 838 = 6 598 + 240,
hi90 6 965 = 6 598 + 367). At `+2…+4` it does not, and the cases cumulative `+2` hi90 of 14 329
is correctly *less* than 13 808 + 555 = 14 363, because the paths that deliver a high `+1` are
not the paths that deliver a high `+2`. Cumulative quantiles are ≥ the anchor and non-decreasing
across horizons at every level.

### 4.9 Independent benchmarks (`_sensitivity.py` → `_sensitivity.json`)

For the week ending **2027-01-10** (`+4`, centre 4.143 weeks after the anchor week's centre):

| benchmark | cases | deaths |
|---|---|---|
| last week persists | 452 | 266 |
| mean of the last three weeks | 463.0 | 262.7 |
| 3-week trend extrapolated | 371.3 | 312.8 |
| 4-week trend extrapolated | 438.2 | 313.8 |
| 5-week trend extrapolated | 446.6 | 300.7 |
| 6-week trend extrapolated | 451.6 | 311.1 |
| 8-week trend extrapolated | 425.0 | 269.0 |
| 10-week trend extrapolated | 444.4 | 281.7 |
| 13-week trend extrapolated | 455.2 | 287.1 |
| epiforecasts R = 0.985 (30 % CrI centre, data to 2026-11-24) | 439.2 | 258.5 |
| epiforecasts growth rate −0.0015/day | 432.8 | 254.7 |
| epiforecasts R low 0.72 / high 1.36 | 242.5 / 809.6 | 142.7 / 476.4 |
| **this forecast (median)** | **449** | **263** |
| **this forecast (90 % band)** | **302–661** | **171–414** |

For **cases** the median is bracketed from both sides: above the 3-, 8- and 10-week trend
extrapolations and both epiforecasts readings, below the last-week, 3-week-mean, 6-week and
13-week readings, and within 2.5 % of the 4- and 5-week trends.

For **deaths** the median of 263 sits essentially at the three-week mean (262.7), just below
last week's 266, and below the 8-week trend (269.0). The deaths-series trend extrapolations in
the 300–314 range are stated rather than hidden: at the 3- to 6-week deaths slopes the implied
death:case ratio at `+4` would be 313 ÷ 449 = **0.70**, which no province mix can produce — the
highest province ratio in the data is North Kivu's 0.630, and 0.70 would require North Kivu to
be ~100 % of incidence at a *higher* ratio than it has ever shown. The benchmarks that respect
the case curve bracket the forecast: 452 × 0.5655 = 255.6, 463 × 0.5655 = 261.8, and last week's
266. My 263 sits inside that 256–266 range, with the upper half of the published band
(hi50 311, hi90 414) covering the trend readings.

**An out-of-sample check on the other external model.** The Imperial/INRB slide of 2026-11-11
(data to 2026-11-08) projected 1 880 new cases (1 480–2 370) over the following two weeks at
46 % detection. The series delivered **896** new confirmed cases over 2026-11-08 → 2026-11-22.
Read as a projection of *infections*, 1 880 × 0.46 = 864.8 reported-equivalent, a ratio of
**1.036**. Read as a projection of *reported* cases it is 2.1 × too high. The slide does not say
which, so it is used only in §7.2 and not as a growth anchor.

### 4.10 Sensitivity (one judgment call at a time, 120 000 paths each)

Deviation of the **`+4` new** median against the 400 000-path base; `BASE2` reproduces the base
to +0.2 % / 0.0 % at this path count, which is the scale against which the small entries should
be read.

| variant | cases | deaths |
|---|---|---|
| BMA only (no external anchors) | −0.2 % | −0.4 % |
| no epiforecasts anchor | +0.2 % | 0.0 % |
| previous round's epiforecasts weight (0.15) | 0.0 % | −0.4 % |
| post-block calibration applied (−0.0143/wk) | **−4.9 %** | **−4.9 %** |
| pooled calibration applied (+0.0040/wk) | +1.8 % | +1.5 % |
| level all on the 7-day rate / all on the BMA intercept / all on the 14-day rate | +0.9 % / 0.0 % / −0.4 % | +0.4 % / −0.4 % / −0.4 % |
| previous round's `LEVEL_LOG_SD` (0.065) | +0.2 % | 0.0 % |
| growth se inflate 1.0 / 1.6 | +0.2 % / +0.2 % | 0.0 % / 0.0 % |
| previous round's effect probabilities (0.50 / 0.44) | −1.1 % | −1.1 % |
| **no control effect / control certain at 3 %/wk** | **+2.4 % / −8.2 %** | **+2.3 % / −8.4 %** |
| **no resurgence / resurgence certain at 3 %/wk** | **−2.9 % / +8.7 %** | **−3.0 % / +8.4 %** |
| no disruption / disruption certain and 2.5× as deep | −0.4 % / +2.4 % | −0.8 % / +2.3 % |
| no holiday term / holiday certain at 6 % | −0.4 % / +3.1 % | −0.4 % / +3.0 % |
| no backlog / backlog twice as likely / previous round's 0.17 | −0.2 % / +0.7 % / 0.0 % | −0.4 % / +0.4 % / 0.0 % |
| no reconciliation step / previous round's (0.07) / certain | +0.2 % / +0.2 % / +0.2 % | −0.8 % / 0.0 % / **+7.6 %** |
| **ρ̄ from the EWMA alone (the pre-repair estimator)** | +0.2 % | **−5.3 %** |
| ρ̄ from the province mix alone / from the realised four weeks alone | +0.2 % | +2.7 % / −0.8 % |
| previous round's `RHO_BAR_SD` (0.065) / the computed 0.0448 | +0.2 % | 0.0 % / 0.0 % |
| ρ drift ±2 %/wk (mix drift off) | +0.2 % | **+5.3 % / −9.1 %** |
| mix drift off entirely / undamped / previous damping 0.40 | +0.2 % | −2.3 % / +5.3 % / +0.8 % |
| previous round's reversion rate / effectively no reversion | +0.2 % | 0.0 % / **+4.2 %** |
| no regime step / previous step sd | +0.2 % | 0.0 % / 0.0 % |
| ascertainment drift sd doubled | +0.2 % | 0.0 % |
| pharmaceutical effect −2 %/wk | **−6.9 %** | **−7.2 %** |

The two largest levers on the centre remain the near-symmetric pair `CONTROL_EFFECT` /
`RESURGENCE_EFFECT` (±8–9 % at the extremes), which is the right place for this round's
uncertainty to sit. The two calibration variants again **straddle** the base. The deaths-only
block makes the §2 decision auditable: reverting to the pre-repair EWMA-only target would cut
the `+4` deaths median by **5.3 %** — i.e. back toward exactly the bias that showed up in four
consecutive rounds and that the 2026-12-08 round removed — while the remaining 5–9 % lever sits
on the ρ drift, which is the quantity the province-mix evidence actually constrains, and whose
damping is the single judgment call priced at ±2–5 % here.

---

## 5. Deliverable 3.2 — Turning points

`forecasts/all/turning_points/2026-12-15_full.csv` — 40 rows. **The probabilities come from the
same 400 000 paths as §4.8, classified individually; the median is never classified on its own.**

### 5.1 Current dynamics, on **new** counts only (never cumulative)

* **New confirmed cases.** Weekly (Saturday-aligned): 453 → 456 → 445 → 497 → 440 → **452**.
  Three-week log slope **−4.63 %/wk**, four-week −0.75, five-week −0.29, six-week −0.02,
  eight-week −1.47, ten-week −0.41, thirteen-week **+0.17**. The 7-day day-of-week-neutral rate
  is **64.56/day** against 63.71 over 14 days and 65.49 over 28 days: **the short rate is now
  1.3 % above the two-week rate and 1.4 % below the four-week rate — the tightest agreement of
  any round in this series.**
  **Doubling/halving:** at the central −0.409 %/wk the implied halving time is **169 weeks** —
  flat. The 3-week slope alone would imply a halving in 14.6 weeks, but it is carried entirely
  by the single high week of 2026-11-21 (497) and no other window supports it.
  **Rt proxy** at Tg = 15.3 d: **0.991** centrally, 0.902 (3-week), 0.984 (4-week), 1.000
  (6-week), 0.968 (8-week), 1.004 (13-week); the external case-based nowcast puts latest R at
  0.92–1.05 (30 % CrI) and 0.72–1.36 (90 %), and the genome-based estimate at 0.86 for
  15 Jun – 27 Sep. Realised five-week log sd **U_cases = 0.0482**.
* **New confirmed deaths.** Weekly: 220 → 245 → 242 → 246 → 276 → **266**. Three-week slope
  **+3.99 %/wk**, four-week +4.07, five-week +3.00, six-week +3.85, eight-week +0.27,
  thirteen-week +1.86. The last week is down 3.6 % on the one before, after being up 12.2 % the
  week before that. 266 is **4.0 % above** the flat-ratio expectation 452 × 0.5655 = 255.6,
  which is 0.65 Poisson sd — ordinary noise, where a week ago the same comparison was 2.2 sd.
  Realised five-week log sd **U_deaths = 0.0585**, 1.2 × the cases' (it was 1.7 × last round).

The one-line read: **both curves have returned to the thirteen-week plateau, the deaths spike
of the previous week has unwound into the province mix that explains it, and the live question
is no longer whether the two metrics have come apart but whether the Ituri conflict turns a
reported plateau into a reported dip followed by a genuine rebound.** Each metric is read on
its own series.

### 5.2 How the probabilities come out of the Numbers distribution

For each path and horizon k the window count is converted to a day-of-week-neutral weekly rate
(dividing by that window's exposure and multiplying by 7 — this is what makes the 8-day `+1`
window comparable with the rest) and the **net** log change at the endpoint is
`r = log(rate_k / W_now)`, with `W_now` = L0 × 7 = **449.1/wk** for cases and `W_now` × ρ₀ =
**269.3/wk** for deaths. The current regime extrapolates as

```
cases   μ_k = g × centre_k ,                            g = log(1 − 0.00409) = −0.004094 /wk
deaths  μ_k = g × centre_k + [log ρ(centre_k) − log ρ₀]
centre_k = weeks from the centre of the anchor week to the centre of window k
         = 1.071, 2.143, 3.143, 4.143      (exact in days; the +1 window is 8 days)
```

giving **μ_cases = −0.0044, −0.0088, −0.0129, −0.0170**. The deaths offset is the ratio's
reversion from ρ₀ = 0.5996 toward ρ̄ = 0.5655 at the mean OU rate φ̄ = 0.90/wk with the
+0.614 %/wk drift. Because ρ̄ is estimated from the deaths series and the province mix, a deaths
curve that falls by that much *relative to cases* is the current regime **continuing**, not a
turning point. The offsets are −0.0297, −0.0369, −0.0359, −0.0318, giving
**μ_deaths = −0.0341, −0.0457, −0.0488, −0.0488** — much closer to flat than last round's
−0.065 … −0.106, because ρ₀ and ρ̄ have converged.

Classification, mutually exclusive and exhaustive by construction:

```
continued_trend : |r − μ_k| ≤ b_k
reacceleration  : not continued AND r > μ_k + b_k AND r > +θ_k
peak_decline    : not continued AND r < μ_k − b_k AND r < −θ_k
plateau         : everything else (including up-then-down paths, since r is the endpoint)
b_k = max(0.105 + 0.022k, 0.90·U)     θ_k = max(0.115 + 0.027k, 0.90·U)
```

The band definition is held unchanged from previous rounds so the probabilities stay comparable
across the series. The U floor binds for neither metric (0.90 × 0.0482 = 0.043 and
0.90 × 0.0585 = 0.053, both below b₁ = 0.127). Rounding to 2 dp is repaired on the largest
change bin so that `plateau + peak_decline + reacceleration = any_substantial_change` and
`continued_trend = 1 − any_substantial_change` hold **exactly** in the CSV.

**What the bands mean as net level changes of the weekly rate against `W_now`** (`_bands.py`):

**cases**

| horizon | `peak_decline` | `continued_trend` | `plateau` | `reacceleration` |
|---|---|---|---|---|
| +1 | below −13.2 % | −12.3 % … +13.0 % | −13.2 %…−12.3 % and +13.0 %…+15.3 % | above +15.3 % |
| +2 | below −15.5 % | −14.6 % … +15.1 % | −15.5 %…−14.6 % and +15.1 %…+18.4 % | above +18.4 % |
| +3 | below −17.8 % | −16.8 % … +17.1 % | −17.8 %…−16.8 % and +17.1 %…+21.7 % | above +21.7 % |
| +4 | below −20.0 % | −18.9 % … +19.2 % | −20.0 %…−18.9 % and +19.2 %…+25.0 % | above +25.0 % |

**deaths**

| horizon | `peak_decline` | `continued_trend` | `plateau` | `reacceleration` |
|---|---|---|---|---|
| +1 | below −14.9 % | −14.9 % … +9.7 % | +9.7 % … +15.3 % (lower side empty) | above +15.3 % |
| +2 | below −17.7 % | −17.7 % … +10.9 % | +10.9 % … +18.4 % (lower side empty) | above +18.4 % |
| +3 | below −19.7 % | −19.7 % … +13.0 % | +13.0 % … +21.7 % (lower side empty) | above +21.7 % |
| +4 | below −21.5 % | −21.5 % … +15.5 % | +15.5 % … +25.0 % (lower side empty) | above +25.0 % |

Reading the deaths row: a deaths rate that simply *holds* at this week's 266/wk (r = −0.012
against `W_now` = 269.3) is comfortably inside `continued_trend`. `plateau` for deaths is the
band between "a bit above where we are" and "a genuine rebound"; its lower side is empty
because the extrapolated deaths regime is below flat. `plateau` is small for **cases**
(0.05–0.07) because when the current regime is itself nearly flat, "net near-zero change" *is*
the continuing regime and is absorbed by `continued_trend`.

### 5.3 Result

**Cases**

| horizon | μ_k | b_k | median rate ÷ `W_now` | P(rate > now) | continued | any | plateau | peak_decline | reacceleration |
|---|---|---|---|---|---|---|---|---|---|
| +1 | −0.004 | 0.127 | 0.965 | 0.38 | **0.71** | 0.29 | 0.05 | 0.18 | 0.06 |
| +2 | −0.009 | 0.149 | 0.971 | 0.42 | **0.68** | 0.32 | 0.05 | 0.18 | 0.09 |
| +3 | −0.013 | 0.171 | 0.997 | 0.49 | **0.66** | 0.34 | 0.06 | 0.14 | 0.14 |
| +4 | −0.017 | 0.193 | 1.000 | 0.50 | **0.60** | 0.40 | 0.07 | 0.17 | 0.16 |

**Deaths**

| horizon | μ_k | b_k | median rate ÷ `W_now` | P(rate > now) | continued | any | plateau | peak_decline | reacceleration |
|---|---|---|---|---|---|---|---|---|---|
| +1 | −0.034 | 0.127 | 0.952 | 0.34 | **0.69** | 0.31 | 0.06 | 0.18 | 0.07 |
| +2 | −0.046 | 0.149 | 0.943 | 0.36 | **0.64** | 0.36 | 0.07 | 0.20 | 0.09 |
| +3 | −0.049 | 0.171 | 0.969 | 0.44 | **0.60** | 0.40 | 0.09 | 0.17 | 0.14 |
| +4 | −0.049 | 0.193 | 0.976 | 0.46 | **0.56** | 0.44 | 0.08 | 0.19 | 0.17 |

**Reading it.** For cases, `continued_trend` — "the flat-to-barely-declining plateau persists" —
erodes 0.71 → 0.60 across the horizons, the ordinary decay of a point-in-time regime call.
`reacceleration` rises steeply, 0.06 → 0.16, and that rise is the arithmetic consequence of two
deliberate choices: the effect pair now tilts up (+0.23 %/wk) and `REGIME_STEP_SD_WK` was raised
to 0.085 because WHO states it expects a step change in Ituri. `peak_decline` is 0.18 at `+1`
and `+2`, higher than last round's 0.17/0.15, and most of that extra mass is the reporting
layer rather than transmission: a `+1` week whose notifications are suppressed ~2.9 % on average
and a `+2` week carrying both the residual `DISRUPT` and the `HOLIDAY` term push paths below
μ − b. The spec defines the regimes on the **reported** series and states that reporting
artefacts can legitimately change them, so this is intended behaviour — it should be read as
"a bit under one chance in five that the *reported* case curve ends ≥ 13 % below the current
level at `+1`", part of which would be the cut-off Ituri zones, Haut-Uélé and Tshopo rather
than transmission. By `+3` the catch-up has arrived and `peak_decline` falls to 0.14, which is
why the series is non-monotone — permitted and expected for a point-in-time call.

For deaths, `continued_trend` starts a shade lower (0.69) and falls to 0.56. The change mass is
spread more evenly than last round: `peak_decline` 0.17–0.20 (deaths carry the same reporting
suppression plus the ratio reversion), `plateau` 0.06–0.09 (the "deaths hold above the reverting
ratio" branch, narrower than last round because ρ₀ and ρ̄ have converged), and `reacceleration`
0.07 → 0.17, now slightly higher than the cases' because a deaths rate 15 % above today's needs
a ratio of only ~0.66 on a flat case curve, which is within reach of North Kivu's own 0.630 if
its share keeps rising. P(deaths rate > now) runs 0.34 → 0.46.

**The reconciliation counterfactual.** `_sim.json` records the deaths regimes on the 91 % of
paths with no reconciliation step: `continued_trend` 0.708 / 0.655 / 0.613 / 0.565 and
`reacceleration` 0.046 / 0.069 / 0.119 / 0.152, against the published 0.69 / 0.64 / 0.60 / 0.56
and 0.07 / 0.09 / 0.14 / 0.17. So about **0.02 of the published deaths `reacceleration` is
the reporting artefact** and the rest is epidemiological. The transmission-only read is
published alongside for a reader who wants it.

---

## 6. Deliverable 3.3 — Spillover

`forecasts/all/spread/2026-12-15_full.csv` — 80 rows (9 neighbours + `ANY_NEIGHBOUR`, each × 2
events × 4 horizons). Produced by `_spread.py`, 600 000 draws, seed 20261215.

### 6.1 The base rate

Uganda's last confirmed case in this outbreak was **2026-06-21**
(`data/processed/uganda/numerical_data_uganda_cases.csv`, cumulative stuck at 20; its outbreak
was declared over on 2026-07-28 and by WHO on 2026-08-27). **No land-border neighbour has
reported a confirmed BDBV case between then and the anchor — 174 days, 24.857 weeks — while DRC
ran a mean 489.3 confirmed cases a week over that stretch** (13 210 − 1 048 over 174 days).

Two "half events" remain in the window, both importations that crossed or originated in Uganda
and that Uganda did not confirm: the Kenya index case, who transited Kampala by road on
2 October and flew out of Entebbe on 3 October; and Nigeria's index case, who travelled from
Uganda on 3 October and was confirmed in Abuja on 20 October. ECDC's register, re-read at this
cutoff (update of 2026-12-10), still lists only Uganda (20, over), Kenya (9, last case
2026-10-20, 2 deaths and 7 recovered by 11 November) and Nigeria (1, **declared Ebola-free on
2026-12-07**) outside DRC, plus medical evacuations. **`OBS_EVENTS = 0.60`**, unchanged — the
Nigeria closure ends a chain but does not un-happen the importation.

```
Gamma(1.2, 9.0) prior on the weekly ANY hazard, updated with 0.60 events in 24.857 weeks
κ_raw = (1.2 + 0.60) / (9.0 + 24.857)                        = 0.05316 /week
incidence scaling = (452 / 489.3)^0.65                       = 0.9498
κ     = 1.15 × 0.05316 × 0.9498                              = 0.05807 /week
```

`KAPPA_UPLIFT` is **raised 1.10 → 1.15**, because the two directions no longer offset. Up: the
border-detection network deteriorated measurably inside the cutoff — **Haut-Uélé's
point-of-entry reporting completeness fell to 29.4 % (5 of 17 points) on 12 December with no
alert raised at its crossings at all**, on the South Sudan axis where Watsa and Isiro are both
active to 12-12; the national border-hygiene programme services are **non-functional in
Bas-Uélé**; **a febrile traveller's investigation and transfer were refused** at the Mangwene
point of control (Boma Mangbetu, Haut-Uélé) on 11 December; Nord-Ubangi recorded **no traveller
and no activated point** on 11 December; **Butuhe** (North Kivu / Uganda axis) is still closed
since 26 September, so that crossing has been without health control for eleven weeks, with
Avakubi and Iga-Barriere also non-functional; traveller volumes are at record levels (Ituri
163 088–167 697 a day, North Kivu ~100 000); and WHO reports **~80 % of the population of the
Nizi area displaced**. Down: 24.9 event-free weeks; Nigeria declared Ebola-free; Kenya's chain
closed; Uganda's standing entry measures (health assessment and 21-day quarantine for returnees
with a DRC travel history); screening at 96–98 % of *recorded* travellers in Ituri and North
Kivu; the IHR Emergency Committee's Temporary Recommendations of 25 November; and the DRC
incidence scaling itself (×0.950).

### 6.2 Allocation across the nine neighbours

```
λ_i ∝ pressure_i^0.65 × (movement_i × entry_restriction_i)^0.75 × detection_i × exit_leak_i ,
      normalised to κ
```

* **pressure_i** = 452 (the anchor week's national count) × a Dirichlet province share
  (concentration 120) × the share of that province's cases arising in zones adjoining neighbour
  i × a province under-ascertainment multiplier, with two floors.
  **Province centres are the §3.3 blend**, floored at 0.002 for the provinces with no new
  confirmed case in any of the three reads and renormalised:
  **North Kivu 0.573, Ituri 0.384, Haut-Uélé 0.032, Tshopo 0.004, Nord-Ubangi / Bas-Uélé /
  Sud-Ubangi 0.002 each.** Last round: North Kivu 0.523 / Ituri 0.403. **North Kivu's lead
  widens.**
  Under-ascertainment multipliers, which convert *reported* cases into **true** border pressure:
  **Ituri 1.15** (raised from 1.00: seven health zones cut off with the laboratory receiving no
  samples, burials stopped, >1 000 contacts lost, 23 of 36 health zones reporting on 12-12),
  North Kivu 1.15, **Haut-Uélé 1.70** (from 1.60: 3 of 13 laboratories, PoE 29.4 %),
  **Tshopo 1.90** (from 1.80: 46 samples over five days for one valid result, no complete
  burial on 11 or 12 December), Bas-Uélé 2.40, Nord-Ubangi 2.80, Sud-Ubangi 2.30.
  Floors: a general floor of 0.8 % of the national weekly count keeps every neighbour non-zero;
  and a province floor on weekly confirmed-case pressure for Nord-Ubangi, **cut again
  2.5 → 2.0** because ECDC carries the province at exactly 10 cumulative confirmed cases on all
  four snapshot dates and INSP records 30 days past its last confirmed case with no contact
  under follow-up and no confirmed case in care.
* **border shares**, from the active/silent zone register and §3.3:
  Uganda {**Ituri 0.22** (cut from 0.25: Mahagi's last case is 2026-12-01, Aru 11-27, Ariwara
  11-24, Tchomia 10-29, while Ituri's *new* activity — Komanda and Fataki 12-09, Lolwa 12-12,
  plus Lita, Mangala and Mongbwalu — is inland on the Mambasa/Djugu axis), **North Kivu 0.64**
  (held: Beni, Oicha, Mutwanga, Kalunguta, Vuhovi, Mabalako, Butembo and Katwa all active to
  12-12)};
  South Sudan {**Ituri 0.10** (cut from 0.11 for the same reason), Haut-Uélé 0.34, Bas-Uélé
  0.10}; **Rwanda {North Kivu 0.07}** (held: Kibirizi still the southernmost active zone);
  CAR {Bas-Uélé 0.60, Nord-Ubangi 0.85, Sud-Ubangi 0.40, Haut-Uélé 0.08, Tshopo 0.05};
  Republic of the Congo {Nord-Ubangi 0.15, Sud-Ubangi 0.40, Tshopo 0.15}; Burundi, Tanzania,
  Zambia, Angola: floor only.
* **movement_i** is measured only for Uganda (§1.1, ≈ 30 500 passengers/week, normalised to
  1.00); the other eight are corridor judgments (Rwanda 0.45, Burundi 0.27, South Sudan 0.22,
  Republic of the Congo 0.16, CAR 0.14, Tanzania 0.10, Zambia 0.08, Angola 0.08) and are flagged
  as unmeasured in §6.5.
* **entry_restriction_i** = **Uganda 0.70**, all others 1.00. Held: Uganda's measures apply at
  *formal* crossings while the documented failure mode is informal movement, and the Butuhe
  point of control on the DRC side of that axis has now been closed for eleven weeks.
* **detection_i** = P(an importation becomes an officially confirmed, reported case):
  Uganda 0.86, Rwanda 0.80, Burundi/Tanzania/Zambia 0.55, Republic of the Congo and CAR 0.50,
  Angola 0.45, South Sudan 0.35.
* **exit_leak_i** = P(an infected traveller leaves DRC undetected): CAR 0.95, Republic of the
  Congo 0.85, South Sudan 0.75, Burundi/Tanzania/Zambia/Angola 0.70, Uganda/Rwanda 0.55.
* The **sub-linear exponents** (0.65 on pressure, 0.75 on movement) stop four factors that all
  favour Uganda from putting ~95 % of the hazard on one neighbour, which would contradict WHO's
  25 November assessment that all nine land-border neighbours face "High" risk.

Resulting shares of κ: **Uganda 76.1 %** (was 74.9 %), **Rwanda 10.5 %** (10.2 %),
South Sudan 4.5 % (5.2 %), CAR 2.9 % (3.5 %), Burundi 2.0 %, Republic of the Congo 1.6 %,
Tanzania 1.0 %, Zambia 0.8 %, Angola 0.7 %. Uganda and Rwanda rise again because the province
mix moved further onto North Kivu; **South Sudan falls despite its own border surveillance
collapsing**, because Ituri's Aru-territory zones (which face South Sudan) have gone quiet and
Haut-Uélé's share of national incidence fell from 0.054 to 0.032; CAR falls on Nord-Ubangi's
third week without a confirmed case.

The exposure window opens at the **information cutoff**, not the anchor, so `+1` carries
(7 − 2)/7 = **0.714 weeks** of hazard and `+4` carries 3.714.

### 6.3 Local transmission

```
P_local(k) = Σ_{j≤k} P(first import in week j) × P_onward,i × P(onward case confirmed within k−j weeks)
P_onward : South Sudan 0.40, CAR 0.38, Rep. Congo 0.32, Uganda 0.30, Burundi 0.27,
           Rwanda 0.26, Tanzania 0.22, Zambia 0.20, Angola 0.20
confirm-by-lag : [0.03, 0.20, 0.50, 0.72]
```

Uganda's own experience calibrates `P_onward` (5 of its 20 cases were locally acquired, i.e.
0.25 of cases from 15 importations); it is held at 0.30 because the 21-day quarantine of
returnees with a DRC travel history catches part of an importation before it seeds onward cases.
Kenya calibrates in both directions: eight secondary cases from one importation, but all tested
positive while already in quarantine, so the chain stayed traceable; Nigeria produced none at
all from 44 identified contacts and has now been declared Ebola-free. ECDC's 2026-12-10
statement that secondary transmission occurred in Uganda and Kenya but not elsewhere is
consistent with these values. `P_local ≤ P_imported` is enforced path-wise and again on the
rounded CSV values.

### 6.4 ANY_NEIGHBOUR and the dependence assumption

The nine hazards share **one common lognormal factor** ζ ~ LN(−σ²/2, σ²) with
`SHARED_FACTOR_LOG_SD = 0.45`, applied to every neighbour's λ before the exponential. The
justification is that the nine are driven by the same unobserved things — DRC incidence and its
true-vs-reported gap, regional mobility, the regional screening posture, and a single WHO risk
classification that applies the same obligations to all nine — so they are positively dependent,
and a product of independent survivals would overstate the probability that *at least one*
neighbour sees a case. The factor is lognormal rather than a common Poisson shock because the
uncertainty it represents is multiplicative on the hazard. The result sits strictly inside
`max_i p_i ≤ ANY ≤ min(1, Σ_i p_i)`, checked on the **rounded** CSV values in `_validate.py`:

```
imported_case      max 0.031 / 0.072 / 0.112 / 0.149
                   ANY 0.040 / 0.094 / 0.143 / 0.190
                   Σ   0.043 / 0.096 / 0.148 / 0.199
local_transmission max 0.001 / 0.002 / 0.007 / 0.016
                   ANY 0.001 / 0.003 / 0.010 / 0.021
                   Σ   0.009 / 0.010 / 0.015 / 0.025
```

### 6.5 Result and the drivers I could not assess

| neighbour | imported_case +1 · +2 · +3 · +4 | local_transmission +1 · +2 · +3 · +4 |
|---|---|---|
| **Uganda** | **0.031 · 0.072 · 0.112 · 0.149** | 0.001 · 0.002 · 0.007 · 0.016 |
| Rwanda | 0.004 · 0.010 · 0.016 · 0.022 | 0.001 · 0.001 · 0.001 · 0.002 |
| South Sudan | 0.002 · 0.004 · 0.007 · 0.010 | 0.001 · 0.001 · 0.001 · 0.001 |
| Central African Republic | 0.001 · 0.003 · 0.004 · 0.006 | 0.001 · 0.001 · 0.001 · 0.001 |
| Burundi | 0.001 · 0.002 · 0.003 · 0.004 | 0.001 · 0.001 · 0.001 · 0.001 |
| Republic of the Congo | 0.001 · 0.002 · 0.002 · 0.003 | 0.001 · 0.001 · 0.001 · 0.001 |
| Tanzania | 0.001 · 0.001 · 0.002 · 0.002 | 0.001 · 0.001 · 0.001 · 0.001 |
| Zambia | 0.001 · 0.001 · 0.001 · 0.002 | 0.001 · 0.001 · 0.001 · 0.001 |
| Angola | 0.001 · 0.001 · 0.001 · 0.001 | 0.001 · 0.001 · 0.001 · 0.001 |
| **ANY_NEIGHBOUR** | **0.040 · 0.094 · 0.143 · 0.190** | **0.001 · 0.003 · 0.010 · 0.021** |

No probability is written below 0.001: impossibility is never asserted. ANY_NEIGHBOUR imported
at `+4` rises 0.184 → **0.190** on last round: κ moved 0.0561 → 0.0581 because the uplift went
1.10 → 1.15 on the border-surveillance deterioration, which more than offsets the extra
event-free week (κ_raw 0.0548 → 0.0532) and the incidence scaling's small improvement
(0.931 → 0.950). Within that total, **Uganda holds more of the mass than ever** (76.1 % of κ),
for the same reason as last round: North Kivu is the leading province for incidence and it
carries the two busiest measured crossings. **South Sudan falls** (0.011 → 0.010) even though
its facing border surveillance collapsed, because the DRC-side pressure on that axis fell more
(Haut-Uélé 0.054 → 0.032 of national incidence, Aru territory quiet since 11-27) — the trade-off
is stated explicitly here because it runs against the headline. **CAR falls again** (0.007 →
0.006) on Nord-Ubangi's third week without a new confirmed case.

**Drivers I could not assess.** (i) Cross-border passenger volumes for the eight neighbours
other than Uganda — the repository's only measured table is DRC→Uganda, so those eight movement
weights are judgments informed only by refugee *stocks*, which are not crossing *flows*;
(ii) informal and river crossings generally, and the Ubangi crossings facing CAR and Republic of
the Congo in particular; (iii) each neighbour's *current* screening and laboratory readiness as
a coverage rate — the WHO grouping of 25 November assigns all nine the same label and publishes
no indicator behind it; (iv) how much of Uganda's formal-crossing restriction is displaced into
informal crossings rather than suppressed — the single biggest uncertainty in the 0.70 entry
factor, and one that the eleven-week closure of the Butuhe control point on the DRC side makes
harder, not easier, to judge; (v) the incubation state of any traveller already across a border
at the cutoff; (vi) whether Nigeria's index case was infected in Uganda or in DRC, which is why
that event counts as a fraction; (vii) **where the ~80 % of the Nizi population displaced by the
December fighting have gone** — the reports give no destination breakdown, and Nizi is inland in
Djugu territory, so whether that displacement moves toward the Uganda border (Mahagi/Goli) or
toward Bunia is unknown and is the largest single unquantified driver this round; and (viii)
what proportion of the 163 088 daily Ituri travellers and ~100 000 daily North Kivu travellers
cross at the three non-functional control points.

---

## 7. Deliverable 3.4 — Underreporting (present-state nowcast at the anchor 2026-12-12)

`forecasts/all/underreporting/2026-12-15_full.csv` — 6 rows. The quantity is the share of true
cases (by symptom onset) and true deaths (by date of death) **up to 2026-12-12** that is
**never** reported as confirmed. Reports still pending are not underreporting; they are §8.

### 7.1 Deaths: community-death arithmetic, with the excess-mortality floor

```
r_D = f_f · q_f + (1 − f_f) · q_c
```

* `f_f` = share of **true** deaths occurring in care, **N(0.200, 0.045)** truncated [0.08, 0.36],
  **HELD**. The *reported* facility share over the seven daily splits of the anchor week rose to
  **109 of 266 (41.0 %)** from 36.8 %, which taken alone would argue for raising `f_f`. It is
  not raised, because the same week's operational record says that rise is community deaths
  being **missed**, not a change in where people die: burials stopped entirely in the cut-off
  Ituri zones, North Kivu postponed 76 and 78 death alerts to the following day, Tshopo achieved
  no complete burial on either 11 or 12 December. The arithmetic of the two branches is
  explicit: with q_f = 0.93, a reported community share of 0.590 is reached either at
  f_f ≈ 0.230 with q_c held at 0.400, or at q_c ≈ 0.334 with f_f held at 0.200. The evidence
  points at the second branch, so the move is made in `q_c`.
* `q_f` = P(a death in care is reported as a confirmed death), N(0.930, 0.040), held.
* `q_c` = P(a community death becomes a confirmed death — alert raised **and** body swabbed
  **and** result returned), **N(0.375, 0.150)** truncated [0.10, 0.90], **cut from 0.400**.
  Evidence, all dated inside the cutoff: safe and dignified burials **stopped** in the cut-off
  Ituri health zones (WHO, 12-08); North Kivu carried out 57 burials against 80 alerts (71.3 %)
  on 11 December and 59 against 72 new plus 76 carried over on 12 December, swabbing 68 then 58
  bodies with four sampling failures and failing to secure three bodies at Musienene and
  Kalunguta on a body-bag refusal; Ituri carried out 62 of 108 alerts (57.4 %) on 10 December,
  67 of 83 on 11 December and 50 of 67 (74.6 %) on 12 December with 8–16 sampling failures;
  Tshopo took one swab of 17 burial alerts on 11 December and three of 12 on 12 December with
  **no complete burial on either day**; Haut-Uélé lost a body taken away before the team
  arrived; five lifeless bodies were intercepted at Ituri's points of control on 8 December with
  no swab taken; and a body at the PK15 control point in Tshopo could not be intercepted because
  the taxi drivers refused to collaborate.
* The draws are re-weighted by a Gaussian likelihood on the **observed community share of
  reported deaths**, centred **0.590** with sd **0.052** (last round 0.632 ± 0.050). The datum
  is 157 of the 266 confirmed deaths of 6–12 December — **seven** daily splits covering the
  whole anchor week. The sd is widened slightly rather than tightened on the extra day, because
  part of the fall from 0.632 is a detection failure that the mapping from this datum to
  (f_f, q_c) cannot separate. Africa CDC's November statement that **more than 65 %** of deaths
  occur in the community outside health centres sits *above* the observed 0.590, which is itself
  weak corroboration of the "community deaths are being missed" reading.
* A soft one-sided likelihood on `r_D`, box **[0.36, 1.00]** with softness 0.050 and weight
  **0.35**, from the Reuters satellite-cemetery analysis (Bunia excess deaths >1 000 in early
  November against an official Bunia Ebola toll of 707, i.e. an under-ascertainment factor of at
  most **1.41** and a death reporting rate of at least **0.707** *in Bunia*). It is weighted down
  and applied as a national floor at 0.36 rather than at 0.707 for two stated reasons: excess
  deaths include indirect mortality, and Bunia is the best-covered zone in the country.

Weighted posterior medians: f_f **0.210**, q_c **0.368**, q_f **0.931**, modelled community
share of reported deaths **0.598** (against the 0.590 datum). **`reporting_rate` for deaths
lands at 0.487**, against 0.511 last round. Effective sample size of the weighted posterior:
**159 926 of 400 000**.

### 7.2 Cases: CFR triangulation, then the direct statements and two model-based anchors

```
r_C = r_D × CFR_true / CFR_reported
```

* `CFR_reported` is the **eventual** reported CFR among reported cases, approximated as
  deaths(anchor) ÷ cases(anchor − L) with L ~ U{8,…,16} days. The crude same-day ratio
  6 598 ÷ 13 210 = **0.4995** understates it (deaths are still pending among recent cases); the
  resolved-case ratio 6 598 ÷ (6 598 + 3 721) = **0.6394** overstates it (recoveries are reported
  late). The lag grid runs **0.5208 (L = 8) to 0.5419 (L = 16)**, median **0.5310** — up from
  0.5297 last round, the same gentle ratio drift §3.3 locates in the province mix.
* `CFR_true` is the true **population** case fatality, N(0.395, 0.072) truncated [0.25, 0.58],
  **held**, spanning the literature anchors that disagree by ~13 points: EClinicalMedicine's
  meta-analysed historical BDBV CFR of **32.8 % (95 % CI 25.8–40.2)** — an *ascertained* CFR and
  therefore an upper bound on a true population CFR — the BMC/CDC benchmark range of
  **25–51 %**, and the modelled infection fatality ratio **0.46**. Weighted posterior median
  **0.395**. *Tension stated:* the epiforecasts posterior puts the outbreak CFR at 0.49–0.55
  (30 % CrI), which is a deaths-per-*infection* quantity and sits above my whole prior; I do not
  move the prior for it because it is estimated jointly with the very ascertainment quantity it
  would be used to pin down. A second tension is new: the UNICEF figures reported on 2026-12-10
  (CFR 71 % among under-5s against 45 % among adults, ~3 800 children infected and ~2 300 deaths
  under 18) are *reported* CFRs with the same ascertainment problem and are not used to move
  `CFR_true`; they are noted because they show the national reported CFR is an average over very
  unequal strata.
* Four likelihoods are then applied to `r_C` directly:
  (a) Gaussian centred **0.333**, sd **0.080** — Africa CDC's "30 to 40 percent detected" and
  AP's "only about a third";
  (b) a soft box on **[0.25, 0.50]**, softness 0.055, weight **0.55** — WHO's "two to four times";
  (c) a soft box on **[0.334, 0.698]**, softness 0.070, weight **0.42** (cut from 0.50) — the
  epiforecasts 90 % credible interval of 17 228–36 013 cumulative infections against **12 021**
  laboratory-confirmed cases in the same data (`_externals.py` asserts that this denominator
  equals the in-repo series at 2026-11-24, which it does); the cut is for staleness, the page's
  data now stopping 18 days before the anchor;
  (d) a soft box on **[0.45, 0.48]**, softness 0.065, weight **0.22** (cut from 0.28) — Imperial
  College London / INRB, via the WHO Member State deck of 2026-11-11, estimating **46 %
  (45–48 %)** of infections detected nationally; down-weighted because its quantity is a share of
  *infections*, it publishes no method, and its read is now five weeks old.
* The community-death datum, the `r_D` floor and the four `r_C` likelihoods are evidence about
  the **same draw**, so a single joint weight is applied and **both metrics are read off the same
  weighted posterior**. That makes r_D ÷ r_C = CFR_reported ÷ CFR_true hold by construction:
  **1.3534 against 0.5310 ÷ 0.3946 = 1.3457**, the 0.6 % gap being the separate weighted
  quantiles of two correlated quantities.

### 7.3 Result

| metric | quantity | lo90 | lo50 | **median** | hi50 | hi90 |
|---|---|---|---|---|---|---|
| cases | reporting_rate | 0.276 | 0.324 | **0.360** | 0.397 | 0.453 |
| cases | underreporting_rate | 0.547 | 0.603 | **0.640** | 0.676 | 0.724 |
| cases | underreporting_factor | 2.21 | 2.52 | **2.78** | 3.09 | 3.62 |
| deaths | reporting_rate | 0.373 | 0.439 | **0.487** | 0.538 | 0.615 |
| deaths | underreporting_rate | 0.385 | 0.462 | **0.513** | 0.561 | 0.627 |
| deaths | underreporting_factor | 1.63 | 1.86 | **2.05** | 2.28 | 2.68 |

The three quantities are monotone transforms of **one** distribution:
`underreporting_rate = 1 − reporting_rate` and `underreporting_factor = 1 / reporting_rate`,
with the bounds swapped (the lo90 of the rate maps from the hi90 of the reporting rate).
Checked at all 19 levels in `_validate.py`.

Implied at the anchor: **≈ 36 700 true cases** against 13 210 reported, **≈ 13 500 true deaths**
against 6 598 reported, an implied true cumulative CFR of **0.369** — inside the
EClinicalMedicine 95 % CI (0.258–0.402) and well below the ascertained 0.500.

**Both rates fall this round** — cases 0.372 → **0.360**, deaths 0.511 → **0.487** — reversing
the gentle improvement of the previous three rounds. The whole of the move traces to one named
parameter, `q_c` (0.400 → 0.375), and that parameter moved because community-death
ascertainment measurably deteriorated: burials stopped in seven Ituri health zones, two
provinces completed essentially no post-mortem swabbing, and the reported community share of
deaths fell while the operational indicators behind it got worse rather than better. The case
rate follows the death rate through the CFR identity, damped by the four external likelihoods,
none of whose sources moved inside this cutoff. My case hi90 of 0.453 still overlaps the
epiforecasts 30 % interval for the case reporting rate (0.448–0.534) only at its bottom edge;
my median remains the lower of the two, for the three stated reasons: its quantity is infections
rather than symptomatic cases; the direct agency statements all sit at 2.5–4×; and the in-repo
laboratory evidence points the same way — North Kivu's samples from deaths ran 15.6–23.1 %
positive at the end of the anchor week against 6.7–9.5 % among new samples from the living, the
signature of survivors going unascertained, which is exactly what makes r_C < r_D.

### 7.4 Signals I could not assess

(i) No serological or capture–recapture study of this outbreak exists in the repository, so
there is no direct estimate of unascertained infections; (ii) `national_cumulative_suspected_cases`
has been blank since early August, so "suspected cases never tested" cannot be quantified
nationally — only the daily alert-investigation lines exist, and in the anchor week South Kivu
was absent from the national alert table on 8 and 9 December while Bas-Uélé, Nord-Ubangi and
Sud-Ubangi carried contact indicators as "not available" throughout; (iii) the UNICEF age split
is reported without denominators by age, so differential ascertainment by age cannot be
estimated from it even though it shows the strata are very unequal; (iv) **what share of the
seven cut-off Ituri health zones' cases and deaths will ever be recovered** — the single
largest unassessable quantity this round, and the one that decides whether this week's events
belong in 3.4 or in 3.5; the repository contains nothing that separates them, which is why
`DISRUPT_CATCHUP` is set at 0.45 in §4.5 and why `q_c` is cut only part of the way toward what
the raw community-share datum would imply; (v) care-seeking avoidance is documented
qualitatively (rumours that the agents seek money, that the water is contaminated and that the
disease does not exist, relayed by returning travellers in Tshopo on 12 December; discharges
without medical advice in Ituri on 11 and 12 December; a confirmed case who absconded from
Viadana by 8 December) but never with a denominator; (vi) the Reuters excess-mortality analysis
cannot be decomposed into direct and indirect mortality, which is why it enters only as a soft
floor; (vii) the 493 Ituri deaths unattributed to any health zone are inside the national total
and so do not bear on the national reporting rate, but they do mean the provincial
decomposition used in §3.3 and §6.2 carries an unquantified error.

---

## 8. Deliverable 3.5 — Late reporting (cohort week 2026-12-07 → 2026-12-13)

`forecasts/all/future_underreporting/2026-12-15_full.csv` — 18 rows.
`current_week_ending = 2026-12-13`, the latest Sunday on or before the forecast date. **The
cohort week ends one day after the anchor** (§0.1): the series stops at 2026-12-12. That does
not bias these fractions, because every quantity here is a *fraction of the cohort* produced by
the delay model and the within-week onset geometry — no observed count for the cohort week
enters the calculation. It does mean the right-truncation is measured to 2026-12-13, so the
first day of the cohort has 6 days of exposure to reporting and the last has 0.

The cohort is the cases (by symptom onset) and deaths (by date of death) of those seven days
**that will eventually be reported as confirmed** — the recoverable delay only. What never
arrives is §7; the two partition the missing reports with no overlap.

### 8.1 Delay model

**Cases** — a four-component gamma mixture of onset → appearance as a confirmed case:

| component | share | mean (d) | sd (d) | what it is |
|---|---|---|---|---|
| fast | **0.175 ± 0.06** | 4.5 | 2.5 | already a listed contact under follow-up |
| mid | remainder | **8.5** | 4.0 | community alert → investigation → sampling → laboratory |
| slow | **0.27 ± 0.07** | 15.0 | 8.0 | detected only at or after death, or retrospectively |
| reconciliation | 0.05 ± 0.025 | 26.0 | 14.0 | added only at a later data reconciliation |

The *fast* share is **cut 0.19 → 0.175**: WHO reports **more than 1 000 contacts lost to
follow-up** in the cut-off Ituri zones, Africa CDC puts **more than 80 %** of new cases as
arising outside known contact lists, and the two provinces that now generate ~96 % of
confirmations run the weakest follow-up (North Kivu 76.5–78.8 %). The cut is small because the
national contact denominator recovered from 28 319 to 31 353 and the national follow-up rate to
82.0 %, with Ituri at 90.7–93.0 % and Tshopo at 95.6–96.0 %.
The *mid* mean is **raised 8.2 → 8.5 d**: the laboratory leg is sound where the cases are
(North Kivu analysed 290 of 290, 299 of 301 and 300 of 306 samples on 8, 9 and 12 December;
Ituri tested all 206 and all 259 received on 10 and 11 December) but blocked in the periphery
and in the cut-off zones — Tshopo collected 46 samples over 7–11 December for **one** analysed
with a valid result, Bas-Uélé carried 36 samples in transit between the health-zone offices and
the laboratory with none analysed on 11 December, and the laboratory serving the cut-off Ituri
zones received no samples at all.
The *slow* share is **raised 0.25 → 0.27**: the post-mortem-versus-living positivity gap
persists and widened at the end of the cohort week — North Kivu 23.1 % on 52 post-mortem swabs
against 6.7 % on 194 new samples from the living on 12 December, 15.6 % vs 9.5 % on 11 December
and 36.8 % vs 11 % on 9 December.
Each component mean carries a lognormal multiplier with log sd **0.30** (raised from 0.27)
because the dispersion of province-level delay is larger with seven health zones cut off,
Haut-Uélé's point-of-entry reporting at 29.4 % and only 23 of Ituri's 36 health zones reporting
to the surveillance pillar on 12 December.

**Deaths** — three components: fast **0.38 ± 0.08** (mean 1.5 d — the person was already a
confirmed case or died in a treatment centre), slow (mean **5.9 d**, raised from 5.5 — a
community death needing a post-mortem swab, transport and confirmation), reconciliation
**0.06** (mean 26 d). The fast share rises from 0.36 because deaths inside treatment centres
were **109 of the 266 confirmed deaths of 6–12 December (41.0 %)**, seven daily splits covering
the whole anchor week, against 92 of 250 (36.8 %) last round; the move is deliberately smaller
than the datum implies because part of the rise is community deaths going unascertained, which
is a §7 effect rather than a speed effect. The slow mean rises because the burial queue
lengthened: North Kivu postponed 76 then 78 alerts to the following day on 10 and 12 December
and carried 76 over into 12 December; Ituri carried 23 alerts over into 11 December and
postponed eight into 13 December; Tshopo achieved no complete burial on 11 or 12 December.

Within-week onsets are assumed uniform across the seven days (the curve is nearly flat), so a
case with onset on day *j* has (6 − j) days to the cohort week end. Median mean delay:
**cases 10.24 days, deaths 5.30 days** (9.94 and 5.18 last round — both slower, for the reasons
above).

### 8.2 Result (medians; 90 % intervals in brackets)

| metric | quantity | h | median |
|---|---|---|---|
| cases | unreported_this_week | 0 | **0.863** [0.762 – 0.929] |
| cases | late_report_fraction | +1 | **0.477** [0.334 – 0.575] |
| cases | late_report_fraction | +2 | 0.236 [0.129 – 0.326] |
| cases | late_report_fraction | +3 | 0.081 [0.035 – 0.156] |
| cases | late_report_fraction | +4 | 0.032 [0.010 – 0.071] |
| cases | still_unreported_fraction | +1 | **0.382** [0.217 – 0.580] |
| cases | still_unreported_fraction | +2 | 0.145 [0.058 – 0.288] |
| cases | still_unreported_fraction | +3 | 0.060 [0.018 – 0.154] |
| cases | still_unreported_fraction | +4 | **0.027** [0.005 – 0.085] |
| deaths | unreported_this_week | 0 | **0.566** [0.441 – 0.688] |
| deaths | late_report_fraction | +1 | **0.430** [0.351 – 0.497] |
| deaths | late_report_fraction | +2 | 0.077 [0.021 – 0.175] |
| deaths | late_report_fraction | +3 | 0.019 [0.006 – 0.057] |
| deaths | late_report_fraction | +4 | 0.011 [0.002 – 0.022] |
| deaths | still_unreported_fraction | +1 | **0.125** [0.047 – 0.272] |
| deaths | still_unreported_fraction | +2 | 0.049 [0.013 – 0.108] |
| deaths | still_unreported_fraction | +3 | 0.026 [0.004 – 0.066] |
| deaths | still_unreported_fraction | +4 | **0.015** [0.001 – 0.047] |

The identities `unreported_this_week = Σ late_report_+k + still_unreported_+4` and
`still_unreported_+k = unreported_this_week − Σ_{j≤k} late_report_+j` hold **exactly on every
scenario** (maximum path-wise residual 4.8 × 10⁻¹⁶, printed by `_underreporting.py`). Quantiles
are then taken of the scenarios, so at the median level the first identity is off by **+0.009
(cases)** and **+0.015 (deaths)** — expected, and reported rather than papered over. At every
quantile level `still_unreported` is non-increasing in k and ≤ `unreported_this_week`; enforced
in the writer and checked in `_validate.py`.

### 8.3 Reading

Deaths backfill about twice as fast as cases (mean delay 5.30 d vs 10.24 d) and start from a
much lower right-truncation (0.566 vs 0.863), because a large share of deaths belong to people
who were already confirmed cases or who died inside a treatment centre, whereas a case must
first be found. By `+4`, **97.3 % of the cases that will *ever* be reported and 98.5 % of such
deaths have arrived** — a share of the *eventually reported* cohort, not of the true cohort
(§9.3). Against last round, both metrics are marginally **slower** at the week end (cases
0.853 → 0.863, deaths 0.555 → 0.566) and both have a longer `+1` tail (cases
still_unreported +1 0.364 → 0.382, deaths 0.120 → 0.125), which is the direct consequence of
the periphery's laboratory backlogs and the lengthened burial queue.

**Signals I could not assess.** (i) The repository contains no line list, so the delay
distribution cannot be estimated from onset-to-report pairs — it is built from the component
structure above and the operational evidence, not fitted; (ii) no reporting-delay distribution
is published for this outbreak by INSP or WHO; (iii) the reconciliation component's share rests
on three observed events plus ECDC's standing harmonisation note and the live Ituri/Tshopo
reconciliation; (iv) **whether the seven cut-off Ituri health zones produce a catch-up release
or a permanent loss is genuinely unknown**, and is handled in §4.5 as a 45 % catch-up rather
than being pushed into the delay distribution — if access does not return inside the window,
part of what 3.5 counts as merely late belongs in 3.4 instead; (v) how many of the >1 000
contacts lost to follow-up will later surface as community cases or swabbed community deaths
rather than never; (vi) the cohort week's own counts are one day short of complete, so no
empirical check of `unreported_this_week` against a later revision of this week is possible at
this cutoff; (vii) whether the end-of-year holidays lengthen the delay as well as suppressing
the count — §4.5 prices a notification gap but 3.5's component means are not moved for it,
because there is no in-repo precedent (the series starts in May 2026).

---

## 9. Cross-deliverable coherence (Step 4)

### 9.1 Numbers ↔ turning points

They come from **one** object: the 400 000-path predictive distribution in `_model.py`. The
Numbers quantiles and the regime probabilities are computed in the same run from the same
`wc_adj` / `wd_adj` arrays; no path is classified by its median. The consistency is visible in
the published numbers: the median weekly rate ÷ `W_now` is 0.965, 0.971, 0.997, 1.000 for cases
and 0.952, 0.943, 0.969, 0.976 for deaths, all comfortably inside the `continued_trend` bands
(−12.3 %…+13.0 % at `+1` for cases, −14.9 %…+9.7 % for deaths), which is why `continued_trend`
is the modal regime at every horizon for both metrics. The non-monotonicity in the cases'
`peak_decline` (0.18, 0.18, 0.14, 0.17) is the `DISRUPT` + `HOLIDAY` suppression at `+1`–`+2`
and its catch-up at `+3`, read off the same reporting multiplier that produces the Numbers'
window means 0.971, 0.981, 1.012, 1.018 — the two deliverables cannot disagree about it because
they share the array.

### 9.2 Numbers ↔ underreporting

The Numbers forecast **reported** counts, so ascertainment enters them only through *change* in
reporting over the window, not through its level. **I assume stable ascertainment**:
`ASCERT_DRIFT_MEAN_DAY = 0` with a symmetric ±2.0 %/wk band at 1 sd (§4.7). The nowcast in §7 is
therefore a statement about the *level* of ascertainment (cases 0.360, deaths 0.487) that is
held constant inside the four weeks, not a correction applied to the Numbers. The one-off
reporting departures from that steady state are carried explicitly and separately in §4.5
(`DISRUPT`, `HOLIDAY`, backlog, mortality reconciliation), not inside the ascertainment drift,
so the two are not double-counted.

The **reported death-to-case relationship is kept consistent with the different ascertainment of
the two metrics**. The model's median reported death:case ratio over the window is 0.591 →
0.584, against the anchor week's 0.589, the realised four-week 0.562 and the province-mix 0.583.
Those reported ratios are an *ascertainment-weighted* quantity: with r_C = 0.360 and
r_D = 0.487, the implied **true** weekly death:case ratio is 0.562 × (0.360 ÷ 0.487) = **0.415**
— and §7 independently reports an implied true cumulative CFR of **0.369** on the cumulative
totals. The 12 % gap between the two is the same fact as §3.3: the *weekly* ratio has been
drifting up with the province mix while the *cumulative* ratio still carries the whole epidemic,
so the current-week true ratio should sit above the cumulative one. Both sit inside the
`CFR_true` prior's support (0.25–0.58), and the weekly figure sits just above the posterior
`CFR_true` median of 0.395, which is the right side for a week whose mix is tilted toward the
province with the highest fatality. Holding both reporting rates fixed is what makes the
reported ratio stable in the forecast; had I let case ascertainment improve inside the window,
the reported ratio would have had to fall faster than the OU reversion already does, and the
data do not show that.

One asymmetry is worth stating because it runs the other way: §7 *lowered* both reporting rates
this round on the Ituri access cut-off, while §4 holds ascertainment stable inside the window.
These are consistent because §7 is a statement about the stock of cases and deaths **up to**
2026-12-12 — which already contains the degraded week — whereas §4's drift is about further
*change* from here, and the §4.5 `DISRUPT` term is precisely where the possibility of further
degradation inside the window is priced.

### 9.3 Late reporting ↔ underreporting

The two partition the missing reports: §7 covers reports that never arrive, §8 the delay among
reports that do. Assuming the cohort's ascertainment matches §7, the implied share of the cohort
week's **true** cases and deaths reported by `+k` is `reporting_rate × (1 − still_unreported_+k)`
(`_underreporting.json → cohort_true_reported_by_k`):

| +k | cases | deaths |
|---|---|---|
| +1 | 0.360 × (1 − 0.382) = **0.222** | 0.487 × (1 − 0.125) = **0.426** |
| +2 | 0.360 × (1 − 0.145) = **0.308** | 0.487 × (1 − 0.049) = **0.463** |
| +3 | 0.360 × (1 − 0.060) = **0.338** | 0.487 × (1 − 0.026) = **0.474** |
| +4 | 0.360 × (1 − 0.027) = **0.350** | 0.487 × (1 − 0.015) = **0.480** |

These are plausible and internally consistent: each converges from below to its all-time
reporting rate (0.360 and 0.487) without crossing it, the convergence is faster for deaths (by
`+2` the cohort's deaths are at 95 % of the long-run rate, cases at 86 %), and the `+1` values
are low in the right way — a week after its own end, only about **22 %** of the cohort's true
cases and **43 %** of its true deaths are on the books. The deaths figure at `+1` (0.426) is
1.92 × the cases figure (0.222), close to the ratio that the mean delays (5.30 d vs 10.24 d) and
the truncations (0.566 vs 0.863) express. `_validate.py` checks at every horizon that the bridge
value is strictly positive and strictly below the all-time rate.

The two deliverables also move **in the same direction** this round, which is the coherence test
that matters: the Ituri cut-off made §7's `q_c` worse *and* §8's delays longer, because the same
event — burials stopped, no samples reaching the laboratory, contacts lost — both destroys some
reports permanently and delays others. The split between the two is the quantity §7.4(iv) and
§8.3(iv) both flag as unassessable, and `DISRUPT_CATCHUP = 0.45` in §4.5 is the one number that
expresses it.

### 9.4 Late reporting ↔ numbers

Late reports arriving inside the horizon intervals are part of the reported counts in §4. The two
are kept consistent in three places. (i) The §8 delay distribution describes the *steady state*
that the §4 level estimate `L0` already embodies: `L0` is fitted on reported increments, which
are themselves the convolution of true onsets with that delay, so **no extra backlog is added on
top** — doing so would double-count. (ii) What §4 adds beyond the steady state is only the
**departures** from it: the `DISRUPT` suppression of 5.5 % with 45 % catch-up, the `HOLIDAY`
3 % gap with 60 % catch-up, the 22 % backlog release and the 9 % mortality reconciliation; the
mean weekly reporting multiplier of 0.971, 0.981, 1.012, 1.018 is the whole of that departure.
(iii) **The week's movement is read in the light of §8.** There is no recent *dip* to explain
this round — the case week rose 440 → 452 — but there is an obvious candidate for a *future*
dip, and §8 is what says how much of it would be recoverable. The laboratory line says the
bottleneck is not national throughput (North Kivu analysed 290/290, 299/301 and 300/306; Ituri
tested everything received) but two specific, countable queues: Tshopo's 45 unanalysed samples
and Bas-Uélé's 36 in transit. Those are *delay*, and §8 prices them by raising the mid mean to
8.5 d; the cut-off Ituri zones, where no sample is collected at all, are *loss*, and §7 prices
them by cutting `q_c` and (through the CFR identity) `r_C`. `P_BACKLOG` is raised to 0.22
precisely because the two literal queues exist and are described as a transit problem rather
than a capacity problem. Symmetrically, the −3.6 % fall in deaths is **not** attributed to a
backlog or to improved ascertainment: the province tables locate it in the ratio reverting
toward its mix-implied value (§3.3), and the community share moved the wrong way for an
ascertainment-improvement story.

### 9.5 Spillover ↔ the rest

Same anchor (2026-12-12), same anchor-week national count (452, asserted equal in
`_validate.py`), same province read. The DRC trajectory enters each neighbour's probability in
three explicit places:

1. **Through κ.** The national incidence scaling `(452 / 489.3)^0.65 = 0.950` is taken from the
   same anchor week that sets `L0` in §4, so the anchor week's 7.6 % shortfall against the
   event-free-period mean is a 5.0 % cut in the total spillover hazard — smaller than last
   round's 6.9 % cut, which is the direct consequence of the case week recovering from 440 to
   452 in §3.1. The probabilities in §6 are conditioned on today's incidence, not on the
   forecast distribution — a deliberate simplification, since the hazard is dominated by the
   event-free base rate (24.9 weeks, 0.6 events) rather than by week-to-week incidence. The
   `reacceleration` probability of 0.16 at `+4` in §5 would push κ up in the following rounds;
   a `peak_decline` would push it down.
2. **Through the province split — the same measured split in both deliverables.** The blend of
   the ECDC province tables and the in-repo INSP laboratory line that gives North Kivu 0.576 of
   the anchor week's cases is what sets `rho_bar` in §4.4 (through the province death:case
   ratios) *and* what sets the Dirichlet centres in §6.2. There is no second, separately judged
   geography. North Kivu's rise feeds Uganda's pressure directly (its border share there, 0.64,
   is the largest single term in the model) and Rwanda's through Kibirizi; Ituri's fall pulls
   the other way and is **no longer offset** by its border zones, since Mahagi, Aru and Ariwara
   have all gone quiet while the new activity is inland — which is why Ituri's Uganda border
   share is cut 0.25 → 0.22 even as its under-ascertainment multiplier rises 1.00 → 1.15.
3. **Through the zone-level read that §3.3 and §5.1 share.** Uganda's probability is carried
   mainly by the Mutwanga–Beni–Oicha–Butembo–Katwa corridor (the two largest measured crossings,
   Busunga 9 158 and Mpondwe 7 326 passengers a week, with the Butuhe control point on that axis
   closed for eleven weeks), not by Tchomia (quiet since 2026-10-29) or by Mahagi. The
   `reacceleration` probability of 0.16 at `+4` for cases is, geographically, mostly a statement
   about Beni and about the Ituri areas WHO expects to surge — and the Beni axis **is** a border
   axis, which is why Uganda's share of κ rose again.

Finally, §7's underreporting feeds §6 through the province under-ascertainment multipliers
(Ituri and North Kivu 1.15 up to Nord-Ubangi 2.80), whose province-weighted average is **1.18** —
higher than last round's 1.09, in the same direction as §7's national reporting rate falling
from 0.372 to 0.360, and deliberately highest where §7's own evidence of ascertainment failure
is strongest (Haut-Uélé's 3-of-13 laboratories and 29.4 % point-of-entry completeness, Tshopo's
one-valid-result week, the cut-off Ituri zones).

---

## 10. What changed this round, and why — summary

| | 2026-12-08 | **2026-12-15** | why |
|---|---|---|---|
| anchor | 12-05: 12 758 / 6 332 | **12-12: 13 210 / 6 598** | seven more days; the anchor is again a Saturday |
| anchor-week counts | 440 / 276 | **452 / 266** | cases +2.7 %, deaths −3.6 % |
| anchor-week ratio | 0.627 | **0.589** | the spike unwound onto the province mix |
| previous `+1`, scored | cases 392 vs 391 (pct 50.5); deaths 250 vs 203 (pct 94.0) | **cases 452 vs 439 (pct 59.6); deaths 266 vs 256 (pct 63.1)** | the `rho_bar` repair held |
| province split (incidence) | NK 0.540 / Ituri 0.389 (ECDC only) | **NK 0.576 / Ituri 0.387 (ECDC × 2 + INSP laboratory line)** | three estimators, one covering the anchor week itself |
| mix-implied ratio vs observed | 0.546 vs 0.627 (gap 15 %) | **0.583 vs 0.589 (gap 1 %)** | the mix now explains the ratio in full |
| `rho_bar` | 0.5439 | **0.5655** | all three inputs refreshed; structure held |
| `RHO_BAR_SD` | 0.065 | **0.055** (computed 0.0448, widened for coverage) | U_deaths fell 0.0805 → 0.0585 |
| ρ drift damping | 0.40 (→ +0.44 %/wk) | **0.30** (→ **+0.61 %/wk**) | the raw mix shift nearly doubled, part of it a reporting effect |
| central growth, cases | −0.61 %/wk | **−0.41 %/wk** | the effect pair tilts up |
| Rt proxy | 0.987 | **0.991** | |
| effect pair | control 0.50 / resurgence 0.44 | **control 0.40 / resurgence 0.55** | WHO expects a surge in the cut-off Ituri areas; North Kivu's beds filled |
| `DISRUPT` | 0.57 × 4.5 % | **0.62 × 5.5 %** | seven Ituri health zones cut off; Haut-Uélé PoE 29.4 %; Tshopo one valid result in five days |
| new `HOLIDAY` term | — | **0.30 × 3 %** in `+2`/`+3` | 25 Dec and 1 Jan fall inside the window |
| `P_HARMON_STEP` | 0.07 | **0.09** | Ituri/Tshopo database reconciliation under way; 493 Ituri deaths unattributed |
| `+4` new cases median | 446 (to 01-03) | **449 (to 01-10)**; 448 at 01-03 | +0.4 % for the same week |
| `+4` new deaths median | 250 (to 01-03) | **263 (to 01-10)**; 261 at 01-03 | +4.4 % for the same week, on the higher ρ̄ |
| `U_cases` / `U_deaths` | 0.048 / 0.081 | **0.048 / 0.059** | the two metrics converged |
| `continued_trend`, cases `+1` | 0.72 | **0.71** | |
| `reacceleration`, cases `+4` | 0.15 | **0.16** | the effect pair and a larger regime step |
| `reacceleration`, deaths `+4` | 0.12 | **0.17** | ρ₀ and ρ̄ converged, so a rebound is nearer |
| ANY_NEIGHBOUR imported `+4` | 0.184 | **0.190** | κ uplift 1.10 → 1.15 on the border-surveillance collapse |
| Uganda share of κ | 74.9 % | **76.1 %** | the mix moved further onto North Kivu |
| South Sudan imported `+4` | 0.011 | **0.010** | Haut-Uélé's incidence share halved despite its border gaps |
| case reporting rate | 0.372 | **0.360** | follows `r_D` through the CFR identity |
| death reporting rate | 0.511 | **0.487** | `q_c` 0.400 → 0.375 on the burial and swab collapse |
| cases `unreported_this_week` | 0.853 | **0.863** | mid mean 8.2 → 8.5 d, slow share 0.25 → 0.27 |
| deaths `unreported_this_week` | 0.555 | **0.566** | slow mean 5.5 → 5.9 d on the burial queue |

---

## 11. Self-check (`_validate.py`, run on the written CSVs)

```
978 CHECKS PASSED, 0 FAILED
```

* **Headers** exactly as specified for all five files; row counts **16 / 40 / 80 / 6 / 18**.
* **Shared frame** identical everywhere: `forecast_date` 2026-12-15, `anchor_date` 2026-12-12,
  `days_from_anchor` 8/15/22/29, `horizon_date` 2026-12-20, 2026-12-27, 2027-01-03, 2027-01-10;
  `current_week_ending` 2026-12-13 and `horizon_week_ending` = `horizon_date` at the same `+k`.
* **Interval ordering** `lo90 ≤ lo80 ≤ … ≤ median ≤ … ≤ hi90` on every row of Numbers,
  Underreporting and Late reporting.
* **Numbers**: cumulative ≥ anchor and non-decreasing across horizons at every level;
  `+1` cumulative = anchor + `+1` new at all 19 levels for both metrics; all values non-negative
  integers.
* **Turning points**: `continued_trend + any_substantial_change = 1` and
  `any = plateau + peak_decline + reacceleration` exactly, at 2 dp, for both metrics and all four
  horizons; regimes defined on **new** cases and **new** deaths; probabilities taken from the
  Numbers paths; non-monotonicity across horizons permitted and present (cases `peak_decline`
  0.18, 0.18, 0.14, 0.17; deaths `plateau` 0.06, 0.07, 0.09, 0.08).
* **Spillover**: nine land-border neighbours + `ANY_NEIGHBOUR`, DRC never a neighbour row;
  non-decreasing in k; `local ≤ imported` everywhere; `max_i p_i ≤ ANY ≤ min(1, Σ_i p_i)` on the
  rounded values at every horizon for both events; 3 dp.
* **Underreporting**: `underreporting_rate[q] = 1 − reporting_rate[mirror(q)]` and
  `underreporting_factor[q] = 1 / reporting_rate[mirror(q)]` at all 19 levels for both metrics,
  within rounding; `reporting_rate ∈ (0, 1]`; rates 3 dp, factor 2 dp.
* **Late reporting**: identities exact on every scenario (max residual 4.8 × 10⁻¹⁶); median
  identity gaps +0.009 (cases) and +0.015 (deaths), reported; `still_unreported` non-increasing
  in k and ≤ `unreported_this_week` at every quantile level; all fractions in [0, 1], 3 dp.
* **Step-4 relationships**: §9.1 (one distribution, verified by construction in `_model.py`),
  §9.2 (stable ascertainment asserted in `_validate.py`; reported death:case consistent with
  r_C ≠ r_D, checked as r_D/r_C = CFR_rep/CFR_true within 0.02), §9.3 (the implied cohort-reported
  shares checked to converge to but not cross the all-time rates), §9.4 (no double-counted
  backlog), §9.5 (same anchor, same measured province split in Numbers and Spillover, hazard
  scaled by the same anchor-week count, asserted equal).
* **External inputs**: `_validate.py` re-asserts that every ECDC snapshot reproduces the in-repo
  national series on its date, that the in-repo laboratory line is checked against the same
  anchor-week count, that the blended province shares sum to 1 and are the shares the spillover
  model uses, that the Numbers `rho_bar` uses the externals' province-mix ratio, and that the ρ
  drift equals the externals' one-week mix shift times the stated damping.
* **Traceability**: every CSV value is produced by one of the scripts in §1.4 from the parameters
  named in §4–§8; every current-outbreak figure traces to
  `data/processed/DRC_numerical_data_daily.csv`, `data/processed/uganda/`,
  `data/spread-summaries/`, `data/context-summaries/`, `data/npi-summaries/`,
  `data/pharma-summaries/` or `data/raw/bdbv2026_mobility_data/`; every web input is cited with a
  URL or outlet and a date in §1.2, and all arithmetic done on web inputs is in `_externals.py`.
