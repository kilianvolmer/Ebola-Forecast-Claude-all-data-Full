# 2026 Bundibugyo virus disease, DR Congo — combined five-deliverable forecast
### forecast_date 2026-12-29 · information cutoff 2026-12-29T01:14Z · anchor 2026-12-25

All five deliverables are produced in one pass on one shared frame, from one set of scripts
under `reasoning/code/` with the prefix `2026-12-29_all-forecast-full_`. Every CSV value in
this round is traceable to a line of that code; nothing is typed into a script as a forecast
value.

| deliverable | file | rows |
|---|---|---|
| 3.1 Numbers | `forecasts/all/numbers/2026-12-29_full.csv` | 16 |
| 3.2 Turning points | `forecasts/all/turning_points/2026-12-29_full.csv` | 40 |
| 3.3 Spillover | `forecasts/all/spread/2026-12-29_full.csv` | 80 |
| 3.4 Underreporting | `forecasts/all/underreporting/2026-12-29_full.csv` | 6 |
| 3.5 Late reporting | `forecasts/all/future_underreporting/2026-12-29_full.csv` | 18 |

---

## 0. The frame (derived once, reused everywhere)

`_frame.py` reads only the in-repo DRC national series and the in-repo pipeline metadata, and
derives:

* **`forecast_date` 2026-12-29** (pipeline runtime contract).
* **`anchor_date` 2026-12-25** — the latest date on or before the cutoff on which
  `data/processed/DRC_numerical_data_daily.csv` reports either cumulative confirmed figure.
  The file's last two rows, 2026-12-26 and 2026-12-27, carry a value for suspected cases in
  isolation (229 and 900) and for cumulative recovered (3 963 on 12-27) but **blank**
  cumulative confirmed cases and deaths, so the anchor is the row before them.
  **Anchor values: 14 001 confirmed cases, 7 066 confirmed deaths**, 3 945 recovered,
  846 suspected cases in isolation.
* **Horizons** — the first four Sundays strictly after 2026-12-29:

| horizon | horizon_date | days_from_anchor | window (exclusive→inclusive) | days |
|---|---|---|---|---|
| +1 | 2027-01-03 | 9 | 2026-12-26 → 2027-01-03 | 9 (bridging) |
| +2 | 2027-01-10 | 16 | 2027-01-04 → 2027-01-10 | 7 |
| +3 | 2027-01-17 | 23 | 2027-01-11 → 2027-01-17 | 7 |
| +4 | 2027-01-24 | 30 | 2027-01-18 → 2027-01-24 | 7 |

* **`current_week_ending` 2026-12-27** — the latest Sunday on or before `forecast_date`. The
  late-reporting cohort week is therefore **2026-12-21 … 2026-12-27**, and
  `horizon_week_ending` = 2026-12-27 + 7k = exactly the four `horizon_date`s.
* **Country: DRC only.** Other countries appear only in 3.3.
* Day-of-week exposure for the four windows: cases 9.006 / 7.000 / 7.000 / 7.000 days,
  deaths 9.000 / 7.001 / 7.001 / 7.001. The day-of-week factors are nearly flat (largest
  Wednesday 1.018 for cases), so the correction is a fraction of a per cent.

### 0.1 The anchor is a Friday, and **two** post-anchor days are observed

`data/processed/DRC_numerical_data_daily_metadata.json`, under `insp_gap_fallbacks`, records
what the INSP-sitrep fallback parser actually read from the sitrep grid for the two days the
combined CSV leaves blank:

| date | sitrep | cases cell | deaths cell |
|---|---|---|---|
| 2026-12-26 | N°226, `https://insp.cd/sitrep-n226-mve-bdbv-26-12-2026/` | **47** | **34** |
| 2026-12-27 | N°227, `https://insp.cd/sitrep-n227-mve-bdbv-27-12-2026/` | **59** | **26** |

Neither can be a cumulative value of a series standing at 14 001 / 7 066: the parser read the
grid's *new of the day* cell. Both are corroborated independently **inside the repository**:

* `data/spread-summaries/spread_summary.json` quotes SitRep N°226 for the reporting day of
  26 December: "**47 new confirmed cases** notified in the country in the past 24 hours, down
  **14.5 %** from 55 the day before, together with **34 confirmed deaths** (14 community
  deaths confirmed by post-mortem swab and 20 deaths in treatment centres)"; and SitRep N°227
  for 27 December: "**59 new confirmed cases** … up **25.5 %** from 47 the day before,
  together with **26 confirmed deaths** (17 community … and 9 in treatment centres)".
  The chain closes on the series itself: 55 is the series' own 2026-12-25 increment
  (14 001 − 13 946), 55 × (1 − 0.145) = 47.0 and 47 × 1.255 = 59.0 (residuals 0.02 and 0.02,
  asserted in `_frame.py`).
* `data/context-summaries/context_summary.json`: North Kivu "notified **37 of the day's 47**
  confirmed cases" (26 December) and "**46 of the day's 59** confirmed cases" (27 December).

The same cross-check works for every day of the anchor week, where the sitrep day totals
reproduce the series increment **exactly on 6 of 6 days for cases** (72, 50, 69, 47, 71, 55)
and on 5 of 6 for deaths (24 December: series 47 against INSP's stated 43). That asymmetry is
why the model trusts the observed case days more than the observed death days.

**Consequences.** The `+1` window is 9 days long and **two of those nine days are already
observed**: 106 confirmed cases and 60 confirmed deaths, so the series stands at
**14 107 / 7 126 on 2026-12-27**. The datum enters the model in three named places:
`W_POST_LEVEL = 0.80` (weight on the level estimators computed with the extra days),
`W_POST_SLOPE = 0.45` (a lower weight on the trend estimators, because those two days sit
inside a measured reporting-degradation episode — see §3.2), and
`P_TRUST_POST_CASES = 0.95` / `P_TRUST_POST_DEATHS = 0.90` (the probability that days 1–2 of a
simulated path are replaced by the observed values). All three are priced in the sensitivity
table (`NO_POST` +3.0 %, `FULL_POST` −1.5 %, `NO_TRUST_POST` 0.0 % on the `+4` case median).

One artifact is recorded and **not** used: the 229 in the isolation column for 2026-12-26.
`data/npi-summaries/npi_summary.json` states that on that day "**229 patients were in isolation
or in the Ebola treatment centres excluding North Kivu, whose clinical data of the day were not
available**". It is a partial figure, not a collapse of the census, and it is excluded from the
isolation averages.

---

## 1. Sources

### 1.1 Current-outbreak counts — in-repo only

* **`data/processed/DRC_numerical_data_daily.csv`** — the reference for every count in this
  forecast. 2026-12-25: **14 001 confirmed cases, 7 066 confirmed deaths**, 3 945 recovered,
  846 suspected cases in isolation. The series is **unrevised** at the previous round's anchor
  (2026-12-18 still stands at 13 566 / 6 800), so no restatement has to be absorbed.
* **`data/processed/DRC_numerical_data_daily_metadata.json`** — the 2026-12-26 and 2026-12-27
  daily increments (§0.1) and the provenance of every column (the INRB-UMIE/BDBV2026-Data
  mirror of the INSP sitreps).
* **`data/processed/uganda/numerical_data_uganda_cases.csv`** — Uganda's May–July 2026 cases in
  this outbreak: cumulative 20 confirmed, **last new case 2026-06-21**. This fixes the
  spillover base rate.
* **`data/processed/uganda/numerical_data_uganda_numerical_values.csv`** — 20 cases,
  **15 imported / 5 local**, 2 deaths, 831 contacts listed, 5 465 travellers screened. The
  15 : 5 split calibrates `P_onward` for Uganda.
* **`data/spread-summaries/spread_summary.json`** — the active / silent / ended register of 98
  locations, carrying data to 2026-12-27. Four provinces active (Ituri, North Kivu, Haut-Uélé,
  Tshopo); South Kivu, Sud-Ubangi and Bas-Uélé ended, Nord-Ubangi ended on 2026-11-10.
  **69 of 178 health zones affected (38.8 %), 249 of 3 104 health areas (8.0 %)**, with no new
  health zone affected during 26–27 December. Uganda is carried as *ended* (last case
  2026-06-21), Kenya and Nigeria as *silent*. Border geography in §6.2.
* **`data/context-summaries/context_summary.json`**, `data/npi-summaries/npi_summary.json`,
  `data/pharma-summaries/pharma_summary.json` — the daily INSP record quoted throughout §3–§8
  (community/facility death splits, laboratory positivity, burial and swabbing completion,
  contact follow-up, bed occupancy, strikes, access, vaccination). In-repo INSP reports run
  through **data of 2026-12-27**.
* **`data/web_research/{acceptance,effectiveness,other_findings,flexible}_summary.json`** with
  `screened_sources.json` and `flexible_screened_sources.json` — the screened public record,
  each item carrying outlet, URL and publication date; newest items published **2026-12-28**,
  accessed 2026-12-29.
* **`data/raw/bdbv2026_mobility_data/`** with `data/processed/README_bdbv2026_mobility_data.md`
  — the only *measured* cross-border volumes in the repository: DRC→Uganda point-of-entry
  passengers, 7 crossings, ≈ **30 500 a week** (Kamango/Busunga 9 158, Mutwanga/Mpondwe 7 326,
  Mahagi/Goli 4 150, Aru/Vurra 3 964, Ariwara/Odramacaku 3 137, Boga/Ntoroko 1 846,
  Binza/Busanza 919; Ituri 13 097, North Kivu 17 403). Retrieved 2026-05-18; unchanged.
* **`reasoning/2026-12-22_all-forecast-full.md`** and `forecasts/all/*/2026-12-22_full.csv`
  (and the ten rounds before them) — the previous rounds, treated as a prior to be **scored**,
  not copied (§2). There is **no `prior_forecasts/` mount** in this repository at this cutoff,
  so the comparison is made against the in-repo rounds 2026-09-29 … 2026-12-22 directly, by
  `_score_prior.py`.

### 1.2 Method, parameter and context inputs from the web (cited; all non-actionable, population-level)

Every item below is already screened into the repository's `data/web_research/*` files with its
URL and publication date; the dates and URLs are reproduced here.

| input | used for | source, date |
|---|---|---|
| **epiforecasts BVDOutbreakSize, development build, page last updated 2026-12-22 with data as of 2026-12-18** (the stable build is still frozen at 2026-11-24 and is not used): latest R **0.85–1.01** (30 % CrI), 0.64–1.33 (90 %) — the first build whose 30 % interval sits almost entirely below one; latest growth **−0.011 … +0.001/day** (30 %), −0.031 … +0.022 (90 %); cumulative infections **25 469–30 280** (30 %), **19 996–39 907** (90 %) against 13 566 confirmed, i.e. ≈1.5–2.9×; CFR 0.49–0.54 (30 %); provincial R Ituri 0.52–1.13 (122 cases in the latest week), Nord-Kivu 0.65–1.48 (276), Haut-Uélé 0.37–1.11 (9), Tshopo 0.33–0.96 (0); health-zone forecast for the week to 25 December Beni ≈119 (63–203), Mutwanga ≈38, Katwa ≈32; highest P(R>1) Katwa 54 %, Kalunguta 53 %, Mutwanga and Oicha 42 % | the external growth anchor at a **raised** weight (§4.1), the previous week's province split (§4.4), the case reporting-rate box (§7.2), the `+4` benchmarks (§4.9) | https://epiforecasts.io/BVDOutbreakSize/stable/estimates/summary (development build), data 2026-12-18, page 2026-12-22 |
| **Imperial College London / INRB / WHO, WHO Member State briefing deck of 2026-12-11** (data as of 2026-12-02): national estimated proportion of infections detected **34 % (33–36 %)**, Rt **0.99 (0.89–1.11)**, P(Rt>1) 45 %, 1 080 new cases projected over two weeks; alternative national single fit 40 % (39–41 %), Rt 1.05. Provinces: Ituri 48 % detected, Rt 1.01; Nord-Kivu 25 % detected, Rt 0.97; Nord-Kivu (Butembo and rest) 20 % detected, Rt 1.22 with P(Rt>1) 91 %; Tshopo 43 %, Rt 1.47 | **replaces** the 46 % (45–48 %) read of the 2026-11-08 deck used by earlier rounds; the ascertainment box in §7.2, at a raised weight | https://apps.who.int/gb/MSPI/pdf_files/2026/12/Item1_11-12.pdf, 2026-12-11 |
| **Flowminder/Vodacom, "End-of-year mobility in the health zones affected by Ebola"**, published 2026-12-18, ReliefWeb 2026-12-21: ~**10.5 %** of subscribers of the 71 affected health zones away from their usual zone on a given day from **23 December to 4 January** against 9.4 % ordinarily; the rise starts ~20 December, **peaks on 28 December** and is over in the first week of January; Mandima 13.6 % → 22.7 %; travel mainly to nearby towns; Kinshasa travel barely changes; **cross-border movement is not observed in these data** | `P_HOLIDAY`, `P_MOBILITY` (§4.5), `KAPPA_UPLIFT` (§6.1), the holiday delay inflation (§8.1) | ReliefWeb / Flowminder Foundation, 2026-12-18 / 21 |
| **Radio Okapi 2026-12-28**: several health checkpoints at the entry and exit of **Beni** city and territory, and the Oicha-zone posts at **Mavivi, Oicha and Katsana** (southern exit of Eringeti), **abandoned since about 25 December** because surveillance agents have not been paid; travellers pass without temperature checks, handwashing stations dry or damaged; at Luna (North Kivu/Ituri boundary) residents bought handwashing devices themselves | `P_DISRUPT` (§4.5), `KAPPA_UPLIFT` and `PROV_UNDERASC["North Kivu"]` (§6) | https://www.radiookapi.net/2026/12/28/actualite/sante/ebola-beni-plusieurs-points-de-controle-sanitaire-abandonnes-faute-de |
| **ACP 2026-12-26**: the Oicha epidemiological-surveillance pillar gives a **72-hour ultimatum** before suspending activities over six months of unpaid risk bonuses. **Radio Okapi 2026-12-28**: REDHO reports **eight months** of unpaid salaries for Ebola contract workers in **Biena** (Lubero) and that the agents have decided to strike | `P_DISRUPT`, `PROV_UNDERASC` | https://acp.cd/province/ebola-a-oicha-les-agents-de-surveillance-menacent-une-greve-dans-72-heures/ ; https://www.radiookapi.net/2026/12/28/actualite/sante/lubero-le-redho-alerte-sur-8-mois-darrieres-de-salaire-des-agents-de-la |
| **Actualité.cd and ACP, 2026-12-26**: Ebola **confirmed on the island of Kisanga**, Makiso-Kisangani (Tshopo), after **more than 30 community deaths since late November**, announced by the provincial health minister without a case figure; the governor reports four to five community deaths a day in the preceding week and "fierce opposition" to response teams; a vaccination campaign has begun with more than 500 people accepting. **ACP 2026-12-24**: rumours ("Ebola is a business", witchcraft) block post-mortem sampling; relatives bury bodies quickly to avoid sampling and keep suspected patients at home | the new `KISANGA` pending-block term (§4.5), `PROV_UNDERASC["Tshopo"]` and `PROV_MIN_WEEKLY["Tshopo"]` (§6.2), the case-side under-ascertainment read (§7.4) | https://actualite.cd/2026/12/26/kisangani-les-autorites-confirment-des-cas-debola-sur-lile-kisanga-apres-plus-de-30 ; https://acp.cd/province/kisangani-les-habitants-de-lile-kisanga-exhortes-a-signaler-les-cas-suspects-debola/ ; https://acp.cd/province/kisangani-les-rumeurs-sur-ebola-freinent-les-prelevements-post-mortem-sur-lile-kisanga/ |
| **Reuters (via KELO) 2026-12-24**: health authorities in rebel-held eastern DRC recorded **about four times** as many Ebola cases as the national figures show for those areas — **44 cases and 24 deaths locally against 11 and 7 nationally** — documented in late November, presented to aid agencies in early December and still absent three weeks later; the figures appear in a 13 December rebel-run situation report and two WHO staff validated them; WHO says it is working with the government to reconcile | the `RECONCILE_NK` pending-block term (§4.5); a qualitative check on §7 | https://kelo.com/2026/12/24/ebola-cases-in-rebel-held-congo-exceed-official-figures-documents-show/ |
| **Radio Okapi 2026-12-26 / AP on PBS NewsHour 2026-12-26**: WHO's DRC office announced on 25 December that **four provinces have gone at least 42 days with no new case** — Nord-Ubangi 42 days, Bas-Uélé 75, Sud-Ubangi 92, South Kivu 20 weeks (WHO data as of 23 December) — while insecurity in North Kivu and Ituri obstructs the response | `P_CONTROL` (§4.1), the spillover province floors (§6.2) | https://www.radiookapi.net/2026/12/26/actualite/sante/ebola-en-rdc-4-provinces-sans-nouveau-cas-du-virus-bundibugyo-depuis-au ; https://www.pbs.org/newshour/health/congos-fastest-growing-ebola-outbreak-tops-7000-deaths-as-violence-hinders-response |
| **Actualité.cd 2026-12-27** (UN senior Ebola coordinator Julien Harneis, speaking in Bunia on 22 December): **CODECO attacked Drodro on 18 December**, killing eleven civilians, after which **seven humanitarian organisations suspended activities**, and attacked again on 22 December; on **18 December at Teturi** young men attacked a burial and wounded six health workers, after which a nearby health centre stopped its Ebola work; **as of 18 December WHO had recorded 138 attacks on health facilities and personnel**. **Radio Moto 2026-12-26**: two safe-burial agents **seriously injured at Lwemba (Mambasa) on 25 December** | `P_RESURGENCE`, `P_DISRUPT`, `PROV_UNDERASC["Ituri"]`, `q_c` (§7.1) | https://actualite.cd/2026/12/27/ituri-les-violences-armees-entravent-la-riposte-contre-ebola-lonu-appelle-la-paix-pour ; https://www.radiomoto.net/2026/12/26/ituri-deux-agents-engages-dans-la-riposte-contre-ebola-blesses-a-lwemba-lors-du-processus-de-leds/ |
| **ACP 2026-12-26/27, AP and Al Jazeera 2026-12-27**: a group of young people attacked the **Centre médical Sainte Joséphine Batika, Butsili (Beni)** on 26 December, destroying equipment and lighting a fire inside; police fired warning shots and arrested seven. The second set of arson arrests in Beni in eleven days | `P_RESURGENCE`, `PROV_UNDERASC["North Kivu"]` | https://acp.cd/anglais/ebola-in-beni-seven-youths-arrested-after-attempting-to-set-fire-to-a-medical-centre/ ; https://www.pbs.org/newshour/health/the-number-of-confirmed-ebola-cases-in-congo-tops-14000-government-says |
| **Actualité.cd 2026-12-28** on an MSF communication of 22 December: **nearly two thirds of Ebola deaths around Butembo occur in communities** rather than in treatment centres; community relays are unpaid; MSF works with 75 community leaders, to be expanded to 120. **ACP 2026-12-27**: the head of the Beni case-management pillar tells 30 community leaders that **hospital attendance has dropped noticeably** | `f_f` and `BOX_E` (§7.1–7.2) | https://actualite.cd/2026/12/28/butembo-des-relais-communautaires-mobilises-contre-ebola-sans-remuneration-deplore-msf ; https://acp.cd/province/demystification-des-centres-de-traitement-ebola-trente-leaders-communautaires-rassures/ |
| **Radio Okapi 2026-12-27**: observed relaxation of barrier measures in **Bunia** during the festivities — crowded central market, Yambi Yaya and the "MONUC market", insufficient handwashing, motorcycle taxis carrying three or four passengers | `P_MOBILITY` (§4.5) | https://www.radiookapi.net/2026/12/27/actualite/sante/ebola-mepris-des-mesures-barrieres-pendant-la-periode-des-festivites |
| **Radio Okapi 2026-12-25**: Kisangani imposes a **mandatory health clearance at least 24 hours before boarding** at the airport, to be applied at river ports too | `KAPPA_UPLIFT` (down side, §6.1) | https://www.radiookapi.net/2026/12/25/actualite/sante/un-controle-sanitaire-obligatoire-24-heures-avant-lembarquement-laeroport |
| **Africa CDC / ECDC, 2026-12-23**: **Kenya declared its outbreak over on 23 December** after 42 days; nine confirmed cases, two deaths, 135 contacts, index case identified at JKIA on 6 October, last case 19 October. Nigeria was declared free on 7 December (WHO DON 2026-12-18) | the spillover base rate (§6.1) | https://reliefweb.int/report/kenya/kenya-ends-ebola-outbreak-africa-cdc-commends-response ; https://www.ecdc.europa.eu/en/public-health-events/2026-eip-00026/2026-12-23 |
| **Health Cluster / WHO South Sudan Public Health Situation Analysis, 2026-12-22**: in early December **5 163 people arrived from the DRC at Nabanga, Ibba County**, with a second wave of ~2 100 being verified, many citing fear of Ebola; crossings at **Kaya reached their highest daily number on 5 December**; 8.94 million travellers screened by 28 November; 114 alerts from 15 counties, none confirmed; only **7 of 15 isolation units ready**, screening in 75 of 134 priority facilities, 28 of 120 ambulance-crew posts filled; **MSF suspended all activity in Yei County from 17 November**; armed groups damaged Ebola screening facilities in Morobo in November | `MOVEMENT["South Sudan"]` and `DETECTION["South Sudan"]` (§6.2) | https://reliefweb.int/report/south-sudan/south-sudan-public-health-situation-analysis-phsa-22-december-2026 |
| **OCHA Nord-Kivu situation report n°12, 2026-12-23** (November data): attacks on the Cantine–Aloya axis in **Mabalako** caused the **loss to follow-up of more than 60 % of identified contacts** and the flight of several confirmed cases, keeping a high risk of spread in Beni, Mabalako, Biena and Mandima; 1.40 M IDPs in the province. **OCHA Ituri n°12, 2026-12-24**: security deterioration in eight health zones (Fataki, Nizi, Mangala, Bambu, Kilo, Mongbwalu, Lita, Damas) suspended or restricted Ebola response activities; RN27 paralysis limited access to Mahagi and Aru | `P_RESURGENCE`, `PROV_UNDERASC`, the Ituri border read (§6.2) | https://reliefweb.int/report/democratic-republic-congo/rd-congo-situation-humanitaire-dans-la-province-du-nord-kivu-rapport-de-situation-12-30-novembre-2026 ; https://reliefweb.int/report/democratic-republic-congo/rd-congo-situation-humanitaire-dans-la-province-dituri-rapport-de-situation-12-24-decembre-2026 |
| **SSRN working paper, Crossref record 2026-12-23** (not peer reviewed), "Decomposing the Rise in the Reported Case Fatality Ratio…": deaths per 100 new cases rose 49.0 → 57.5; **North Kivu contributed 1.04 of the 1.20-point rise and Beni alone 0.71**; cases shifting towards North Kivu added +2.1 points while within-province CFR fell 1.9 points, the fall ending in early November; Beni, Katwa and Butembo's share of new cases rose from 12 % to 33 %; reporting delay explains at most 0.35 points | the weights on the `rho_bar` blend (§4.4) | https://doi.org/10.2139/ssrn.7855699 |
| **OCHA 3W, posted 2026-12-28**: the humanitarian partner footprint in the affected provinces contracted from 198 partners / 431 projects (31 July) to 195/405 (31 October) to **188 partners / 371 projects (30 November)** even as the affected geography widened to eight provinces | `P_RESURGENCE` | https://reliefweb.int/report/democratic-republic-congo/republique-democratique-du-congo-presence-operationnelle-des-acteurs-de-la-reponse-humanitaire-dans-les-zones-affectees-par-la-mve-au-30-novembre-2026 |
| **Nature Health, 2026-12-01** (Fanelli et al.): relative Bundibugyo importation risk across 46 African countries from land + air mobility and SPAR readiness. Immediate neighbours account for **73 %** of total importation risk; all DRC neighbours are high risk **except the Republic of the Congo** (low); South Sudan, Burundi and CAR combine high risk with low readiness | a cross-check on the `MOVEMENT` ordering (§6.2) and on the neighbour set | https://www.nature.com/articles/s44360-026-00217-8, 2026-12-01 |
| **WHO AFRO country readiness self-assessment, Q4 2026** (same 11 December deck): overall 62 %, Travel/Point of Entry **57 % (−5 pts on Q3)**, IPC 48 %, safe burial 54 % | `DETECTION` and `ENTRY_RESTRICTION` held rather than raised (§6.2) | https://apps.who.int/gb/MSPI/pdf_files/2026/12/Item1_11-12.pdf |
| **WHO Disease Outbreak News 2026-12-18**: the PHEIC stands; temporary recommendations of 25 November tailored to five risk groups, with **all nine DRC land-border neighbours in the highest group**; WHO advises against travel or trade restrictions | the regional risk posture (§6) | WHO DON, 2026-12-18 |
| **US CDC CFA scenario assessment**, re-read at this cutoff and **unchanged since 2026-11-02** (indicators as of 2026-10-30): **Scenario C most likely, moderate confidence**; projection window **through January 2027** | a weak sanity check on the central trend (§4.6) | https://www.cdc.gov/cfa-qualitative-assessments/php/data-research/eboladrc2026-scenarioassessment.html |
| gamma generation time **mean 15.3 d, SD 9.3** | the Rt proxy and the R-based benchmarks | New Microbes and New Infections, 2026-06-12 |
| **EClinicalMedicine** meta-analysed historical BDBV CFR **32.8 % (95 % CI 25.8–40.2)**; BMC Infect Dis scoping review **25–51 %** and **no licensed vaccine or therapeutic for BDBV**; modelled **IFR 0.46** | the `CFR_true` prior (§7.2); the pharmaceutical effect set to zero (§4.6) | EClinicalMedicine 2026-09-03; BMC Infectious Diseases 2026-07-09; medRxiv 10.64898/2026.09.29.26364338, 2026-10-05 |
| WHO "true scale **two to four times** official figures"; Africa CDC "only **30 to 40 percent** of cases detected"; AP "confirmed cases are only about **a third**"; Africa CDC / Koaci 2026-12-26 "**more than six in ten** deaths occur outside treatment centres" | direct likelihoods on the case reporting rate (§7.2); the delay mixture (§8.1) | STAT/AP 2026-07-22; AP 2026-08-21 and 2026-09-02; Al Jazeera 2026-11-15; Koaci 2026-12-26 |
| **Reuters satellite-cemetery excess-mortality analysis**: Bunia excess deaths > 1 000 in early November against an official Bunia Ebola toll of **707** | a soft one-sided floor on the **death** reporting rate (§7.1) | Reuters via The Business Standard 2026-11-23; via Daily Maverick 2026-11-29 |
| **IRC press release 2026-12-16** on 334 Beni households (fieldwork 18–26 November): **44.7 %** had delayed or avoided care out of fear of Ebola; only **14.4 %** would call the official alert number; clinic attendance "almost halved" in six months | `f_f`, `BOX_E` (§7) | IRC via `effectiveness_summary.json`, 2026-12-16 |
| UNHCR DRC refugee dashboard, October 2026: 1 320 375 Congolese refugees and asylum-seekers in the region (Uganda 658 984, Burundi 148 489, Rwanda 45 432, Zambia 42 667) | the `MOVEMENT` weights (§6.2) | UNHCR via ReliefWeb, 2026-11-30 |

Searches of the in-repo screened record at this cutoff found **no confirmed BDBV case in any
DRC land-border neighbour** since Uganda's last case of 2026-06-21.

**One current-outbreak figure is taken from the web, and only as a share, not a level.** The
province death:case ratios used in §4.4 come from the ECDC event register's two-week province
increments for 2026-12-02 → 2026-12-15 (Ituri 0.627, Nord-Kivu 0.6025, Haut-Uélé 0.167). The
province *case split* that multiplies them is entirely in-repo (INSP daily province counts). No
level is taken from the web.

### 1.3 Safety boundary

Everything used here is population-level: reported counts, aggregate laboratory throughput and
positivity, burial and contact-follow-up completion rates, bed and morgue occupancy, cumulative
numbers of persons vaccinated, published epidemiological parameters (CFR, IFR, generation time,
R), reporting-delay structure, mobility and refugee volumes, and public response, access and
security context. **No laboratory method, sampling or handling procedure, diagnostic protocol,
clinical management, dose or regimen, or experimental design is used, summarised or stored**,
and none is needed for any quantity in the five CSVs. Where an in-repo summary or a web source
mixes operational detail with a population-level finding, only the finding is used — the
vaccination and trial lines are used only for the population-level statements that a given
cumulative number of people has been vaccinated in a province, that a campaign has opened or
closed on a given date, and that the first efficacy read-out is placed in early 2027. Items
whose substance is operational biology — for example the Research Square virtual-screening
preprint of 2026-12-24 and the paediatric case-management interview of 2026-12-28 — were
identified in the screened record and **skipped entirely** rather than partially read.

### 1.4 Code (all under `reasoning/code/`, prefix `2026-12-29_all-forecast-full_`)

| script | output | what it does |
|---|---|---|
| `_frame.py` | `_frame.json` | the shared frame; the two post-anchor daily increments and their arithmetic cross-checks; day-of-week factors; Friday- and Sunday-ending weekly windows; NB log-linear fits over seven look-back windows and the BMA (with and without the post-anchor days); log-slopes; realised log sd; death:case ratio estimators; recent increments and the isolation census |
| `_score_prior.py` | `_score_prior.json` | scores every previous round's `new` rows against the series as it now stands (extended to 2026-12-27); the calibration regression |
| `_model.py` | `forecasts/all/numbers/…`, `forecasts/all/turning_points/…`, `_sim.json` | **3.1 and 3.2 from one 400 000-path simulation** |
| `_sensitivity.py` | `_sensitivity.json` | 39 one-at-a-time variants of the named judgment calls, plus independent `+4` benchmarks |
| `_spread.py` | `forecasts/all/spread/…`, `_spread.json` | **3.3** |
| `_underreporting.py` | `forecasts/all/underreporting/…`, `forecasts/all/future_underreporting/…`, `_underreporting.json` | **3.4 and 3.5**, and the bridge between them |
| `_ur_sensitivity.py` | `_ur_sensitivity.json` | 23 one-at-a-time variants of the 3.4/3.5 judgment calls |
| `_coherence.py` | `_coherence.json` | the Step-4 cross-deliverable arithmetic quoted in §9 and the turning-point band table |
| `_validate.py` | `_validate.json` | the self-check, run on the written CSVs |

Run with `/usr/local/bin/python3.13` (numpy 2.5.3; scipy is not installed and is not used).
Seeds: **20261229** everywhere; `N_PATHS = 400 000` for 3.1/3.2 (120 000 for the sensitivity
variants), 600 000 for 3.3, 400 000 posterior draws for 3.4 and 60 000 delay scenarios for 3.5.

---

## 2. Scoring the previous rounds, and what changed as a result

### 2.1 The score (`_score_prior.py`)

Every `type = new` row of the rounds 2026-09-29 … 2026-12-22 is compared with the series as it
now stands, **extended by the two post-anchor days** so the reference runs to 2026-12-27
(14 107 / 7 126). Partial windows are scaled by their elapsed day-of-week exposure share and
scored only at ≥ 0.80 elapsed. 92 windows qualify.

```
all 92      mean percentile 59.7   median 65.0   90% coverage 0.946   50% coverage 0.565   median obs/median 1.059
  cases 46  mean 56.4   cov90 1.000   cov50 0.587   median ratio 1.022
  deaths 46 mean 63.0   cov90 0.891   cov50 0.543   median ratio 1.079
  +1  26    mean 63.0   cov90 0.923   ratio 1.040
  +2  24    mean 58.2   cov90 0.958   ratio 1.077
  +3  22    mean 58.0   cov90 0.955   ratio 1.080
  +4  20    mean 59.0   cov90 0.950   ratio 1.104
```

Round by round (mean percentile / 90 % coverage / median obs ÷ median): 2026-09-29 89.7/0.88/1.348 ·
2026-10-06 81.5/0.88/1.290 · 2026-10-13 78.4/0.88/1.164 · 2026-10-20 58.9/0.88/1.063 ·
2026-10-27 25.6/1.00/0.851 · 2026-11-03 23.6/1.00/0.892 · 2026-11-10 69.8/1.00/1.132 ·
2026-11-17 66.5/1.00/1.093 · 2026-11-24 70.0/1.00/1.110 · 2026-12-01 52.9/0.88/1.034 ·
2026-12-08 46.8/1.00/0.980 · 2026-12-15 39.7/1.00/0.972 · **2026-12-22 58.2/1.00/1.045**.

**The previous round (2026-12-22) in detail.** Its `+1` window, 2026-12-19 → 2026-12-27, is now
**fully observable** because of the two post-anchor days:

| round | metric | window | observed | published median | ratio | percentile |
|---|---|---|---|---|---|---|
| 2026-12-22 | cases | 12-19 → 12-27 | **541** | 538 | **1.006** | **52.1** |
| 2026-12-22 | deaths | 12-19 → 12-27 | **326** | 312 | **1.045** | **64.2** |
| 2026-12-15 | cases | 12-20 → 12-27 | 398 | 436 | 0.913 | 26.7 |
| 2026-12-15 | deaths | 12-20 → 12-27 | 247 | 254 | 0.972 | 43.0 |
| 2026-12-08 | cases | 12-20 → 12-27 | 398 | 449 | **0.886** | 25.5 |
| 2026-12-08 | deaths | 12-20 → 12-27 | 247 | 252 | 0.980 | 45.8 |

Three readings:

1. **The near-horizon call was good.** 541 against 538 is a 0.6 % miss on cases and 326 against
   312 a 4.5 % miss on deaths, both inside the 50 % interval. The previous round's central
   judgment — that the anchor-week dip of 408 was mostly a strike artifact and should not be
   extrapolated — is **vindicated**: the next nine days ran at 60.1 cases a day.
2. **The two- and three-week-ahead case medians were too high.** The week ending 2026-12-27
   came in at 398 against 436 (2026-12-15's `+2`) and 449 (2026-12-08's `+3`), 9 % and 11 %
   low. These are two overlapping reads of one week, so they are one observation, not two.
3. **The coverage asymmetry is now clear.** All 46 case windows have landed inside their 90 %
   band (coverage 1.000 against a nominal 0.900); deaths are at 0.891, essentially nominal.
   The case bands have been too wide and the death bands have not.

Scoring the other four deliverables of 2026-12-22:

* **Turning points.** Its `+1` call for cases was `continued_trend` 0.73, with the band running
  −12.8 % … +12.4 % of `W_now` = 432.0/wk. The realised 9-day window converts to
  541 ÷ 9.002 × 7 = **420.6/wk**, i.e. r = −0.027 — **inside `continued_trend`**, the modal
  call. For deaths the band ran −13.7 % … +11.3 % of `W_now` = 247.6/wk and the realised rate
  is 326 ÷ 8.9995 × 7 = **253.6/wk**, r = +0.024 — **also inside `continued_trend`**. Both
  modal calls were right.
* **Spillover.** It put `ANY_NEIGHBOUR` imported at **0.038** by 2026-12-27. **No land-border
  neighbour reported a confirmed case**; Kenya (not a neighbour) was declared free on
  23 December. The low call was right; the week adds another event-free week to the base rate
  (now 26.7 weeks).
* **Underreporting.** Not directly resolvable (no serological or capture–recapture study
  exists). Two indirect checks moved this week, in opposite directions: the community share of
  reported deaths was **flat** (0.643 → 0.645), while the **Imperial/INRB deck's national
  ascertainment estimate fell from 46 % to 34 %** between its 8 November and 2 December
  vintages — a direct contradiction of the single external estimate that had been pulling this
  deliverable's case reporting rate *up*. §7.2 acts on it.
* **Late reporting.** Still not directly resolvable — the cohort week 2026-12-14 … 12-20 would
  need a later revision of that week's counts to score, and the series is unrevised. The sign
  check available is the Kisanga island cluster: more than 30 community deaths accumulating
  from late November and confirmed only on 26 December is exactly the long right tail that
  §8.1's `slow` and `recon` components are meant to carry, and it argues for lengthening them.

### 2.2 The calibration regression

Regressing `log(observed ÷ published median)` on weeks from the round's forecast date to the
window centre, with round fixed effects:

| metric | pooled b (/wk) | post-block (rounds ≥ 2026-10-27) |
|---|---|---|
| cases | **−0.00993** (46 windows) | **−0.02610** (30 windows) |
| deaths | **+0.02116** | **+0.00820** |

* **Cases.** Both the pooled and the post-block slopes are now negative, and the post-block
  slope has roughly doubled since the previous round's −0.0123 as the December weeks resolved.
  A **partial** shift is applied for the first time: `CALIB_GROWTH_SHIFT_CASES_WK = −0.006`,
  about a quarter of the post-block slope, shrunk because the pooled slope is four times
  smaller and the pre-block rounds had the opposite sign. The sensitivity brackets it:
  `NO_CALIB` **+2.5 %** and `CALIB_FULL` (the full −0.0261) **−7.4 %** on the `+4` case median.
* **Deaths.** The post-block slope is +0.008, within noise, and the three most recent death
  windows score 0.980, 0.972 and 1.045. **No deaths shift is applied**, and because the death
  path is built on the case path, an equal and opposite `RHO_CALIB_OFFSET_WK = +0.006` is added
  to the log-ratio drift so the case shift does not leak into deaths.
* **Coverage.** The cases 90 % coverage of **1.000** is the one clearly off-nominal statistic,
  so the growth-uncertainty scale is cut for cases only: `SD_SCALE_CASES` **1.30 → 1.20**,
  `SD_SCALE_DEATHS` held at 1.30 (deaths coverage 0.891). The deaths `RHO_BAR_SD` is again set
  *above* its computed value for the same reason (§4.4).

### 2.3 Eight changes carried into this round

1. **Two post-anchor days are used** (§0.1), with separate level and slope weights.
2. **A cases calibration shift is applied for the first time** (−0.006/wk), from §2.2.
3. **The case interval is narrowed** (`SD_SCALE_CASES` 1.30 → 1.20) on a 46-window coverage of
   1.000; the death interval is not.
4. **`W_EPIFORECASTS` rises 0.07 → 0.12** because the external nowcast refreshed: its data are
   now 7 days behind the anchor instead of 24, and its 30 % R interval has moved below one.
5. **The underreporting case box from Imperial/INRB moves from [0.45, 0.48] to [0.33, 0.41]**
   and its weight rises 0.18 → 0.30, following the 11 December deck.
6. **Two new, dated pending blocks** enter the Numbers model: `KISANGA` (the Kisangani island
   cluster, >30 community deaths, confirmed 26 December, absent from the province's published
   figures) and `RECONCILE_NK` (the Reuters rebel-held discrepancy, 33 cases / 17 deaths).
7. **`P_DISRUPT` rises to 0.60 and `P_HOLIDAY` to 0.55** on a measured notification
   degradation: national contact follow-up 80.0 % → 71.2 % over 26–27 December, with the Beni
   and Oicha exit checkpoints abandoned from about 25 December.
8. **The spillover geography shifts towards North Kivu** (now ~70 % of national incidence) and
   `KAPPA_UPLIFT` rises 1.18 → 1.25 on the checkpoint abandonment and the measured South Sudan
   arrivals.

---

## 3. Current state — the read that drives everything

### 3.1 Seven-day windows

Ending **Friday** (identical to the forecast windows and to the anchor):

| week ending | new confirmed cases | new confirmed deaths | deaths ÷ cases |
|---|---|---|---|
| 2026-10-02 | 453 | 228 | 0.503 |
| 2026-10-09 | 472 | 235 | 0.498 |
| 2026-10-16 | 501 | 221 | 0.441 |
| 2026-10-23 | 461 | 267 | 0.579 |
| 2026-10-30 | 538 | 255 | 0.474 |
| 2026-11-06 | 464 | 244 | 0.526 |
| 2026-11-13 | 438 | 230 | 0.525 |
| 2026-11-20 | 446 | 243 | 0.545 |
| 2026-11-27 | 492 | 250 | 0.508 |
| 2026-12-04 | 414 | 264 | 0.638 |
| 2026-12-11 | 490 | 286 | 0.584 |
| 2026-12-18 | 408 | 225 | 0.551 |
| **2026-12-25** | **435** | **266** | **0.612** |

Ending **Sunday** (the late-reporting grid; the last one uses the two post-anchor days):

| week ending | cases | deaths | ratio |
|---|---|---|---|
| 2026-11-22 | 454 | 239 | 0.526 |
| 2026-11-29 | 480 | 250 | 0.521 |
| 2026-12-06 | 474 | 302 | 0.637 |
| 2026-12-13 | 438 | 251 | 0.573 |
| 2026-12-20 | 431 | 244 | 0.566 |
| **2026-12-27** | **398** | **247** | **0.621** |

The 13-week log-slope on weekly cases is **−0.88 %/week** and on weekly deaths **+0.92 %/week**;
the 4-week slopes are −0.35 % and −2.15 %, the 3-week −5.78 % and −3.56 %. The 5-week realised
log sd is **U_cases = 0.0903, U_deaths = 0.0891**. **This is still a noisy plateau with a mild
downward tilt** — but the Sunday-ending series, which runs two days further, now shows four
consecutive weekly falls (474 → 438 → 431 → 398), and that is the single most important new
feature of the round.

Day-of-week-neutral rates at the anchor (per day), with and without the two post-anchor days:

| look-back | cases | cases + 12-26/27 | deaths | deaths + 12-26/27 |
|---|---|---|---|---|
| 7 d | 62.14 | 60.07 | 38.00 | 36.22 |
| 14 d | 60.21 | 59.29 | 35.07 | 34.44 |
| 21 d | 63.47 | 62.55 | 37.00 | 36.39 |
| 28 d | 62.39 | 61.75 | 37.18 | 36.70 |
| 35 d | 63.97 | 63.37 | 36.88 | 36.51 |

Negative-binomial dispersion on the last 56 daily increments: `k_cases = 35.9`, `k_deaths = 38.5`.

### 3.2 Is the fall over 26–27 December real? The record says it is partly a notification gap

The two observed post-anchor days (47 and 59 cases, mean 53.0/day) are 11 % below the anchor
week's 62.1/day. Four in-repo readings say a material part of that is case-finding:

1. **National contact follow-up collapsed.** 80.0 % on 26 December (19 280 of 24 106, excluding
   Haut-Uélé, which transmitted nothing) and **71.2 % on 27 December** (16 400 of 23 018), with
   North Kivu at **65.4 %**, **Mutwanga 30.4 %** (545 of 1 792, against 67.4 % two days before),
   **Beni 60.1 %** with **1 107 contacts never seen**, against an influx of 1 137 new contacts
   in the province.
2. **Reporting perimeters moved.** Ituri's listed contacts fell from 8 137 to 4 251 (−47.8 %)
   on 27 December because Bunia, Mandima, Mambasa and Nia-Nia transmitted no follow-up data;
   INSP's own constant-perimeter comparison is 92.3 % against 92.7 %. Ituri's point-of-entry
   completeness fell from 100 % (62 of 62 sites) on 26 December to 75.8 % (47 of 62) on
   27 December; North Kivu's from 87.0 % to 78.3 %.
3. **The alert chain narrowed.** Of 466 validated alerts on 26 December only 382 were
   investigated (82.0 %) and 232 transferred; on 27 December, of 361 validated only 282 were
   investigated (78.1 %) and 180 transferred.
4. **A laboratory backlog reappeared in North Kivu** over the cohort week: 335 samples received
   and 309 analysed with 26 pending (23 December); 372 received and 315 analysed with 38 in
   progress (24 December); 289 received and 287 analysed (25 December).

Against that, two signals say part of the fall is real: the **isolation census fell** from a
mean of 1 105 over the previous seven days to **900** over the seven days to the anchor (the
229 of 26 December excluded as a partial figure), and **four provinces have now passed 42 days
without a case**. The model's answer is the split of §0.1: the post-anchor days are used nearly
fully for the *level* (`W_POST_LEVEL = 0.80`) but only partly for the *slope*
(`W_POST_SLOPE = 0.45`), and a backlog catch-up is priced into the window (§4.5).

### 3.3 Where the cases are — the province split, this round entirely from in-repo INSP counts

INSP's daily province breakdown for the seven days 21–27 December, as quoted in
`data/context-summaries/context_summary.json` and `data/spread-summaries/spread_summary.json`:

| day | total | North Kivu | Ituri | other |
|---|---|---|---|---|
| 12-21 | 50 | 35 | 15 | — |
| 12-22 | 69 | 47 | 19 | Tshopo 3 |
| 12-23 | 47 | 28 | 16 | Haut-Uélé 3 |
| 12-24 | 71 | 50 | 20 | Tshopo 1 |
| 12-25 | 55 | 35 | 20 | — (INSP: Ituri and NK = 100 %) |
| 12-26 | 47 | 37 | 10 | — |
| 12-27 | 59 | 46 | 12 | Haut-Uélé 1 |
| **total** | **398** | **278 (69.8 %)** | **112 (28.1 %)** | **8 (2.0 %)** |

The 398 total is the series' own 21–27 December increment, so the split is internally
consistent with the reference series. **North Kivu's share has risen from 0.610 (ECDC week to
12-15) to 0.676 (epiforecasts build, week to 12-18) to 0.698 now.** INSP's own reading on
27 December: transmission concentrated at Beni (14 cases), Oicha (8), Katwa (8), Mandima (7),
Kalunguta (5), Butembo (4) and Mutwanga (4) — **84.7 % of the day's cases**; North Kivu's
cumulative lethality is **57.4 %** against a national 50.5 % and an Ituri 48.0 %, with Beni at
**65.2 %**.

### 3.4 What pulls each way inside the four-week window

**Up.** Beni remains the single dominant focus with the highest lethality in the country and a
rising share; the Mabalako contact register lost more than 60 % of its contacts after the
November attacks (OCHA, 23 December); the **Kisanga island cluster** opens a new focus on the
Congo River at Kisangani, found only after more than 30 community deaths; **entry/exit health
checkpoints around Beni and Oicha were abandoned from about 25 December**; strike action is
spreading (Oicha surveillance 72-hour ultimatum, Biena/Lubero, Bas-Uélé IPC supervisors, Tshopo
community engagement with five months of PECH arrears); arson at a Beni health centre on
26 December and burial-team attacks at Teturi (18 December) and Lwemba (25 December); CODECO
attacks on Drodro on 18 and 22 December suspended seven humanitarian organisations; the
measured end-of-year mobility surge peaking on 28 December plus observed crowding in Bunia;
North Kivu's suspected-case beds at 91 % occupancy; the partner footprint contracting from 198
to 188 organisations; and a vaccination supply rupture (130 doses left in North Kivu, Haut-Uélé
stopped on a budget overrun, the Ituri front-line campaign closed on 24 December at 79.5 % of
its target).

**Down.** Four provinces past 42 days without a case (Nord-Ubangi 42, Bas-Uélé 75, Sud-Ubangi
92, South Kivu 20 weeks); the Sunday-week series down four weeks running; the isolation census
down 1 105 → 900; North Kivu's ring vaccination reaching contacts at scale for the first time
(cumulative 14 369 vaccinated, of whom **3 277 contacts including 2 073 high-risk**, with 834
and 598 vaccinated on 26 and 27 December in Beni and Katwa health areas, and the October–
November provider arrears paid); Butembo's health-zone officials reporting fewer alerts and
eased resistance; Bunia reported as declining for several weeks; a mandatory pre-boarding
health clearance at Kisangani from 24 December; the IMF's US$755 m package including an access
increase tied to the Ebola response; and the epiforecasts 30 % R interval now sitting almost
entirely below one.

**Not assessable.** How many of the Kisanga island deaths will ever be laboratory-confirmed
(post-mortem sampling is being refused and bodies buried quickly); whether the rebel-held
44/24 figures will be absorbed into the national series at all, and when; whether the Ituri
contact-data outage of 27 December is a holiday gap or a durable loss of reporting zones; and
whether the end-of-year mobility surge, which Flowminder measures as *internal* movement,
translates into cross-border movement at all.

---

## 4. Deliverable 3.1 — Numbers

`_model.py` simulates **400 000 paths of daily reported confirmed cases and deaths** over
2026-12-26 … 2027-01-24, then sums them into the four windows. Cumulative is
`anchor + cumulative sum of the window increments` **on every path**, so the joint distribution
is one object and the quantiles are read off it.

### 4.1 Trend: a BMA on the series, then a mixture with one external anchor

Negative-binomial log-linear fits on the day-of-week-corrected increments over seven look-back
windows (14, 21, 28, 35, 42, 56, 70 days), each slope shrunk toward flat with a prior sd of
0.055/week, weights half equal and half from the common-21-day log-likelihood. The 2026-07-22
national reconciliation (+369 cases / +236 deaths in one day) is excluded.

```
BMA cases  : anchor-only -1.742 %/wk   with 12-26/27 -2.410 %/wk  -> blended (W_POST_SLOPE=0.45) -2.043 %/wk
BMA deaths : anchor-only +0.107 %/wk   with 12-26/27 -0.947 %/wk  -> blended                      -0.369 %/wk
```

Mixture of three sources per path:

| source | weight | centre (log/week) | sd |
|---|---|---|---|
| BMA on the in-repo series | **0.68** | −0.02064 | 0.0303 × 1.20 |
| epiforecasts BVDOutbreakSize (data 2026-12-18) | **0.12** | −0.0350 | 0.1090 |
| flat (no trend) | **0.20** | 0.000 | 0.040 |

`W_EPIFORECASTS` rises **0.07 → 0.12**: the development build now carries data to 2026-12-18,
seven days before the anchor, and its 30 % growth interval (−0.011 … +0.001/day) is the
tightest negative read it has produced. Its centre, −0.005/day = **−3.50 %/week**, is steeper
than the series' own BMA, so the raise pulls the mixture down. `W_FLAT` falls **0.23 → 0.20**:
the plateau reading is weaker than it was, with four consecutive Sunday-week falls, but the
13-week slope is still only −0.88 %/week, so the flat component is kept substantial.

Mixture centre `g_mix` = 0.68(−0.02064) + 0.12(−0.0350) + 0.20(0) = **−0.01807/week**
(−1.81 %/week). Two named one-sided effects and the calibration shift are then added per path:

* `P_CONTROL = 0.38`, effect **−0.015/week** — four provinces past 42 days, ring vaccination
  reaching 3 277 contacts in Beni and Katwa, provider arrears partly cleared, the isolation
  census down, Bunia and Butembo reporting fewer alerts.
* `P_RESURGENCE = 0.62`, effect **+0.015/week** — the Beni concentration, the Kisanga cluster,
  abandoned checkpoints, spreading strikes, arson and burial-team attacks, the mobility surge,
  the contracting partner footprint, the vaccine supply rupture.
* `CALIB_GROWTH_SHIFT_CASES_WK = −0.006/week` (§2.2).

`g_central` = −0.01807 + 0.38(−0.015) + 0.62(+0.015) − 0.006 = **−0.02043/week = −2.04 %/week**.
At a gamma generation time of mean 15.3 d and sd 9.3 this is an **Rt proxy of 0.956** — the
lowest central read this forecast has produced, and consistent with the epiforecasts 30 % R
interval of 0.85–1.01 and the Imperial/INRB Rt of 0.99 (0.89–1.11).

### 4.2 Level

Three day-of-week-neutral estimators, each blended 0.20 / 0.80 between the anchor-only and the
with-post-anchor-days version:

```
BMA intercept 58.75/day   7-day rate 60.49/day   14-day rate 59.47/day
L0 = 0.35(58.75) + 0.35(60.49) + 0.30(59.47) = 59.58 cases/day  ->  W_now = 417.0 cases/week
```

The three weights are balanced (0.35 / 0.35 / 0.30) rather than tilted away from the 7-day rate
as last round, because the anchor week itself is clean — the North Kivu strike was lifted on
17 December and the week ran at 62.1/day — while the contamination this round is in the two
post-anchor days, which are handled by `W_POST_SLOPE`, not by the level weights.

`LEVEL_LOG_SD` is **derived, not typed**: the base 0.055 plus the spread of the six level
estimators (three anchor-only, three with the post-anchor days: 59.92, 62.14, 60.21, 58.46,
60.07, 59.29/day, log sd 0.0203) in quadrature = **0.0586**.

The death level is carried entirely by the ratio: `rho0` = the same weighted blend of the
deaths estimators ÷ the cases estimators = **0.5983**, so `W_now(deaths)` = 417.0 × 0.5983 =
**249.5/week**.

### 4.3 Simulation

Per path: a growth draw `b`; a level draw `L0 · exp(N(0, 0.0586))`; a daily log-growth path of
`b/7` plus a random walk (sd 0.0075/day), plus a one-off regime step (probability 0.33, size
N(0, 0.085/7) per day from a uniformly drawn change day), plus an ascertainment drift
(mean 0, sd 0.0028/day); a shared daily reporting-activity multiplier (log sd 0.055) applied to
**both** metrics; and negative-binomial observation noise with method-of-moments dispersion
`k_cases = 35.9`, `k_deaths = 38.5`. With probability 0.95 (cases) / 0.90 (deaths) the first two
simulated days are replaced by the observed 47 / 59 cases and 34 / 26 deaths.

### 4.4 Deaths = cases × a mean-reverting death:case ratio

`rho_bar`, the Ornstein–Uhlenbeck target, is a geometric blend of three estimators:

| estimator | value | weight |
|---|---|---|
| realised death:case over the last four anchor-aligned weeks (1 041 ÷ 1 747) | 0.5959 | 0.45 |
| province-mix implied (in-repo province split × ECDC two-week province ratios) | 0.6040 | 0.40 |
| 13-week EWMA of the weekly ratios, 6-week half-life | 0.5501 | 0.15 |

`rho_bar` = exp(0.45 ln 0.5959 + 0.40 ln 0.6040 + 0.15 ln 0.5501) = **0.5920**, against
`rho0 = 0.5983` — so the ratio reverts gently downward. Reversion speed `phi ~ U(0.30, 1.50)`
per week.

The **mix weight rises 0.35 → 0.40 and the EWMA weight falls 0.20 → 0.15** on the SSRN
decomposition of 2026-12-23, which attributes the rise in the reported CFR to a compositional
shift of cases towards the high-CFR North Kivu zones (Beni, Katwa, Butembo; their share of new
cases 12 % → 33 %) rather than to worsening within-area survival — and North Kivu's share has
risen again this week. A backward-looking EWMA is the wrong instrument when the composition is
moving in one direction.

The mix arithmetic: 0.698(0.6025) + 0.281(0.627) + 0.010(0.167) + 0.010(0.50) = **0.6040**
against the previous week's split (epiforecasts: Nord-Kivu 276, Ituri 122, Haut-Uélé 9,
Nord-Ubangi 1) giving **0.6000**, a drift of ln(0.6040/0.6000) = +0.0067 log/week damped by
0.30 to `RHO_DRIFT_FROM_MIX = +0.0020/week`. The term is small again, as it was last round.

`RHO_BAR_SD` is computed as √(estimator spread² + implied weekly dispersion²) =
√(0.0504² + 0.0287²) = **0.0580**, and is then widened by 5 % to **0.0609** for the
sub-nominal deaths 90 % coverage of 0.891.

### 4.5 Reporting-layer events priced into the window

Applied as multipliers on the **forecastable part** of each window (the two observed days of
`+1` are untouched), identical on both metrics because they are notification effects, plus
three additive pending blocks:

| term | probability | size | windows | justification |
|---|---|---|---|---|
| `HOLIDAY` | **0.55** (0.45) | loss N(0.045, 0.028) capped 0.15 in `+1`, 40 % of it in `+2`, 60 % caught up over `+3`/`+4` | +1, +2 | `+1` contains 1 January and the New Year weekend, `+2` opens on 4 January (Martyrs' Day). No longer only forecast: the degradation is **already visible** in the 26–27 December record (§3.2), and Flowminder measures the affected-zone population at its most dispersed 23 December – 4 January |
| `DISRUPT` | **0.60** (0.58) | loss N(0.050, 0.030) capped 0.18 in `+1`, persisting into `+2` with p = 0.60, 45 % caught up over `+3`/`+4` with weights (0.45, 0.35) | +1 (+2) | **down**: four provinces past 42 days; Ituri declared 61–62 of 62 point-of-entry sites on 24 and 26 December. **up**: Beni/Oicha checkpoints abandoned from ~25 December; Oicha 72-hour strike ultimatum; Biena strike on eight months of arrears; Bas-Uélé IPC supervisors on strike; Tshopo five months of PECH arrears; CODECO at Drodro suspending seven organisations; burial teams attacked at Teturi and Lwemba |
| `BACKLOG` | **0.32** (0.28) | +N(0.09, 0.05) in one window, arrival weights **(0.45, 0.30, 0.15, 0.10)** | one | the measured notification deficit of 26–27 December has to come back: contact follow-up 80.0 → 71.2 %, four Ituri zones not transmitting, 26–38 samples pending in North Kivu, 79 of 361 validated alerts uninvestigated |
| `MOBILITY` → transmission | **0.50** (0.45) | ×(1 + N(0.035, 0.025)) capped 0.15 on **cases** at weights (0, 0.5, 1, 1) and on **deaths** at (0, 0, 0.5, 0.5) | +2…+4 | the Flowminder surge peaks 28 December and ends in the first week of January; carried forward by one mean generation (15.3 d) plus a reporting delay it reaches *confirmed* cases from about 10 January, i.e. late `+2` and fully `+3`/`+4`. Radio Okapi's observation of crowded markets and overloaded transport in Bunia on 27 December is the only behavioural corroboration available |
| `KISANGA` (**new**) | **0.55** | cases +N(25, 12) truncated to [0, 70]; deaths = cases × U(0.50, 0.85); arrival weights (0.40, 0.32, 0.18, 0.10) | one | INSP's 27 December report states the Kisanga island confirmation of 26 December, after "more than 30 community deaths" since late November, "is not reflected in the province's published figures", which still record no new confirmed case. Only part of such a cluster can ever be confirmed: post-mortem sampling is being refused and bodies buried quickly, so the central block is set well below the 30 deaths reported |
| `RECONCILE_NK` (**new**) | **0.25** | cases +N(33, 15), deaths +N(17, 8), both truncated at 0; arrival (0.25, 0.30, 0.25, 0.20) | one | the Reuters gap of 24 December: 44 cases and 24 deaths recorded locally in rebel-held areas against 11 and 7 published. The probability is low because the documents are not public, no health zones are named, and three weeks have already passed without absorption |
| `HARMON` (deaths only) | **0.08** | +200 × lognormal(0, 0.35) deaths in one window, arrival (0.30, 0.27, 0.23, 0.20) | one | the standing Ituri/Tshopo "to be allocated" reconciliation, with the 2026-07-22 national reconciliation (+369/+236 in one day) as the in-series precedent |

Resulting **mean window multipliers**: cases **0.958, 0.989, 1.045, 1.037**; deaths
**0.958, 0.980, 1.036, 1.028** — a net notification *loss* in `+1`/`+2` and a net *gain* in
`+3`/`+4`. Mean additive blocks: cases **7.6, 6.9, 4.6, 3.1**; deaths **9.9, 9.0, 6.6, 5.2**.

### 4.6 Intervention effects: assessed, not assumed

* **Pharmaceutical: effect set to zero inside the window, and this is an assessment.** There is
  still no licensed vaccine or therapeutic for Bundibugyo virus (BMC Infect Dis 2026-07-09;
  US CDC MMWR 2026-06-11). The population-level vaccination picture *changed* this round and
  was re-assessed rather than carried over: North Kivu's Ervebo campaign reached **3 277
  contacts, of whom 2 073 high-risk**, by 27 December (cumulative 14 369 vaccinated, 834 and
  598 on 26 and 27 December in Beni and Katwa health areas) — the first time contact rings
  rather than front-line providers have been vaccinated at scale in this outbreak. Three
  reasons keep the modelled effect at zero: the product is a Zaire-ebolavirus vaccine whose
  efficacy against BDBV is not established; the scale (2 073 high-risk contacts cumulatively)
  is small against ~1 160 true cases a week; and the programme is running out — **130 doses
  remain** in North Kivu, Haut-Uélé stopped on a budget overrun at 10 077 vaccinated, and the
  Ituri front-line campaign closed on 24 December at 6 360 of a target of 8 000. The TUMAINI
  trial continues with preliminary efficacy results placed in early 2027, after `+4`.
  `PHARMA_GROWTH_EFFECT_WK = 0.0`; the sensitivity prices a −2 %/wk pharmaceutical effect at
  **−7.2 %** on the `+4` median, so the assumption is material and is stated rather than hidden.
* **Non-pharmaceutical: priced, both ways.** Ring activation, safe burial, contact follow-up,
  points of entry and community engagement all enter through `P_CONTROL`, `P_RESURGENCE`,
  `DISRUPT` and `BACKLOG`, with the measured completion rates of §3.2 and §3.4 behind them.
  WHO's 25 December statement attributes the four case-free provinces to the absence of
  violence rather than to the intervention mix — on their own account the package works where
  it can be delivered — which is why `P_CONTROL` is non-trivial but does not dominate.
* **CDC CFA Scenario C** (unchanged since 2026-11-02, horizon through January 2027) describes a
  very large sustained outbreak with rising cases. The series has not been rising for fourteen
  weeks; the central −2.04 %/week sits between Scenario B and Scenario C, and the `+4` 90 %
  band (265–597 cases a week) spans both.

### 4.7 Ascertainment inside the window

The forecast is of **reported** confirmed counts, so ascertainment enters only through *changes*
in reporting over the window. `ASCERT_DRIFT_MEAN_DAY = 0.0`: **stable ascertainment is assumed
in the mean**, with a path-level drift of sd 0.0028/day (≈ ±2 % a week, 1 sd) to carry the
uncertainty, plus the explicit reporting-layer events of §4.5. Doubling that sd changes the
`+4` median by 0.0 %.

### 4.8 Result (medians; all nineteen quantiles are in the CSV)

| metric | type | +1 (9 d) | +2 | +3 | +4 |
|---|---|---|---|---|---|
| cases | new | **505** | **404** | **416** | **404** |
| cases | cumulative | **14 506** | **14 912** | **15 331** | **15 736** |
| deaths | new | **301** | **240** | **248** | **240** |
| deaths | cumulative | **7 367** | **7 610** | **7 862** | **8 108** |

Weekly-equivalent new cases (dividing by the day-of-week exposure and multiplying by 7):
**392.5, 404.0, 416.0, 404.0** against the anchor week's 435, the Sunday week's 398 and
`W_now` 417.0. Weekly-equivalent deaths: **234.1, 240.0, 248.0, 240.0** against 266, 247 and
`W_now` 249.5.

The `+1` median of 505 over 9 days decomposes as the **observed 106** (26–27 December) plus
**399 over the remaining seven days = 57.0/day**, against the realised 53.0/day over the two
observed days and 62.1/day over the anchor week — the holiday and disruption terms in between.

Identity: `+1` cumulative = anchor + `+1` new **at every quantile** (14 001 + 427 = 14 428 at
lo90, 14 001 + 505 = 14 506 at the median, 14 001 + 600 = 14 601 at hi90; 7 066 + 249 = 7 315,
7 066 + 301 = 7 367, 7 066 + 374 = 7 440). At `+2…+4` the cumulative quantiles are taken of the
path-wise cumulative sums, so they are **not** the sums of the `new` quantiles — the `+4`
cumulative hi90 of 16 188 is 2 187 above the anchor, while the four `new` hi90s sum to 2 283.

**Interval width.** The 90 % width divided by the median is **0.34, 0.51, 0.65, 0.82** for cases
and **0.42, 0.60, 0.73, 0.91** for deaths. It widens with horizon for three compounding reasons:
the growth uncertainty integrates (a ±0.030 log/week sd on `b`, scaled 1.20, becomes ±0.15 log
by the `+4` centre, 4.21 weeks out), the growth random walk and the regime step accumulate, and
the reporting-layer events multiply. It does **not** widen between `+1` and `+2` as fast as the
bare horizon would suggest, because `+1` is a 9-day window (more counts, less Poisson noise
relative to the mean) and **two of those nine days are observed with probability 0.95/0.90**.
Deaths are wider than cases at every horizon because they carry the case uncertainty **plus**
the ratio uncertainty (`RHO_BAR_SD` 0.061 and a drift sd of 0.022/week) **plus** the
harmonisation step. The case band is narrower than last round at every horizon
(0.34/0.51/0.65/0.82 against 0.37/0.51/0.64/0.81 — effectively unchanged at `+2…+4` but
narrower at `+1`), the deliberate consequence of `SD_SCALE_CASES` 1.30 → 1.20 offset by the
extra reporting-event mass.

### 4.9 Independent benchmarks for the `+4` week (`_sensitivity.py`)

| benchmark | cases | deaths |
|---|---|---|
| last Sunday week persists | 398 | 247 |
| anchor (Friday) week persists | 435 | 266 |
| mean of the last three Sunday weeks | 422 | 247 |
| 5-week trend extrapolated | 378 | 246 |
| 8-week trend extrapolated | 404 | 261 |
| 13-week trend extrapolated | 403 | 258 |
| epiforecasts growth centre (−0.035/wk, data to 2026-12-18) | 365 | 219 |
| epiforecasts growth 90 % band | 183 … 747 | 110 … 447 |
| **this forecast (median)** | **404** | **240** |
| **this forecast (90 % band)** | **265 … 597** | **155 … 374** |

The case median sits exactly on the 8-week and 13-week trend extrapolations and between the
last Sunday week (398) and the three-week mean (422). The death median (240) is below every
persistence benchmark (246–266) and above the epiforecasts centre (219); the gap to persistence
is the gentle downward reversion of the ratio (0.5983 → 0.5920) acting on a declining case
path, and it is bracketed by `RHO_REALISED_ONLY` (+0.8 %) and `RHO_EWMA_ONLY` (−6.2 %). The
90 % bands contain every benchmark except the extremes of the epiforecasts interval.

### 4.10 Sensitivity (one judgment call at a time, 120 000 paths each)

Effect on the `+4` new-cases / new-deaths median, largest first:

```
CALIB_FULL            -7.4% / -5.0%     PHARMA_M2            -7.2% / -7.1%
HARMON_CERTAIN         0.0% / +7.1%     CONTROL_CERTAIN      -6.7% / -6.7%
RHO_EWMA_ONLY          0.0% / -6.2%     RESURGE_CERTAIN      +4.5% / +4.6%
NO_RESURGENCE         -3.5% / -3.3%     NO_POST              +3.0% / +2.9%
NO_CALIB              +2.5% / +1.7%     NO_CONTROL           +2.2% / +2.5%
RHO_DRIFT_UP           0.0% / +2.5%     RHO_DRIFT_DOWN        0.0% / -2.5%
RHO_MIX_ONLY           0.0% / +2.1%     MOBILITY_CERTAIN     +2.0% / +0.8%
FULL_POST             -1.5% / -1.7%     FLAT_HEAVY           +1.7% / +1.7%
LEVEL_ALL_7D          +1.5% / +1.7%     NO_MOBILITY          -1.7% / -0.8%
BMA_ONLY              -1.2% / -1.2%     NO_HOLIDAY           -0.7% / -0.8%
KISANGA_BIG           +0.5% / +0.8%     NO_KISANGA           -0.2% / -0.4%
```
Everything else moves the `+4` median by ≤ 1 %. **No single judgment call moves the central
forecast by as much as 8 %, and the 90 % band is 0.82× the median wide**, so the parameter
choices are second-order to the stated uncertainty. The two new pending blocks are deliberately
small at `+4` (they arrive earlier, with 72 % of their mass in `+1`/`+2`).

---

## 5. Deliverable 3.2 — Turning points

### 5.1 Current dynamics, on **new** counts only (never cumulative)

**Cases.** New confirmed cases per Friday-week over the last seven: 464, 438, 446, 492, 414,
490, 408, **435**; per Sunday-week over the last six: 454, 480, 474, 438, 431, **398**. The
day-of-week-neutral daily rate is 62.1 at 7 days, 60.2 at 14, 63.5 at 21 and 62.4 at 28; with
the two post-anchor days, 60.1 / 59.3 / 62.6 / 61.8. The BMA slope is **−2.04 %/week**; the
13-week slope is **−0.88 %/week**; the 3-week slope is **−5.78 %/week**; the central growth
after the named effects and the calibration shift is **−2.04 %/week**, a **halving time of
34 weeks** and an **Rt proxy of 0.956** at Tg = 15.3 d. Rt proxies from the individual look-back
slopes run 0.875 (3-week) to 0.992 (4-week), with the 13-week at 0.981. **The regime is a slow decline from a long
plateau — the first round in which the central read is a decline rather than a flat line.**

**Deaths.** New confirmed deaths per Friday-week: 244, 230, 243, 250, 264, 286, 225, **266**;
per Sunday-week: 239, 250, 302, 251, 244, **247**. The neutral daily rate is 38.0 at 7 days,
35.1 at 14, 37.0 at 21 and 37.2 at 28; with the post-anchor days, 36.2 / 34.4 / 36.4 / 36.7.
The BMA slope is **−0.37 %/week** (blended), the 13-week slope **+0.92 %/week** and the 3-week
slope −3.56 %/week. The weekly death:case ratio moved 0.584 → 0.551 → **0.612** on the Friday
grid and 0.566 → **0.621** on the Sunday grid, against the cumulative 0.505. **Deaths are
flatter than cases, with a ratio that is at the top of its recent range and a target just
below it.**

Each metric's regime is determined from **its own** series: the bands below are built on the
metric's own realised log sd (`U_cases` 0.0903, `U_deaths` 0.0891) and on its own `W_now`
(417.0 and 249.5 per week).

### 5.2 How the probabilities come out of the Numbers distribution

For each of the 400 000 paths and each horizon `k`, the window's **new** count is converted to a
weekly-equivalent rate (divide by the window's day-of-week exposure, multiply by 7), and
`r = log(rate_k ÷ W_now)` is the **net** change at the end of `+k` against now — the endpoint,
not the extreme touched, so an up-then-down path is classified by where it ends.

```
continued_trend : |r - mu_k| <= b_k
reacceleration  : r > mu_k + b_k  AND  r > theta_k
peak_decline    : r < mu_k - b_k  AND  r < -theta_k
plateau         : everything else   (a net near-zero change that is nonetheless off-trend)
```

`mu_k` is **the continuation of the current growth regime only**: `g_central × (weeks from the
anchor-week centre)` for cases, plus the ratio's OU convergence and drift for deaths. The
one-off reporting and pending-block terms of §4.5 are **deliberately excluded** from `mu_k`, a
change from the previous round, which folded the mobility uplift into it. The reason is the
specification's own rule that the regimes are defined on the *reported* series and reporting
artifacts may change them: a holiday-driven reported dip is not "the current regime persisting",
and neither is a backlog- or mobility-driven rebound. `b_k = max(0.105 + 0.022k, 0.90 U)` and
`theta_k = max(0.115 + 0.027k, 0.90 U)`; the `U` floor does not bind at any horizon
(0.90 × 0.090 = 0.081 against b₁ = 0.127).

In net-level terms (`_coherence.py`), for **cases** (`W_now` = 417.0/wk):

| k | mu_k | `continued_trend` band around now | `peak_decline` needs below | `reacceleration` needs above | median rate |
|---|---|---|---|---|---|
| +1 | −2.19 % | −13.9 % … +11.1 % | −13.2 % (362/wk) | +15.3 % (481/wk) | 392.5 |
| +2 | −4.47 % | −17.7 % … +10.9 % | −15.5 % (352/wk) | +18.4 % (494/wk) | 404.0 |
| +3 | −6.42 % | −21.1 % … +11.0 % | −17.8 % (343/wk) | +21.7 % (507/wk) | 416.0 |
| +4 | −8.33 % | −24.4 % … +11.2 % | −20.0 % (334/wk) | +25.0 % (521/wk) | 404.0 |

and for **deaths** (`W_now` = 249.5/wk): mu −2.01 / −3.78 / −4.99 / −6.18 %, bands
−13.7…+11.3 %, −17.1…+11.7 %, −19.9…+12.7 %, −22.7…+13.8 %, with `peak_decline` below
216/211/205/200 per week and `reacceleration` above 288/295/304/312; median rates 234.1, 240.0,
248.0, 240.0.

The probabilities are the **path weights falling in each bin** — never a classification of the
median. The resulting median rate ÷ `W_now` is 0.941, 0.969, 0.998, 0.969 for cases and 0.938,
0.962, 0.994, 0.962 for deaths, and `P(rate > now)` is 0.28, 0.41, 0.49, 0.44 and 0.29, 0.40,
0.48, 0.43.

### 5.3 Result

| metric | event | +1 | +2 | +3 | +4 |
|---|---|---|---|---|---|
| cases | continued_trend | 0.75 | 0.67 | 0.62 | 0.59 |
| cases | any_substantial_change | 0.25 | 0.33 | 0.38 | 0.41 |
| cases | plateau | 0.03 | 0.09 | 0.13 | 0.14 |
| cases | peak_decline | 0.19 | 0.15 | 0.11 | 0.14 |
| cases | reacceleration | 0.03 | 0.09 | 0.14 | 0.13 |
| deaths | continued_trend | 0.68 | 0.63 | 0.60 | 0.57 |
| deaths | any_substantial_change | 0.32 | 0.37 | 0.40 | 0.43 |
| deaths | plateau | 0.03 | 0.08 | 0.10 | 0.10 |
| deaths | peak_decline | 0.23 | 0.17 | 0.14 | 0.18 |
| deaths | reacceleration | 0.06 | 0.12 | 0.16 | 0.15 |

Reading:

* `continued_trend` falls with horizon as the predictive distribution widens past a band that
  grows more slowly — the standard shape, and the modal event at every horizon for both metrics.
* `peak_decline` **dominates at `+1`** (0.19 cases, 0.23 deaths) and then falls, while
  `reacceleration` rises from 0.03 to 0.14 (cases) and 0.06 to 0.16 (deaths). This ordering is
  the opposite way round from an ordinary widening and it comes almost entirely from §4.5: the
  holiday and disruption losses sit in `+1`/`+2` and push the reported count down, the two
  observed days of `+1` are themselves 11 % below the anchor week, and the backlog catch-up and
  the mobility uplift sit in `+3`/`+4` and push it up. The spec is explicit that the regimes are
  defined on the reported series, so reporting artifacts may change them — here they do, and
  they are the dominant reason the probabilities are **non-monotone** (cases `peak_decline`
  0.19 → 0.15 → 0.11 → 0.14).
* `plateau` grows from 0.03 to 0.14 because with `mu_k` now reaching −8.3 % at `+4`, the region
  "off-trend but within ±theta of now" is much larger at long horizons than at `+1`, where the
  trend band already covers nearly all of it.
* Deaths carry more `any_substantial_change` than cases at `+1` and `+2` (0.32, 0.37 against
  0.25, 0.33) because the death path carries the ratio uncertainty and the harmonisation step on
  top of the case path; by `+4` the two converge (0.43 against 0.41) as the case growth
  uncertainty catches up.

---

## 6. Deliverable 3.3 — Spillover

Neighbour set (DRC's nine land-border neighbours): **Angola, Burundi, Central African Republic,
Republic of the Congo, Rwanda, South Sudan, Tanzania, Uganda, Zambia**. Kenya and Nigeria are
*not* in the set — they had isolated imported cases and no land border with the DRC, and both
have now been declared free (23 December and 7 December).

### 6.1 The base rate

The hazard clock starts at **Uganda's last confirmed case, 2026-06-21**, and runs to the anchor:
**187 days = 26.714 event-free weeks**. Two index cases occurred outside the DRC in that
stretch (Kenya, Nigeria), both acquired via Uganda rather than directly from a DRC land border,
so they are counted at 0.3 each: `OBS_EVENTS = 0.60`. With a Gamma(1.2, 9.0) prior on the weekly
ANY hazard,

```
kappa_raw = (1.2 + 0.60) / (9.0 + 26.714) = 0.05040 per week
```

scaled for current incidence by `(anchor week ÷ mean weekly over the stretch)^0.65` =
`(435 ÷ 484.9)^0.65 = 0.9319`, and by `KAPPA_UPLIFT = 1.25`:

```
kappa = 1.25 x 0.05040 x 0.9319 = 0.05871 per week
```

`KAPPA_UPLIFT` rises **1.18 → 1.25**, for reasons that are all dated inside the window and all
on the **exit** side rather than the far side: the **Beni and Oicha entry/exit health
checkpoints abandoned since about 25 December** over unpaid bonuses, which sit on the main land
exits of the province that now carries 70 % of national incidence and feeds the two largest
measured crossings into Uganda (Kamango/Busunga 9 158 and Mutwanga/Mpondwe 7 326 passengers a
week); North Kivu's point-of-entry completeness 87.0 % → 78.3 % with only 16 of 23 strategic
sites declared; Haut-Uélé at 5 of 17 (29 %); Sud-Ubangi with only 46.6 % of its points
activated; Tshopo at 13 of 26 on Sunday 27 December because 13 private river ports close for
tax reasons; the Flowminder surge peaking on 28 December; a confirmed case notified at Watsa on
27 December **imported from Beni**, demonstrating long-range exportation out of that focus; and
the South Sudan PHSA's measured arrivals (5 163 at Nabanga in early December plus ~2 100 being
verified; record daily crossings at Kaya on 5 December). Against that: 26.7 event-free weeks,
Kenya and Nigeria declared free, Kisangani's mandatory 24-hour pre-boarding clearance from
24 December, and Ituri declaring 61–62 of 62 point-of-entry sites with 96 % of 149 958 passages
screened on 24 and 26 December. The uplift stays modest because **Flowminder measures internal,
not cross-border, movement** — a limitation recorded rather than papered over.

The hazard exposure opens at the **information cutoff**, not at the anchor: 0.714, 1.714, 2.714
and 3.714 weeks for `+1…+4`. Expected number of imports into any neighbour by `+4` is
0.0587 × 3.714 = **0.218**.

### 6.2 Allocation across the nine neighbours

Per path, the province split is drawn from a Dirichlet centred on the **same in-repo split as
§3.3** (concentration 120), each province's weekly confirmed count is multiplied by a province
under-ascertainment factor, apportioned to the health zones adjoining each neighbour, and
combined as

```
w_i  ∝  pressure_i^0.65 × (movement_i × entry_restriction_i)^0.75 × detection_i × exit_leak_i
lambda_i = kappa × w_i / Σ w
```

Changes this round, each with its in-repo or cited warrant:

* **Uganda: North Kivu 0.64 → 0.66, Ituri 0.26 → 0.23.** Beni, Oicha, Mutwanga, Kyondo,
  Kalunguta, Vuhovi, Katwa, Butembo and Lubero all carry a confirmed case to 2026-12-27 and
  Mabalako to 12-26; the Uganda-facing Ituri zones are ageing (Ariwara last 12-19, Mahagi 12-01,
  Aru 11-27, Tchomia 10-29) and Ituri's national share has fallen to 0.281.
* **South Sudan: Haut-Uélé 0.34 → 0.36, Ituri 0.12 → 0.11.** Watsa carries a confirmed case to
  27 December and Isiro to 23 December.
* **Rwanda: North Kivu 0.07 → 0.06.** Kibirizi (Rutshuru) last notified 2026-11-22.
* **`PROV_UNDERASC`**: North Kivu 1.20 → **1.25** (checkpoints abandoned; Oicha and Biena strike
  actions; follow-up 65.4 % with Mutwanga 30.4 % and 1 107 Beni contacts never seen; 74 burial
  alerts deferred, 57 at Beni; arson on 26 December; MSF's two-thirds community-death read for
  Butembo); Ituri 1.15 → **1.20** (four largest zones not transmitting follow-up on 27 December;
  12 % swab failures; Teturi and Lwemba attacks; CODECO at Drodro; IOM's water contract for 21
  points of control terminated); Haut-Uélé 1.55 → **1.75** (point-of-entry completeness back to
  29 %; no contact data at all on 26 December; Rungu at 45.6 %); Tshopo 2.00 → **2.60** (the
  Kisanga cluster absent from the published figures; 87 % of validated alerts not isolated; no
  burial and no swab on 26 December with 73 alerts deferred); Bas-Uélé 2.40 → **2.60**;
  Sud-Ubangi 2.30 → **2.40**; Nord-Ubangi held at 2.80.
* **`PROV_MIN_WEEKLY`**: Nord-Ubangi 1.5 → **0.8** (the province passed 42 days on about
  21 December and WHO counts it at 42 days as of 23 December); **Tshopo new at 8.0**, the
  weekly-equivalent of the Kisanga cluster at a 0.6 death:case ratio over ~4.5 weeks — the same
  block the Numbers model prices as `KISANGA`, so the two deliverables price it once each and
  identically in origin.
* **`MOVEMENT["South Sudan"]` 0.22 → 0.28** on the measured early-December arrivals at Nabanga
  and the record daily crossings at Kaya. Tanzania 0.10 → 0.11 and Zambia 0.08 → 0.09 on the
  Nature Health ranking, which places both in its high-risk quartile; I could not reconcile that
  study's ordering of Zambia and Tanzania against Rwanda and Burundi with the land-border
  geography, so the adjustment is deliberately tiny and is recorded as unresolved.
* **`DETECTION["South Sudan"]` held at 0.32.** Down: the Medair border screening centre at
  Aboroto burned down on 23 November; MSF suspended all activity in Yei County from 17 November
  for at least three months; only 7 of 15 isolation units ready and 28 of 120 ambulance-crew
  posts filled. Up: 114 alerts from 15 counties worked up with laboratory testing by
  9 December. The two cancel.

Resulting share of the total hazard: **Uganda 78.6 %**, Rwanda 10.2 %, South Sudan 3.5 %,
Central African Republic 2.1 %, Burundi 1.8 %, Republic of the Congo 1.6 %, Tanzania 0.9 %,
Zambia 0.8 %, Angola 0.6 %.

### 6.3 Local transmission

`local_transmission` requires an import, then onward transmission, then confirmation inside the
window. `P_onward` is anchored on **Uganda's own 15 imported / 5 local split** in this outbreak
(5 ÷ 20 = 0.25, raised to 0.30 for Uganda because the DRC-facing districts now face a far larger
and nearer epidemic, and set higher where preparedness is weaker: South Sudan 0.40, CAR 0.38,
Republic of the Congo 0.32, Burundi 0.27, Rwanda 0.26, Tanzania 0.22, Zambia 0.20, Angola 0.20).
Confirmation of an onward case within m weeks of the import:
`CONFIRM_BY_LAG = [0.03, 0.20, 0.50, 0.72]` — an onward case cannot plausibly be confirmed in
the same week as the import (one incubation plus one testing cycle), which is why
`local_transmission` at `+1` sits at the 0.001 floor everywhere.

### 6.4 ANY_NEIGHBOUR and the dependence assumption

A single lognormal factor `zeta` with **log sd 0.45** multiplies every neighbour's hazard on a
path. This is a stated, positive-dependence assumption: the dominant unknowns — the true DRC
incidence near the borders, the real intensity of informal crossing, regional detection capacity
— move all nine the same way. `ANY` is then computed path-wise as `1 − Π exp(−lambda_i ζ w_k)`
and averaged, and is finally clipped on the **rounded** values to
`max_i p_i ≤ ANY ≤ min(1, Σ_i p_i)`. Both bounds hold with room: for imports at `+4`,
0.155 ≤ **0.192** ≤ 0.202.

### 6.5 Result and the drivers I could not assess

| neighbour | imported_case +1 … +4 | local_transmission +1 … +4 |
|---|---|---|
| Uganda | 0.032 0.075 0.116 0.155 | 0.001 0.002 0.008 0.016 |
| Rwanda | 0.004 0.010 0.016 0.022 | 0.001 0.001 0.001 0.002 |
| South Sudan | 0.001 0.003 0.005 0.008 | 0.001 0.001 0.001 0.001 |
| Central African Republic | 0.001 0.002 0.003 0.004 | 0.001 0.001 0.001 0.001 |
| Burundi | 0.001 0.002 0.003 0.004 | 0.001 0.001 0.001 0.001 |
| Republic of the Congo | 0.001 0.002 0.003 0.004 | 0.001 0.001 0.001 0.001 |
| Tanzania | 0.001 0.001 0.001 0.002 | 0.001 0.001 0.001 0.001 |
| Zambia | 0.001 0.001 0.001 0.002 | 0.001 0.001 0.001 0.001 |
| Angola | 0.001 0.001 0.001 0.001 | 0.001 0.001 0.001 0.001 |
| **ANY_NEIGHBOUR** | **0.041 0.095 0.145 0.192** | **0.001 0.003 0.010 0.021** |

Against last round, every number is slightly higher (ANY imported at `+4` 0.180 → 0.192) and the
rise is concentrated on Uganda, which is where the deterioration in exit screening is.

**Drivers I could not assess.** (i) Informal crossing volumes — the mobility file measures only
*official* point-of-entry passengers, and the Flowminder briefs measure only *internal*
movement, so the quantity that actually matters for importation is unmeasured in every source
available here. (ii) Whether neighbours' surveillance would confirm and publish an imported case
within days or weeks; `DETECTION` is a judged parameter per country, and the AFRO Q4 readiness
self-assessment shows Travel/Point of Entry falling 5 points to 57 %. (iii) Any neighbour's
genomic confirmation capacity for a non-Zaire ebolavirus — deliberately out of scope under §1.3.
(iv) The Congo-River corridor concern that the Kisanga cluster sharpens runs from Tshopo towards
**Kinshasa**, which is internal to the DRC and therefore outside this deliverable entirely; it
enters only through Tshopo's small CAR and Republic of the Congo river shares.

---

## 7. Deliverable 3.4 — Underreporting (present-state nowcast at the anchor 2026-12-25)

One reporting-rate distribution per metric, reported as three monotone transforms. No horizons.

### 7.1 Deaths: community-death arithmetic, with the excess-mortality floor

```
r_D = f_f · q_f + (1 - f_f) · q_c
```
`f_f` = the **true** share of deaths that occur in care; `q_f` = P(a death in care is confirmed);
`q_c` = P(a community death is confirmed).

**The datum.** INSP publishes a community/total split of confirmed deaths every day. For the
seven days of the anchor week: 28/43, 26/36, 24/38, 26/38, 12/19, 28/43, 25/45 =
**169 of 262 = 0.6450** (INSP's own daily totals sum to 262 against the series' 266 over the
same window — the single 24 December discrepancy). Last round the same calculation gave 0.6429.
**The datum is flat.**

**How the parameters move.** `FF_MEAN` is **held at 0.185**: the datum did not move, and the new
evidence pulls both ways. Down (more deaths outside care): MSF's statement of 22 December,
relayed on 28 December, that **nearly two thirds of Ebola deaths around Butembo occur in
communities** — a second geography after Beni and Mandima; Africa CDC's "more than six in ten"
repeated on 26 December; the Beni case-management pillar's own statement on 27 December that
hospital attendance "has dropped noticeably"; the IRC Beni survey still standing. Up (more
deaths in care): North Kivu held **674 patients at its beds on 27 December** (205 confirmed,
469 suspected) with 454 of 562 beds occupied and 132 admissions that day, and intra-centre
deaths were **20 of 34 on 26 December**.

`QC_MEAN` is **cut 0.385 → 0.370** and its sd widened **0.155 → 0.160**. The post-mortem chain is
measurably more queued than a week ago: North Kivu deferred **76 burial alerts on 26 December
(60 at Beni)** and **74 on 27 December (57 at Beni)**; Tshopo carried out **no safe burial and
took no swab at all on 26 December**, recording 17 failures and deferring 73 alerts, and its
cumulative cover stands at **46 of 64 community deaths (71.9 %)**; Bas-Uélé carried out none on
27 December against its supervisors' strike; Ituri recorded **12 % swab failures** on
26 December; two burial agents were seriously injured at Lwemba on 25 December after the Teturi
attack of 18 December; and on Kisanga island relatives are reported burying bodies quickly to
avoid sampling. Against that, Ituri swabbed 58 of 65 bodies on 26 December and 37 of 40 on
27 December and North Kivu swabbed 65 bodies without failure on 26 December — the channel is
strained, not broken, which is why the move is small and the width carries the ambiguity.
`QF_MEAN = 0.930` (sd 0.040) is held.

**The floor.** Reuters' satellite-cemetery excess-mortality read at Bunia (official Ebola toll
707 against > 1 000 excess deaths in early November) is applied as a **soft one-sided floor** at
`r_D ≥ 0.36`, softness 0.050, weight 0.35 — weighted down because excess deaths include indirect
mortality and because Bunia is the best-covered zone in the country, not the nation.

### 7.2 Cases: CFR triangulation, then the direct statements

```
r_C = r_D × CFR_true ÷ CFR_reported_eventual
```
`CFR_reported_eventual` is `deaths(anchor) ÷ cases(anchor − L)` over a lag grid L = 8…16 days:
**0.5237 … 0.5420, median 0.5322** (the crude cumulative CFR is 7 066 ÷ 14 001 = **0.5047**, and
the resolved-case CFR is 7 066 ÷ (7 066 + 3 945) = **0.6417**). `CFR_true` has a prior of
**N(0.395, 0.072)** truncated to 0.25–0.58, from the EClinicalMedicine meta-analysis (32.8 %,
CI 25.8–40.2), the BMC scoping review's 25–51 % and the modelled IFR of 0.46.

Likelihoods on `r_C`:

| constraint | form | weight | change |
|---|---|---|---|
| Africa CDC "30–40 % of cases detected"; AP "about a third" | N(0.333, 0.080) | 1.00 | held |
| WHO "two to four times official figures" | soft box [0.25, 0.50], softness 0.055 | 0.55 | held |
| epiforecasts 90 % CrI (13 566 confirmed against 19 996–39 907 infections at 2026-12-18) | soft box **[0.340, 0.698]**, softness 0.070 | **0.45** (0.35) | **raised**: the build is 7 days behind the anchor, not 24 |
| Imperial College/INRB/WHO: **34 % (33–36 %)** of infections detected, with an alternative fit at 40 % (39–41 %), data to 2026-12-02 | soft box **[0.33, 0.41]**, softness 0.065 | **0.30** (0.18) | **replaced and raised**: the 46 % read of the 2026-11-08 deck is superseded |
| IRC Beni care-avoidance read, now corroborated by the Beni case-management pillar and by MSF on Butembo | soft one-sided ceiling [0, 0.42], softness 0.060 | 0.25 | held |

The Imperial change is the single most consequential input of this deliverable this round:
`BOX_D_OLD` in `_ur_sensitivity.py` shows that keeping the old [0.45, 0.48] box would return
`r_C` 0.359 instead of 0.348. A caveat is kept rather than hidden: the deck's denominator is
*infections*, not symptomatic cases, so using it as a box on `r_C` understates `r_C` by the
asymptomatic/pauci-symptomatic fraction, which is why the weight is 0.30 and not 1.00.

Effective sample size of the weighted posterior: **160 555 of 400 000**.

### 7.3 Result

| metric | quantity | lo90 | median | hi90 |
|---|---|---|---|---|
| cases | reporting_rate | 0.266 | **0.348** | 0.442 |
| cases | underreporting_rate | 0.558 | **0.652** | 0.734 |
| cases | underreporting_factor | 2.26 | **2.87** | 3.76 |
| deaths | reporting_rate | 0.366 | **0.485** | 0.621 |
| deaths | underreporting_rate | 0.379 | **0.515** | 0.634 |
| deaths | underreporting_factor | 1.61 | **2.06** | 2.73 |

The three quantities are exact monotone transforms of one distribution, computed from the
**rounded** reporting rate so the published CSV is self-consistent:
`underreporting_rate[i] = 1 − reporting_rate[18−i]` and
`underreporting_factor[i] = 1 ÷ reporting_rate[18−i]`, so the bounds swap sides
(`underreporting_rate` lo90 = 1 − 0.442 = 0.558 ✓; `underreporting_factor` lo90 = 1 ÷ 0.442 =
2.26 ✓). The validator checks all 38 transforms.

Posterior medians: `f_f` 0.185, `q_c` 0.383, `q_f` 0.929, `CFR_true` 0.385, model community
share 0.646 (against the datum 0.645). Implied true cumulative at the anchor:
**14 001 ÷ 0.348 ≈ 40 200 cases** and **7 066 ÷ 0.485 ≈ 14 570 deaths**, an implied true CFR of
**0.363** — consistent with the `CFR_true` prior, as it must be by construction.

Against last round (0.361 / 0.494) both rates fall, by 0.013 and 0.009. The decomposition from
`_ur_sensitivity.py`: the Imperial replacement accounts for −0.011 on cases and −0.008 on
deaths and the `q_c` cut for a further −0.002 and −0.003, which together account for the whole
move; the epiforecasts weight rise is worth less than 0.001 either way (`NO_BOX_C`, which
removes that box entirely, moves `r_C` by only −0.003). **This is the first round in which the external modelling evidence and the in-repo
community-death arithmetic point the same way.**

### 7.4 Signals I could not assess

* **No serological survey, no capture–recapture study and no death-registration comparison
  exists for this outbreak**, so none of these numbers can be validated directly.
* **The community-death share is itself a contested quantity.** `other_findings_summary.json`
  still flags, unresolved, that AP (15 November) put "about one-third" of deaths in the
  community while Africa CDC, WHO and MSF put it above 60 %. `_ur_sensitivity.py` shows what the
  AP figure would do: `r_C` 0.298, `r_D` 0.366 — again the single largest sensitivity in the
  whole nowcast. I use the INSP daily splits because they are in-repo, dated, daily and
  nationally defined, but the discrepancy is real and unresolved.
* **The Kisanga island cluster is a direct, local measurement of under-ascertainment that I
  could not convert into a national number.** More than 30 community deaths accumulated from
  late November in a health zone of the provincial capital and were confirmed only on
  26 December, with no case count published. It is consistent with a reporting rate near the
  low end of the interval, but one cluster in a province carrying 1 % of national incidence
  cannot move a national estimate, so it is recorded and not used quantitatively in 3.4 (it is
  used in 3.1 and 3.3, where it belongs).
* **The Reuters rebel-held discrepancy** (44 cases / 24 deaths locally against 11 / 7 published)
  is a 4× local under-ascertainment read, but it covers an unnamed and evidently small set of
  health zones; it is priced in 3.1 as a pending block and used only qualitatively here.
* **Suspected cases never tested** cannot be counted: the suspected-case series in the repo stops
  at 2026-08-04, so the denominator of "tested ÷ suspected" is not available at the anchor. The
  nearest available proxies are the daily alert cascades (26 December: 5 006 alerts, 466
  validated, 382 investigated, 232 transferred; 27 December: 3 953 / 361 / 282 / 180), which
  measure the investigation gap but not the testing gap.
* **Contact-follow-up gaps** enter only qualitatively: the national denominator moved from
  7 698 to 24 106 to 23 018 over three days as provinces dropped in and out, so the follow-up
  rate cannot be used as a quantitative ascertainment estimator.
* **Province-level heterogeneity is not propagated.** A single national reporting rate is
  reported, although the Imperial deck's own province estimates range from 20 % (North Kivu,
  Butembo and rest) to 62 % (Haut-Uélé). With ~98 % of new cases in Ituri and North Kivu — and
  North Kivu, the lowest-ascertainment province in that deck, now carrying 70 % of them — this
  simplification probably biases the national rate **upward**, which is an argument the model
  does not make for itself.

---

## 8. Deliverable 3.5 — Late reporting (cohort week 2026-12-21 → 2026-12-27)

The cohort is the cases (by symptom onset) and deaths (by date of death) in the seven days
ending `current_week_ending` = 2026-12-27 **that will eventually be reported as confirmed**.
Never-reported cases and deaths are 3.4's business, not this one's. The cohort week ends **two
days after the anchor**, and both of those two days are observed (§0.1), so the week's reported
total (398 cases, 247 deaths) is known even though it is not the cohort.

### 8.1 Delay model

A gamma mixture per metric, with each component's mean multiplied by a path-level
lognormal(−½σ², σ), σ = 0.30, carrying between-province dispersion:

**Cases** — four components:

| component | share | mean (days) | why |
|---|---|---|---|
| fast (already a listed contact or in isolation) | **0.155** (0.175) | 4.5 | national contact follow-up 80.0 % → **71.2 %** over the cohort week, North Kivu 65.4 %, Mutwanga 30.4 %, Beni 60.1 % with 1 107 contacts never seen against an influx of 1 137 new ones; Ituri's four largest zones transmitted nothing on 27 December; of 361 validated alerts only 282 investigated and 180 transferred |
| mid (ordinary presentation → laboratory) | remainder | **9.0** (8.6) | a laboratory backlog reappeared in North Kivu — 26 samples pending on 23 December, 38 in progress on 24 December — and Haut-Uélé still reports only 3 of its 13 laboratories (23.1 %) on every day of the week |
| slow (first found at or after death) | **0.31** (0.29) | 15.0 | North Kivu's positivity was 32 % on death and other samples against 19.2 % on new samples (24 December), and the Kisanga island cluster was found only through post-mortem sampling after more than 30 community deaths |
| reconciliation | **0.06** (0.05) | 26.0 | the Kisanga cluster will be entered retrospectively and the Reuters rebel-held discrepancy has stood for three weeks |

**Deaths** — three components:

| component | share | mean (days) | why |
|---|---|---|---|
| fast (death inside a treatment centre) | **0.399** (0.355) | 1.5 | the **measured** facility share of the cohort week's confirmed deaths: 97 of 243 (12-21 14/38 in centre, 12-22 12, 12-23 7, 12-24 15, 12-25 20, 12-26 20, 12-27 9). The sd is widened 0.08 → 0.085 because one day drives much of the rise (26 December, when North Kivu published no clinical data) |
| slow (community death → alert → burial → swab) | remainder | **7.0** (6.3) | the burial queue lengthened sharply: North Kivu deferred 76 alerts on 26 December (60 at Beni) and 74 on 27 December (57 at Beni); Tshopo did none on 26 December, deferring 73 with 17 failures; Bas-Uélé none on 27 December; the Beni morgue needed cross-cutting national support to decongest on 23 December |
| reconciliation | **0.07** (0.06) | 26.0 | as above |

**End-of-year delay inflation.** With probability **0.55** — the *same* probability as the
Numbers model's `P_HOLIDAY`, by construction and checked by the validator — every component mean
is inflated by N(0.12, 0.07) truncated to [0, 0.40]. The cohort's reports arrive in the week
containing 1 January (`+1`) and after, and the notification degradation of 26–27 December is
already in the record.

60 000 scenarios are drawn. On **each** scenario the onsets are spread uniformly over the seven
cohort days and the identities hold **exactly**:
`unreported_this_week = Σ_k late_report_+k + still_unreported_+4` and
`still_unreported_+k = unreported_this_week − Σ_{j≤k} late_report_+j`. The maximum path-wise
residual is **4.4 × 10⁻¹⁶** for cases and **3.5 × 10⁻¹⁶** for deaths. Quantiles are then taken
*of the scenarios*, so the identities hold only approximately for the medians (the gap is
**0.009** for cases and **0.014** for deaths); at every quantile level `still_unreported` is
non-increasing in k and ≤ `unreported_this_week`, which the validator checks.

### 8.2 Result (medians; 90 % intervals in brackets)

| metric | quantity | 0 | +1 | +2 | +3 | +4 |
|---|---|---|---|---|---|---|
| cases | unreported_this_week | **0.895** [0.804, 0.952] | | | | |
| cases | late_report_fraction | | **0.435** [0.273, 0.557] | **0.267** [0.151, 0.345] | **0.101** [0.046, 0.189] | **0.044** [0.014, 0.090] |
| cases | still_unreported_fraction | | **0.458** [0.269, 0.667] | **0.190** [0.078, 0.367] | **0.083** [0.026, 0.206] | **0.039** [0.009, 0.120] |
| deaths | unreported_this_week | **0.622** [0.493, 0.743] | | | | |
| deaths | late_report_fraction | | **0.435** [0.319, 0.518] | **0.114** [0.030, 0.224] | **0.025** [0.008, 0.088] | **0.013** [0.004, 0.030] |
| deaths | still_unreported_fraction | | **0.174** [0.068, 0.368] | **0.064** [0.020, 0.152] | **0.035** [0.008, 0.081] | **0.020** [0.003, 0.058] |

Median mean delay: **11.7 days for cases, 6.3 days for deaths**.

### 8.3 Reading

Only **10.5 %** of the cohort's eventually-reported cases, and **37.8 %** of its
eventually-reported deaths, are in the books by 2026-12-27. Both figures are worse than last
round (12.3 % and 38.9 %), for three measured reasons: the fast (contact-listed) case share fell
with the contact-follow-up collapse, the mid and slow case means lengthened with the laboratory
backlog and the post-mortem positivity gap, and the deaths slow mean lengthened by 0.7 days with
the burial queue. The one offsetting move is the deaths fast share, which rose with the measured
facility share of deaths from 0.355 to 0.399 and keeps the deaths cohort from slowing as much as
the cases cohort.

Deaths remain much faster than cases because two fifths of them occur inside a treatment centre
where the patient is already confirmed, so the "delay" is a day or two of notification; the rest
run through the alert → burial → post-mortem-sampling chain, which is now visibly queued. By
`+4`, **96.1 %** of the cohort's eventually-reported cases and **98.0 %** of its
eventually-reported deaths have arrived; the residual 3.9 % and 2.0 % is the retrospective
reconciliation tail, which is deliberately fatter this round because of Kisanga.

---

## 9. Cross-deliverable coherence (Step 4) — `_coherence.py`

### 9.1 Numbers ↔ turning points

They are the **same 400 000 paths**. §5.2 shows the classification: each path's window count is
converted to a weekly-equivalent rate and binned; the probabilities are path weights. Nothing is
classified from the median. Two consistency reads:

* The Numbers' median weekly-equivalent rate ÷ `W_now` is 0.941, 0.969, 0.998, 0.969 for cases —
  all inside the `continued_trend` band (−13.9 %…+11.1 % at `+1`, widening to −24.4 %…+11.2 % at
  `+4`), which is why `continued_trend` is the modal event at every horizon for both metrics.
* The `peak_decline` → `reacceleration` crossover between `+1` and `+3` is the **same**
  holiday / disruption / backlog / mobility structure that produces the Numbers' mean reporting
  multipliers of 0.958, 0.989, 1.045, 1.037 and the `+1` dip in the median weekly-equivalent
  (392.5 against 416.0 at `+3`). One mechanism, two deliverables.

### 9.2 Numbers ↔ underreporting

3.1 forecasts **reported** counts, so ascertainment enters it only through *changes* in
reporting over the window. §4.7: **stable ascertainment is assumed in the mean**
(`ASCERT_DRIFT_MEAN_DAY = 0`), with a path-level drift sd of 0.0028/day and the explicit
reporting events of §4.5 carrying the uncertainty.

Under that assumption, 3.4's rates map the forecast onto true counts:

| | reported | ÷ reporting rate | implied true | implied true CFR |
|---|---|---|---|---|
| anchor cases | 14 001 | 0.348 | ≈ **40 190** | |
| anchor deaths | 7 066 | 0.485 | ≈ **14 575** | **0.363** |
| `+4` cumulative cases (median) | 15 736 | 0.348 | ≈ **45 170** | |
| `+4` cumulative deaths (median) | 8 108 | 0.485 | ≈ **16 720** | **0.370** |

The implied true CFR is stable at 0.363 → 0.365 → 0.367 → 0.369 → 0.370 across the window and
sits inside the `CFR_true` prior (0.385 posterior median, 0.25–0.58 support) — the two
deliverables do not contradict each other on the true severity. The implied true cumulative
infections at the anchor (≈ 40 200) sit above the epiforecasts 90 % band of 19 996–39 907 at
2026-12-18, by about 1 %, which is what a week of growth plus 435 further confirmations should
add; the two are consistent.

**Keeping the reported death-to-case relationship consistent with the different ascertainment of
cases and deaths.** The forecast's reported *cumulative* CFR rises 0.5047 → 0.5079 → 0.5103 →
0.5128 → 0.5153, because the forecast weekly ratio (0.594–0.596) is above the historical average.
The forecast's reported *weekly* death:case of **0.594** at `+2`, divided by `CFR_true` 0.385,
implies a **current-week** `r_D ÷ r_C` of **1.54**, against the **cumulative** 1.39 that 3.4
reports. That gap is not an inconsistency: 3.4's rates are cumulative-to-anchor while 3.1's
windows are current flows, and the gap says that **case ascertainment has deteriorated relative
to death ascertainment in the recent weeks** — which is exactly what the contact-follow-up
collapse, the laboratory backlog and the Kisanga cluster say. It is recorded here as the model's
own statement, not hidden. It is also slightly larger than last round's 1.47, consistent with a
week in which case-finding degraded faster than death-finding.

### 9.3 Late reporting ↔ underreporting

The two partition the missing reports: 3.4 covers reports that **never** arrive, 3.5 the delay
among reports that **do**. The implied share of the cohort's **true** cases and deaths reported
by `+k` is `reporting_rate × (1 − still_unreported_+k)`:

| metric | +1 | +2 | +3 | +4 | ceiling (all-time rate) |
|---|---|---|---|---|---|
| cases | 0.189 | 0.282 | 0.320 | **0.335** | 0.348 |
| deaths | 0.400 | 0.454 | 0.468 | **0.475** | 0.485 |

Both series are increasing, both stay strictly below the all-time rate, and both reach 96.1 % /
98.0 % of it by `+4` — the residual being the reconciliation tail. The `+1` case value of 0.189
says that of 100 true cases with onset in 21–27 December, about 19 will be confirmed and in the
books by 3 January, about 35 ever, and 65 never. For deaths the same statement is 40 by
3 January and 49 ever. Those are harsh but plausible numbers for an outbreak in which 65 % of
confirmed deaths occur outside care, 44.7 % of surveyed Beni households report avoiding care,
and a 30-death cluster in a provincial capital went a month without being detected.

### 9.4 Late reporting ↔ numbers

Late reports arriving inside the horizon windows are part of 3.1's reported counts, and the two
use **one** end-of-year probability: `P_HOLIDAY` = `P_HOLIDAY_DELAY` = **0.55** (checked by the
validator). The magnitudes are consistent too. In a steady state the reported weekly flow equals
true incidence × reporting rate whatever the delay distribution, so 3.1's `+2` weekly-equivalent
of **404 cases** and 3.4's rate of 0.348 pin a true weekly incidence of ≈ **1 160 cases**; for
deaths, 240 ÷ 0.485 ≈ **495**, against `CFR_true` × true cases = 0.385 × 1 160 ≈ **447** — the
11 % gap being the death lag plus the current-week ascertainment gap of §9.2. On the same
identity, the 21–27 December cohort's eventual reported total is about one week of flow, of
which **43.5 %** arrives in the week ending 3 January: ≈ **176 cases** and ≈ **104 deaths**, i.e.
**35 %** of the `+1` window's median counts for both metrics. The `+1` window is therefore
roughly one third backfill of the previous cohort and two thirds current — the quantitative form
of the statement in §3.2 that the 26–27 December fall should not be read as pure incidence.

### 9.5 Spillover ↔ the rest

* **Same anchor, same anchor week.** 3.3's incidence scaling uses the anchor week's **435**
  confirmed cases — the identical number the frame gives 3.1/3.2 (validator check). The model's
  smoothed `W_now` of 417.0 is 4 % lower; using it instead would cut `kappa` by 2.8 %, which the
  spillover JSON records.
* **Same hotspot read.** 3.3's Dirichlet centres are the in-repo province split of §3.3
  (Nord-Kivu 278, Ituri 112, Tshopo 4, Haut-Uélé 4), the very same object that produces
  `RHO_MIX = 0.6040` for the Numbers' `rho_bar`; the validator checks the two dictionaries are
  identical.
* **Same pending block.** The Kisanga cluster is priced once in 3.1 (`KISANGA`, a block of
  ~25 cases arriving in one window) and once in 3.3 (`PROV_MIN_WEEKLY["Tshopo"] = 8.0`, the same
  cluster expressed as a weekly unreported incidence), from the same INSP statement of
  27 December.
* **How the DRC trajectory enters each neighbour.** Each neighbour's hazard is
  `pressure^0.65 × …`, where `pressure` is that neighbour's border health zones' share of the
  anchor week's confirmed cases, inflated by province under-ascertainment. So the 3.1 forecast
  of a slowly declining national count **concentrated in North Kivu (70 %)** with the
  Uganda-facing zones all active to 2026-12-27 is exactly what gives Uganda 78.6 % of the hazard
  and a `+4` import probability of 0.155, while Ituri's quieter Uganda-facing zones (Ariwara,
  Mahagi, Aru, Tchomia) are what keeps that number from being higher. The single biggest
  border-geography change of the round — the abandoned Beni and Oicha checkpoints — raises both
  `KAPPA_UPLIFT` and `PROV_UNDERASC["North Kivu"]`, and both feed Uganda.
* **Same turning-point read.** The `reacceleration` mass at `+3`/`+4` and the `KAPPA_UPLIFT`
  rise come in part from the **same** Flowminder measurement; a round that priced an end-of-year
  surge into the national trajectory but not into the border hazard would be internally
  inconsistent.
* **A small but real tension, recorded.** 3.3's hazard scales with *reported* incidence
  (435/week), while 3.4 says only 35 % of cases are reported. The under-ascertainment
  multipliers (`PROV_UNDERASC` 1.20–2.80) carry part of that gap, and the sub-linear exponent
  (0.65) absorbs the rest into the empirical base rate, which was itself estimated on reported
  counts over the event-free stretch. The two are therefore consistent *in levels* by
  construction, but the elasticity of importation to true (rather than reported) incidence is
  not identified by anything in the record.

---

## 10. What changed this round, and why

1. **Two post-anchor days are observed and used** (47/34 and 59/26), doubly corroborated inside
   the repo by INSP's own stated day-on-day percentage changes, which close exactly against the
   series. The `+1` window is therefore 9 days of which 2 are known.
2. **The previous round's `+1` call resolved almost exactly** (541 against 538 on cases, 326
   against 312 on deaths), while the week ending 27 December came in 9–11 % below what the two-
   and three-week-ahead rounds had put on it. The first fact keeps the near-horizon machinery;
   the second produces the round's first **cases calibration shift** (−0.006/week) and the first
   **narrowing of the case interval** (`SD_SCALE_CASES` 1.30 → 1.20, on a 46-window 90 %
   coverage of 1.000).
3. **The central growth is now a decline**, −2.04 %/week against −0.85 % last round, driven by
   the refreshed epiforecasts build (weight 0.07 → 0.12, centre −3.50 %/week), the BMA on a
   Sunday-week series that has fallen four weeks running, and the calibration shift.
4. **Two new, dated pending blocks** — the Kisangani island cluster and the Reuters rebel-held
   discrepancy — enter the Numbers model additively rather than being left as unquantified
   upside, and the Kisanga block is reused in the spillover model as a Tshopo incidence floor.
5. **`P_HOLIDAY` rises to 0.55 and `P_DISRUPT` to 0.60** because the end-of-year notification
   gap is no longer a forecast: it is visible in the 26–27 December record, alongside abandoned
   checkpoints and spreading strike action.
6. **The underreporting case rate falls 0.361 → 0.348** chiefly because the Imperial/INRB
   ascertainment estimate was republished at 34 % (33–36 %) with data to 2 December, replacing
   the 46 % read that earlier rounds carried and that had been the one external signal pulling
   the estimate up.
7. **Late reporting slows further on cases** (`unreported_this_week` 0.877 → 0.895) on the
   contact-follow-up collapse and the laboratory backlog, while the deaths cohort is held almost
   flat (0.611 → 0.622) because the measured facility share of deaths rose to 0.399.
8. **Spillover rises modestly and concentrates on Uganda** (ANY imported at `+4` 0.180 → 0.192,
   Uganda 0.143 → 0.155) on the abandoned Beni and Oicha exit checkpoints, North Kivu's rise to
   70 % of national incidence, and the measured South Sudan arrivals.

---

## 11. Self-check (`_validate.py`, run on the written CSVs)

**1 002 checks passed, 0 failed.** They cover:

* **Headers** — all five match the specification exactly, column for column.
* **Row counts** — 16 / 40 / 80 / 6 / 18.
* **Interval ordering** — `lo90 ≤ lo80 ≤ … ≤ median ≤ … ≤ hi90` on every one of the
  16 + 6 + 18 = 40 quantile rows; non-negative integers in Numbers; fractions in [0, 1] in
  3.4/3.5; probabilities in [0, 1] in 3.2/3.3; decimal places as specified (3 dp for rates and
  probabilities, 2 dp for the factor and the turning-point probabilities).
* **Numbers** — cumulative ≥ anchor and non-decreasing across horizons at every quantile;
  `+1` cumulative = anchor + `+1` new at **all nineteen** levels for both metrics.
* **Turning points** — `continued_trend + any_substantial_change = 1` and
  `any_substantial_change = plateau + peak_decline + reacceleration`, exactly, at all eight
  metric × horizon cells, after 2-dp rounding is repaired on the largest change bin.
* **Spillover** — the neighbour set is exactly the nine land-border neighbours plus
  `ANY_NEIGHBOUR` and never includes DRC; non-decreasing in k; `local ≤ imported` at every cell;
  `max_i p_i ≤ ANY ≤ min(1, Σ_i p_i)` on the **rounded** values at all eight event × horizon
  cells.
* **Underreporting** — `reporting_rate ∈ (0, 1]`; `underreporting_rate[i] = 1 − reporting_rate[18−i]`
  and `underreporting_factor[i] = 1 ÷ reporting_rate[18−i]` at all 19 levels × 2 metrics, on the
  published figures themselves.
* **Late reporting** — `still_unreported` non-increasing in k and ≤ `unreported_this_week` at
  every quantile level; horizon 0 only for `unreported_this_week`; `horizon_week_ending` equals
  the matching `horizon_date`; the path-wise identities exact to 4 × 10⁻¹⁶.
* **Shared frame** — `(forecast_date, anchor_date)` is the single pair (2026-12-29, 2026-12-25)
  across all five CSVs, and `days_from_anchor` / `horizon_date` are identical in the three CSVs
  that carry them; `current_week_ending` is 2026-12-27 in 3.5.
* **Step-4 relationships** — stable ascertainment assumed; `r_D ÷ r_C` equals
  `CFR_rep ÷ CFR_true` to within 0.02; spillover uses the frame's anchor week and the Numbers'
  province split, bit-identical; `P_HOLIDAY` is shared between 3.1 and 3.5; the cohort bridge is
  increasing and stays below the all-time rate at every horizon; the community-share datum
  reconciles with the quoted INSP daily splits; the anchor values and the post-anchor observed
  totals are the ones the frame derived.
