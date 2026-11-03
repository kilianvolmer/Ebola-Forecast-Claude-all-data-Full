# Current-underreporting nowcast — 2026 Bundibugyo outbreak, DR Congo

**forecast_date** 2026-11-03 · **information cutoff** 2026-11-03T00:00Z · **country** DRC
**anchor_date** 2026-10-31 · **anchor** 10,467 cumulative confirmed cases / 5,103 cumulative confirmed deaths

**Output** `forecasts/underreporting/2026-11-03_full.csv` (6 rows)
**Code** `reasoning/code/2026-11-03_underreporting-full_model.py` (produces the CSV),
`reasoning/code/2026-11-03_underreporting-full_selfcheck.py` (re-reads and validates the CSV),
`reasoning/code/2026-11-03_underreporting-full_sensitivity.py` (posterior sensitivity),
with `…_cfr.json`, `…_diagnostics.json` and `…_sensitivity.json` alongside.

| metric | reporting rate (median) | 90% interval | underreporting rate | **underreporting factor** | 90% interval |
|---|---|---|---|---|---|
| cases | 0.445 | 0.328 – 0.594 | 0.555 | **× 2.25** | 1.68 – 3.05 |
| deaths | 0.644 | 0.525 – 0.756 | 0.356 | **× 1.55** | 1.32 – 1.90 |

This is a **present-state nowcast keyed to `anchor_date`**: of all true BDBV cases (by symptom
onset) and deaths (by date of death) in DRC up to 2026-10-31, the share **ever** reported as
laboratory-confirmed, including reports that arrive after the anchor. It is *not* a four-week
forecast of counts, regime or spillover, and it is *not* the late-reporting task — reports
still pending are not underreporting here.

---

## 1. Frame and anchor

`anchor_date` is derived in code, never asserted: the latest date on or before the cutoff on
which `data/processed/DRC_numerical_data_daily.csv` reports cumulative confirmed cases or
deaths. That is **2026-10-31**, carrying both columns:

```
C_T = 10,467 confirmed cases        D_T = 5,103 confirmed deaths
crude CFR = 5,103 / 10,467 = 0.4875
recovered (series, same date) = 2,824     suspected cases in isolation = 980
resolved-case CFR = 5,103 / (5,103 + 2,824) = 0.6437
outcome-known share = (5,103 + 2,824) / 10,467 = 0.7573
```

The series is monotone in both columns over all 160 usable rows and never has deaths above
cases (asserted in the model). 2026-10-30 carries cases (10,414) but no death value; the
anchor row carries both.

### 1.1 Delay correction, so that delay is not read as underreporting

CFR deconvolution as in `cfr::cfr_static` / `cfr::estimate_ascertainment`
(Epiverse-TRACE), using the correction of **Nishiura, Klinkenberg, Roberts & Heesterbeek,
PLoS ONE 2009;4(8):e6852**:

`u_T = Σ_i c_i F(T−i) / Σ_i c_i`, `CFR_adj = D_T / (C_T · u_T)`

`u_T < 1` removes from the denominator the deaths among recently reported cases that have not
yet occurred or not yet been reported. Because the DRC series is dated by confirmation/report
rather than symptom onset, the relevant delay is confirmation→death, shorter than onset→death.
In-repo anchor: WHO reports a median 8 days onset→death with almost half of deaths in the
first week of illness (`data/context-summaries/context_summary.json`). 5 d central, the
3 d and 10 d variants becoming the 90% bounds, so the delay assumption is **propagated**:

| mean delay (d) | u_T | CFR_adj (series basis) |
|---|---|---|
| 3 | 0.9778 | 0.4986 |
| 4 | 0.9709 | 0.5022 |
| **5** | **0.9639** | **0.5058** |
| 6 | 0.9570 | 0.5094 |
| 8 | 0.9434 | 0.5168 |
| 10 | 0.9299 | 0.5243 |

Delay inflates the apparent CFR by only 0.5058/0.4875 = **+3.8%** at this anchor — the
epidemic is large and slowing, so recent cases are a small share of the cumulative. The
severity enrichment that drives the case estimate is therefore not a delay artefact.

---

## 2. Method

Per metric, one distribution for the **reporting rate**, with the other two quantities as
monotone transforms of it (medians map to medians; both transforms are decreasing, so the
bounds swap). The CSV rounds `reporting_rate` first and derives the transforms from the
**rounded** values, so the three rows are exactly the same distribution.

**(a) Death channel — mechanistic decomposition**

```
rho_D = [ (1 − f)·rho_etc + f·rho_out ] · resid · pre_D
```

**(b) Case channel — coherence identity** (the textbook inversion assumes deaths are perfectly
ascertained; this generalises it)

```
c_true = CFR_adj · rho_C / rho_D      ⇒    rho_C = (c_true / CFR_adj) · rho_D · (pre_C / pre_D)
```

**(c) NEW this round — the count-harmonisation term `harm_D`**

```
harm_D = (series cumulative confirmed deaths) / (cumulative confirmed deaths EVER reported)  ≤ 1
CFR_adj(ever-reported) = CFR_adj(series) / harm_D
rho_D(series basis)    = rho_D(ever-reported basis) · harm_D
```

The estimand's numerator is "ever reported", so **the CSV carries `rho_D` on the ever-reported
basis** and `harm_D` is used only to (i) put `CFR_adj` on the same basis inside the coherence
identity, (ii) evaluate the external death likelihood, whose target is the reported series, and
(iii) convert back for the implied corrected death total. `rho_D` is independent of `harm_D`
by construction; `rho_C` is **proportional** to it (more deaths among the same reported cases
⇒ a more severity-enriched case series ⇒ more missed mild cases). Both are asserted
numerically in the model script.

**(d)** Every judgment call is a named parameter elicited as (median, 5th, 95th) and sampled as
a two-piece ("split") normal on the logit scale (bounded) or the log scale (positive), so the
median **and both stated bounds** are reproduced exactly even when asymmetric.

**(e)** 300,000 joint Monte-Carlo draws (seed 20261103). Two external statements enter as
tempered **importance weights on the joint draw** — never on one metric alone, which would
break the coherence identity. Effective sample size 273,016 of 300,000.

---

## 3. Evidence read

**In-repo (the only source of current-outbreak figures)**

- `data/processed/DRC_numerical_data_daily.csv` — the reference series (and
  `…_metadata.json`, `outdated_INSP_reports.csv`).
- `data/spread-summaries/spread_summary.json` — INSP SitReps N.164–N.170 (reporting days
  25–31 Oct 2026): daily new confirmed cases by province, and the daily split of confirmed
  deaths into *community deaths confirmed by post-mortem swab* and *deaths of confirmed cases
  in treatment centres*; samples analysed and positivity; cumulative provincial tables.
- `data/context-summaries/context_summary.json` — alert cascade, contact follow-up, provincial
  and pillar reporting completeness, absconding, points of entry, the 29 Oct Ituri
  data-harmonisation exercise, health-worker counts.
- `data/npi-summaries/npi_summary.json` — daily safe-and-dignified-burial alerts, burials
  carried out, bodies reached and bodies swabbed, by province; IPC rings; security escorts.
- `data/web_research/other_findings_summary.json` — reporting-discrepancy records (idx 1, 89,
  93, 95) including the retrospective-revision episode and the Bankoko community count.
- `data/web_research/effectiveness_summary.json` (idx 0) — contact-tracing coverage, including
  the Africa CDC "~80% of cases outside monitored contact chains" measure.
- `data/web_research/flexible_summary.json` (idx 29) — the epiforecasts nowcast record.
- `data/processed/README_bdbv2026_mobility_data.md` and `data/raw/bdbv2026_mobility_data/` —
  reviewed; mobility bears on spread, not on ascertainment completeness, so it enters nothing
  here beyond the general access picture.
- Prior round: `forecasts/underreporting/2026-10-27_full.csv`,
  `reasoning/2026-10-27_underreporting-full.md`,
  `reasoning/code/2026-10-27_underreporting-full_diagnostics.json` (used as a prior, not
  copied; `prior_forecasts/` is not mounted in this run).

**Web (forecast context only; every figure cited with URL and date)**

- epiforecasts **BVDOutbreakSize** rendered summary,
  <https://epiforecasts.io/BVDOutbreakSize/dev/estimates/summary> — build **last updated
  31 Oct 2026, data as of 25 Oct 2026** (accessed 3 Nov 2026). Cumulative infections
  18,572–22,214 (30% CrI), 16,875–24,698 (60%), 14,455–29,685 (90%); CFR 0.50–0.55 (30%),
  0.47–0.58 (60%), 0.41–0.64 (90%); the page states this is roughly 1.4–3.0× the 10,060
  laboratory-confirmed cases at its cut-off. Previous release (23 Oct 2026, data to 20 Oct,
  Zenodo DOI 10.5281/zenodo.23588453): infections 19,852–23,821 (30%), CFR 0.46–0.52 (30%).
- WHO Secretariat, second IHR (2005) Emergency Committee report, published 28 Aug 2026
  (indicators to 12 Aug): *"the true size of the epidemic is 3 to 4 times larger than
  reflected by surveillance data"* — 80 days stale at this anchor; WHO DON622 of 23 Oct 2026
  confirms the second meeting is still the most recent, so no newer official multiplier exists.
- Africa CDC via AP/ABC News, 2 Sep 2026, "the true number of cases may be three times the
  recorded figure"; Yap Boum (Africa CDC) via AP/The Canadian Press, 21 Aug 2026, "30–40% of
  cases detected" (×2.5–3.3). Both logged in `other_findings_summary.json` idx 1 with URLs.
- *Geographical*, 26 Oct 2026 (Olivia Acland),
  <https://geographical.co.uk/features/why-war-is-making-drc-ebola-outbreak-harder-to-stop> —
  an **anonymous** doctor suggesting counts are understated 3–4×, flagged unverified by the
  magazine. Almost no evidentiary weight; directionally consistent only.
- AP via NBC News, 31 Oct 2026 and The Manila Times, 1 Nov 2026 — Africa CDC's figure that
  **about 80% of new cases arise outside monitored contact chains**, against its own benchmark
  that ≥95% should come from known contacts before an outbreak is under control.
- Radio Okapi, 29 Oct 2026,
  <https://www.radiookapi.net/2026/10/29/actualite/sante/crainte-dune-resurgence-debola-apres-26-deces-signales-en-trois-semaines>
  — community leaders in Bankoko (Bunia) counting **26 deaths in three weeks to 28 Oct that
  health authorities did not confirm**.
- Bastille Post, 2 Nov 2026 (logged in `other_findings_summary.json` idx 93) — attributes the
  jump to 5,372 deaths to "a retrospective adjustment of data between the local data-processing
  team and the Ituri Province outbreak-management team", stating explicitly that it was **not a
  single-day surge**.
- CFR benchmarks (unchanged from previous rounds, all external): de Padua & Akhmetzhanov,
  *Emerg Infect Dis* 2026;32(10), doi 10.3201/eid3210.261175 (under-ascertainment-**adjusted**
  BDBV CFR 31.4%, 95% CrI 21.8–42.8 pre-intervention; 25.1%, 16.3–34.6 post); Izudi & Bajunirwe,
  *J Infect Public Health* 2024;17(1):25–34 (pooled BDBV 32.8%, 95% CI 25.8–40.2); Boatemaa
  et al., *BMC Infect Dis*, 9 Jul 2026 (25–51%); US CDC MMWR 11 Jun 2026 (25–50%) and
  10 Sep 2026 (32–55%); Dalziel et al. 2018 burial-swab records (0.27–0.68 early, ≥0.83 by
  ~6 months); Verheyden & Mudogo, *Int J Infect Dis*, 8 Oct 2026, doi 10.1016/j.ijid.2026.109170
  (~20–38 circulating cases at the 15 May declaration); Institute for Disease Modeling /
  Gates Foundation preprint, 5 Oct 2026, doi 10.64898/2026.09.29.26364338 (PCR access
  probability 0.60 vs 0.29; infection fatality ratio 0.46).

**Safety boundary.** Everything used is population-level surveillance and epidemiology. Sample
counts, test positivity and swab-per-alert ratios are used **only** as aggregate
surveillance-coverage indicators. No laboratory, diagnostic, clinical-management or other
protocol-like operational detail was searched for, opened, summarised, stored or used.

---

## 4. The anchor window, signal by signal (25–31 Oct 2026)

All arithmetic below is executed in the model script and printed when it runs.

### 4.1 Death-location split — closes **exactly** against the series

INSP SitReps N.164–N.170 publish both components on every one of the seven days:

| day | community (post-mortem swab) | in treatment/transit centre | total |
|---|---|---|---|
| 25 Oct | 40 | 6 | 46 |
| 26 Oct | 28 | 13 | 41 |
| 27 Oct | 20 | 12 | 32 |
| 28 Oct | 18 | 14 | 32 |
| 29 Oct | 20 | 14 | 34 |
| 30 Oct | 23 | 9 | 32 |
| 31 Oct | 26 | 19 | 45 |
| **sum** | **175** | **87** | **262** |

Series increment 5,103 − 4,841 = **262**. Gap = 0 (last round there was a one-unit gap).
Nothing is imputed. Narrated new confirmed cases sum to 500 against the series increment of
503; the 3-case gap is on 28 Oct (SitRep N.167 narrates 78 while its cumulative advances 81).

- **Incident community share** = 175/262 = **0.6679**, up from 0.600 (19–24 Oct). Nine-window
  history: 0.760, 0.683, 0.617, 0.629, 0.704, 0.644, 0.647, 0.600, **0.668** — mean 0.661.
  Last round's fall to 0.600 was noise, exactly as this model assumed when it refused to chase
  it.
- **Cumulative community-equivalent share** `g` = (0.611594 × 4,841 + 175)/5,103 = **0.6145**
  (0.6116 at 4,841 last round).

### 4.2 The 29 October Ituri data harmonisation — published, then withdrawn

This is the round's dominant new signal and it is a **documented disagreement with the series**.

- SitRep **N.169** (reporting day 30 Oct) states that a harmonisation carried out on 29 Oct
  between the national Data Management pillar and Ituri's provincial MVE-BDBV incident
  management team affected reported data for **97% of the province's health zones** and raised
  Ituri's cumulative deaths **3,436 → 3,750** (highlights; **3,769** in the provincial table),
  taking the national cumulative to **5,372** and the national CFR to **51.6%**.
- Arithmetic check: series trajectory for 30 Oct = 5,026 + (23 + 9) = 5,058; 5,372 − 5,058 =
  **314**, exactly the Ituri block. Asserted in code.
- SitRep **N.170** (31 Oct) then publishes Ituri at **3,483** (= 3,436 + 19 + 28, the
  pre-harmonisation trajectory) and the nation at **10,467 / 5,103**, CFR 48.8%. The +314 block
  was withdrawn without explanation.
- The repo series follows N.170 (5,103), and so does this forecast's anchor. **Africa CDC's
  continental brief of 1 Nov 2026 still carries 3,750 and 51.6%**, and a news account of
  2 Nov 2026 describes the rise as a retrospective adjustment that was "not a single-day surge".
- Precedent that such reconciliations **stick**: on 22 Jul 2026 INSP integrated the harmonised
  Ituri and North Kivu provincial databases, moving cumulative cases 2,536 → 2,905 and deaths
  1,033 → 1,269 in one day — and the repo series carries that jump (rows 2026-07-21 /
  2026-07-22).

If the block is real, ever-reported deaths at the anchor are 5,103 + 314 = **5,417** and the
series carries 5,103/5,417 = **0.9420** of them. This is what `harm_D` encodes.

### 4.3 Post-mortem swabbing of death alerts (the out-of-network capture channel)

Neither Ituri nor North Kivu published burial/swab counts for 25 Oct (SitRep N.164), so the
measured window is 26–31 Oct. **Denominator caveat:** alert counts include alerts carried over
from the previous day in both provinces this window (N.167 states it explicitly for North Kivu:
"71 alerts (36 postponed from the previous day)"). That is the long-standing Ituri convention
but a **change** for North Kivu, whose earlier rounds counted new alerts only — so the North
Kivu comparison is reported both ways.

| measure | this window | 19–24 Oct | 11–18 Oct |
|---|---|---|---|
| Ituri swabs / burial alert | 311/491 = **0.633** | 0.668 | 0.722 |
| Ituri swabs / **body reached** (30–31 Oct only) | 115/147 = **0.782** | 0.771 | 0.804 |
| Ituri safe burials / alert | 329/491 = **0.670** | 0.663 | 0.684 |
| North Kivu swabs / alert (backlog-inclusive) | 336/445 = **0.755** | 0.544 (comparable) / 0.948 (new-alert) | 0.577 / 1.000 |
| Haut-Uélé swabs / alert | 23/25 = **0.920** | — | — |
| Tshopo swabs / alert | 3/37 = **0.081** | — | — |
| **Four-province pooled** | 673/998 = **0.674** | 0.799 (two-province) | 0.815 |

- **Ituri has fallen for a second consecutive window** (0.722 → 0.668 → 0.633), while its
  swab-per-body-reached ratio is flat — i.e. the loss is in reaching bodies and in the alert
  backlog, not in what happens once a body is reached.
- **North Kivu improved on the comparable measure** (0.544 → 0.755), but its backlog did not
  clear: 37, 40, 40, 42 and 48 burials were postponed to the following day over 27–31 Oct
  (mean 41.4/day), including 38 at Beni on 31 Oct.
- **Tshopo has effectively stopped swabbing**: seven of ten bodies unswabbed on 26 Oct, nine of
  ten on 27 Oct, none of six on 28 Oct "because the recommendations of the provincial decree
  were not implemented", eleven alerts and no burial at all on 29 Oct. **Bas-Uélé** carried out
  no safe burial on 29, 30 or 31 Oct, its teams on strike at Buta, Ganga and Viadana.
- WHO's national burial-completion figure (external situation report 23, data to 19 Oct:
  requests ~180/day in October, completion rising from ~81% to 95%) was **not refreshed**; it
  is now 12 days stale and flatly inconsistent with the provincial numbers above, so it holds
  the upper tail open and does not move the median.

### 4.4 National surveillance throughput — the gains of last round reversed

| indicator | 25–31 Oct | 19–24 Oct |
|---|---|---|
| samples analysed/day | **444.9** (479, 383, 474, 488, 430, 439, 421) | 510.5 (**−12.9%**) |
| pooled positivity | **16.1%** (500/3,114) | 13.8% |
| alerts notified/day (full-coverage days) | 4,096 (4,203 on 26 Oct; 3,990 on 27 Oct) | 3,703 |
| validated suspects/day (days published) | 482 | 521 |
| investigation of validated suspects | **87.1%** (1,679/1,927) | 92.6% |
| referral of investigated suspects | 55.7% (936/1,679) | 54.9% |
| national contact follow-up | 85.1% mean (81.6, 84.5, 85.4, 87.2, 84.5, 85.8, 86.6) | 84.5% |
| suspected cases in isolation (series) | 1,012/day | 1,053 (−3.9%) |

**Fewer tests at a higher yield is a narrower net** — the exact reverse of last round's
wider-net-lower-yield signal, which was the single reason `resid` was raised then.

### 4.5 Reporting completeness and the epicentre blackout

- **25 Oct: Ituri went dark.** Every one of the province's alert indicators — received,
  verified, validated, investigated, transferred — was carried as "not available", and it
  transmitted no contact-follow-up data. The national contact denominator collapsed
  37,552 → 19,853 that day, so the published 81.6% follow-up is not comparable with 87.1% the
  day before. Ituri holds 70.8–71.7% of the country's confirmed cases.
- National investigation collapsed to **57.0%** (142 of 249 validated) on 25 Oct, 100 of the
  107 uninvestigated suspects being in North Kivu; it recovered to 95.9% and 97.2% on 26–27 Oct
  and fell again to 78.7% on 30 Oct (99 uninvestigated, 86 in North Kivu). North Kivu then
  cleared its backlog on 31 Oct (210 of 211 investigated).
- Sud-Ubangi and Nord-Ubangi were both absent from the national alert table on 27, 29 and
  31 Oct; three live alerts validated at the Zongo crossing on 29 Oct are explicitly **outside**
  the national monitoring table because that point of control is "not yet operational";
  Tshopo's case-management data are **not entered in DHIS2** (31 Oct); North Kivu's
  case-management completeness was **71%**; only four to five of Haut-Uélé's seven health zones
  transmitted infection-prevention data on 28–31 Oct and its security pillar was silent on
  31 Oct; no continuity-of-care data from Haut-Uélé, Bas-Uélé or Sud-Ubangi on several days.

### 4.6 Violence, strikes and care-seeking

- **Bafwasende (Tshopo)**: a nurse was **murdered by a mob** on 25 Oct and the health zone could
  not transmit its data; two confirmed cases escaped on 26 Oct and were still unfound on
  30 Oct, when a **building of the Bafwasende treatment centre was burnt down**. A confirmed
  case at Rekapi refused transfer on 29 Oct. Tshopo's contact follow-up fell to **44.5%** on
  27 Oct, INSP attributing it to the health-personnel strike and to assaults on the teams.
- Bas-Uélé response teams struck at Buta, Ganga and Viadana (29 Oct); the infection-prevention
  supervisors of Pawa (Haut-Uélé) refused to work unpaid (27 Oct).
- **Access blocked referral on five consecutive days in Ituri**: of the suspects validated at
  its points of control, 0% (25 Oct, no ambulance), 43%, 40%, 33% and 25% (30 Oct, three
  collective refusals at Bela) reached a transit or treatment centre. Five of Ituri's 98
  treatment-centre exits on 30 Oct were discharges without medical advice.
- Screening refusals widened beyond Ituri: 15% of Sud-Ubangi travellers (23.4% at Akula) on
  30 Oct; the community of Bolebole refusing activation of points of control and threatening
  the teams (28 Oct); refusals newly recorded in North Kivu and Tshopo (31 Oct).
- **Africa CDC: ~80% of new cases arise outside monitored contact chains** — unchanged since
  early October, against a ≥95% benchmark (AP via NBC News 31 Oct, The Manila Times 1 Nov).
- **Bankoko (Bunia)**: community leaders counted 26 deaths in three weeks to 28 Oct not
  confirmed by health authorities (Radio Okapi, 29 Oct). Single outlet, no denominator —
  directional only, but it speaks to the never-alerted stage that nothing else measures.

### 4.7 Signals the permitted evidence does not let me assess

- **The never-alerted stage** — the share of true BDBV deaths that never generate a death alert
  at all — has no direct measurement this window. Last round's one proxy (North Kivu's
  notified share of expected community alerts) is not published in a comparable form for
  25–31 Oct; North Kivu reports 412 of 650 expected alerts notified (63.4%) on 30 Oct and 510 of
  650 (78.5%) on 31 Oct, too few days and too volatile to use quantitatively.
- **No serosurvey, capture–recapture study or community mortality survey** exists for this
  outbreak. The only record-review anchor remains the Mongbwalu retrospective (57 of 102 true
  deaths notified = 0.559), used as a floor for `rho_out`.
- **Asymptomatic / paucisymptomatic infection** is not measurable here; it is why the epiforecasts
  infection multiplier is treated as an *upper* bound on the symptomatic-case multiplier.
- **Test positivity** is a coverage indicator only — the composition of who is sampled is not
  published, so a change in positivity cannot be decomposed into incidence versus net width.

---

## 5. Parameters — every judgment call, its value and what it rests on

Each is (median, 5th, 95th). Changes against 2026-10-27 are stated explicitly.

| parameter | 2026-10-27 | **2026-11-03** | why |
|---|---|---|---|
| `f` true share of deaths outside the ETC/transit network | 0.660 [0.570, 0.748] | **0.662 [0.575, 0.750]** | `g` 0.6116 → 0.6145, offset held at +0.048; incident share rebounded 0.600 → 0.668, so the lower bound is brought back in |
| `rho_etc` capture of in-network deaths | 0.950 [0.890, 0.988] | **0.950 [0.888, 0.988]** | split closes exactly on all 7 days; lower bound widened for the Bafwasende fire and Tshopo's absence from DHIS2 |
| `rho_out` capture of out-of-network deaths | 0.635 [0.450, 0.790] | **0.630 [0.445, 0.785]** | Ituri down a second window (0.633); four-province pooled 0.674; Tshopo 0.081 and Bas-Uélé zero — held back by North Kivu 0.755 and Haut-Uélé 0.920 |
| `resid` residual national reporting loss | 0.915 [0.820, 0.978] | **0.903 [0.805, 0.973]** | last round's rise reversed: testing −12.9% at rising positivity, the epicentre's one-day blackout, investigation 92.6% → 87.1%, both Ubangi provinces absent, Tshopo out of DHIS2, two strikes and a murder |
| `harm_D` count harmonisation | — (new) | **0.965 [0.925, 0.999]** | the disputed 314-death Ituri block; 1.000 if spurious, 0.942 if wholly real |
| `pre_D` pre-declaration block, deaths | 0.981 [0.954, 0.995] | **0.982 [0.956, 0.995]** | same absolute block (91.1 deaths; bounds 24.2–222.7) over a larger cumulative |
| `pre_C` pre-declaration block, cases | 0.986 [0.963, 0.996] | **0.986 [0.965, 0.996]** | same absolute block (143.6 cases; bounds 39.9–368.7) |
| `c_true` true CFR among all symptomatic cases | 0.365 [0.265, 0.500] | **0.365 [0.265, 0.500]** | held for a fourth round |
| `CFR_adj` (series basis) | 0.5051 [0.4980, 0.5238] | **0.5058 [0.4986, 0.5243]** | recomputed from the series at this anchor |
| external **case** factor 1/rho_C | 2.65 [1.60, 4.70] | **2.55 [1.58, 4.65]** | the only refreshed quantitative anchor fell (×2.25 → ×2.03 on infections); official statements another week staler |
| external **death** factor 1/rho_D(series) | 2.28 [1.21, 4.20] | **2.19 [1.21, 3.89]** | rebuilt from the 31 Oct epiforecasts build (data to 25 Oct) |
| external death temper | 0.40 | **0.35** | their structural CFR moved further above the whole published BDBV range (0.46–0.52 → 0.50–0.55) |

### 5.1 `f` = 0.662 [0.575, 0.750]

Because `rho_out < rho_etc`, the **observed** community share is a *lower* bound on the true
share — the missed deaths are disproportionately the outside ones — so the median sits above
`g` = 0.6145. The offset is held at +0.048 because the counterweight is unchanged in kind: a
death of a **known** patient cared for outside a standards-compliant structure is labelled a
community death but is *counted*, not missed. Pushing up this round: two confirmed cases
escaped at Bafwasende and were unfound for six days while its treatment centre burned;
Nord-Ubangi's escapee from the Wapinda referral hospital was still out on 25 Oct and the
province still has neither treatment centre nor isolation unit; three of four live alerts at
Bela refused transfer collectively on 30 Oct; five of 98 Ituri treatment-centre exits that day
were discharges without medical advice; a WHO figure relayed by IRC (21 Oct) still puts North
Kivu community deaths at 86% of Ebola deaths there, far above the national 66.8%.

### 5.2 `rho_out` = 0.630 [0.445, 0.785]

Cross-checks printed by the model:

- **Internal-consistency inversion**: `rho_out/rho_etc = [g/(1−g)]·[(1−f)/f]` ⇒
  `rho_out = (0.6145/0.3855)·(0.338/0.662)·0.950 = 0.773`. This has sat ~0.14 above the prior
  median for several rounds and is a **standing tension**: the inversion assumes the two
  channels differ only in capture, whereas in reality the out-of-network pool also contains
  deaths of already-known confirmed patients (counted without a post-mortem swab), which biases
  it upward. It is reported, not adopted.
- **Posterior closure**: the posterior `rho_D` implies `(1−f)rho_etc + f·rho_out = 0.7267`,
  i.e. `rho_out = 0.613` at the prior `f` and `rho_etc` — close to the 0.630 prior median, so
  the likelihoods are not fighting the mechanism.
- **Floor**: Mongbwalu retrospective record review, 57/102 = 0.559.
- **External benchmark**: Dalziel et al. 2018, 0.27–0.68 early, ≥0.83 by ~6 months.

### 5.3 `resid` = 0.903 [0.805, 0.973]

`resid` covers provinces or pillars not transmitting, suspects never tested, and records never
consolidated into the national series. It **excludes** the 29 Oct Ituri harmonisation block,
which `harm_D` carries separately, so the two are not double counted. Last round's +0.005 rise
rested on one signal — testing volume up 14% at falling positivity — and that signal reversed
within the week, so the rise is reversed and extended. The offsetting gains (exact death-split
closure, follow-up 85.1%, North Kivu's backlog cleared on 31 Oct, alerts ~4,100/day) are why
the cut is 0.012 and not larger.

### 5.4 `harm_D` = 0.965 [0.925, 0.999] — the round's most consequential new judgment

- **Real** (⇒ 0.942): a deliberate joint exercise of the national Data Management pillar and
  Ituri's provincial IMS covering 97% of health zones, not a transcription slip; a direct
  precedent that stuck and that the repo series carries (22 Jul 2026); Africa CDC still
  carrying it on 1 Nov; an independent account describing it as a retrospective adjustment,
  explicitly "not a single-day surge".
- **Spurious** (⇒ 1.000): SitRep N.170 of 31 Oct — the latest publication at this cutoff —
  reverted it without explanation, and the repo series, the designated reference for all
  counts, follows it; N.169 was internally inconsistent about its own revision (3,750 in the
  highlights, 3,769 in the provincial table).
- **Below 0.942 in the tail**: no comparable reconciliation has been run for North Kivu,
  Haut-Uélé or Tshopo, whose case-management completeness is 71%, whose data are not in DHIS2
  and whose health zones transmit intermittently.

Median 0.965 treats about three fifths of the Ituri block as real. The posterior sensitivity
shows the whole effect is bounded: case factor ×2.20 at `harm_D` = 1.000 versus ×2.28 at
0.942, death factor unchanged at ×1.55–1.56.

### 5.5 `c_true` = 0.365 [0.265, 0.500] — held

- Under-ascertainment-**adjusted** BDBV CFR (the only benchmark that *is* `c_true`): 31.4%
  pre-intervention, 25.1% post (EID 2026).
- Pooled historical BDBV 32.8% (25.8–40.2).
- Internal anchor, refreshed: Africa CDC's end-October health-worker figures — the
  best-ascertained, earliest-treated subgroup — 270 infections / 50 deaths (18.5%) on the data
  of 24 Oct and 397 / 63 (15.9%) on the data of 25 Oct, against 301/48 (15.9%) on 19 Oct and
  245/47 (19.2%) on 4 Oct. Stable at 16–19% and a **lower** bound on the population CFR, which
  the 0.265 lower tail carries.
- **An upper-side constraint weakened this round**: last round used Ituri's confirmed CFR of
  42.7% (Research Square preprint, 22 Oct) as the best-ascertained province's ceiling. Ituri's
  confirmed CFR has since risen to **47.0%** on the series basis (3,483/7,412 at 31 Oct) and
  would be 51.2% if the harmonisation stands. That is noted but the upper bound is **not**
  moved for it, because a rising confirmed CFR in the epicentre is itself a severity-enrichment
  signal rather than evidence about the population CFR.
- Upper tail: epiforecasts' structural CFR rose to 0.50–0.55 (30% CrI) and the IDM preprint's
  IFR is 0.46 — but the latter uses the former as its latent-burden anchor, so they are one
  piece of evidence. Both are admitted at the `hi` bound, not in the median.

### 5.6 External likelihoods

**Case** (on 1/`rho_C`): 2.55 [1.58, 4.65]. The single refreshed quantitative anchor — the
epiforecasts build of 31 Oct — came back **lower** (central ×2.03 on infections, against ×2.25
a week ago), while every official statement is another week staler (80, 59 and 71 days) and the
within-window surveillance signals deteriorated. Those pull opposite ways, hence a 0.10 shade
rather than a move to either pole.

**Death** (on 1/`rho_D(series basis)`, tempered 0.35): median
`0.525 × 20,393 / 4,887 = 2.19`; 90% `0.41 × 14,455 / 4,887 = 1.21` to
`0.64 × 29,685 / 4,887 = 3.89`. The 4,887 deaths and 10,060 cases at their cut-off are asserted
against the repo series in code. Tempered because (i) their cumulative infection count is
prior-dominated — their own diagnostic moves it by −0.07 prior IQRs against −1.14 for outbreak
age; (ii) their structural infection CFR, now 0.50–0.55, sits **above the whole published BDBV
benchmark range** and far above this outbreak's best-ascertained subgroup, so the near-equality
of case and death ascertainment it implies is an identifying assumption, not a measurement;
(iii) the rendered summary still does not publish expected confirmed deaths, so the death stream
cannot be validated; (iv) it is not independent of the case likelihood. Staleness is **not** a
ground this round — the build was re-run on 31 Oct with data to 25 Oct — but ground (ii)
strengthened, so the temper falls 0.40 → 0.35.

---

## 6. Result, and how the CSV values follow

```
deterministic medians            rho_C = 0.4577 (×2.18)   rho_D = 0.6546 (×1.53)
Monte-Carlo, likelihoods OFF     rho_C = 0.4514 (×2.22)   rho_D = 0.6495 (×1.54)
Monte-Carlo posterior            rho_C = 0.4452 (×2.25)   rho_D = 0.6444 (×1.55)   ESS 273,016/300,000
```

Deterministic arithmetic, reproducible by hand from the medians in §5:

```
channel mix = (1 − 0.662)×0.950 + 0.662×0.630 = 0.32110 + 0.41706 = 0.73816
rho_D       = 0.73816 × 0.903 × 0.982                          = 0.65456
CFR_adj(ER) = 0.5058 / 0.965                                   = 0.52415
rho_C       = (0.365 / 0.52415) × 0.65456 × (0.986 / 0.982)    = 0.45770
```

The CSV rows are the posterior quantiles of `rho_C` and `rho_D` at the 5th, 10th, …, 95th
percentiles, rounded to 3 dp, with `underreporting_rate = 1 − reporting_rate` and
`underreporting_factor = 1 / reporting_rate` computed **from those rounded values** and with the
tails reversed (both transforms are decreasing).

### Why cases and deaths differ

The delay-adjusted fatality among **ascertained** cases is 0.5058 on the series basis and
0.5242 on the ever-reported basis — about **1.44×** the assumed true CFR among all symptomatic
cases (0.365). That ratio *is* the case/death ascertainment gap: a confirmed-case series whose
members die at 1.44 times the population rate is one that is missing the milder half of the
disease. Mechanistically the asymmetry is structural: deaths have a dedicated **active**
detection arm — death alert → safe-and-dignified burial → post-mortem swab — with no
counterpart for mild living cases, who are reached only if they present or if a contact
investigation finds them, and ~80% of confirmed cases arise outside monitored contact chains.
The implied true CFR comes back at **0.362**, inside the pooled BDBV benchmark of 0.258–0.402,
which is the model's main internal consistency check on the split.

### Implied corrected totals (context only — the CSV reports rates and factors)

- **Cases**: 10,467 / 0.445 ≈ **23,500** (90% ≈ 17,600 – 31,900).
- **Deaths**: on the ever-reported base (5,103 / 0.965 = 5,290) ÷ 0.644 ≈ **8,200**
  (90% ≈ 7,300 – 9,700). Read off the series anchor alone it is 5,103 / 0.644 ≈ 7,900.
- **Cross-check against epiforecasts**: their 30% CrI on cumulative *infections*, scaled to this
  anchor (×10,467/10,060), is 19,300 – 23,100 with a central 21,200. Our implied corrected
  *symptomatic* cases of 23,500 sits just above that 30% interval and well inside their 90%
  (15,000 – 30,900) — i.e. we are at roughly the 65th–70th percentile of their infection
  distribution, which is a real tension given that symptomatic cases cannot exceed infections.
  It is the price of giving weight to the official 3–4× and 3× statements; dropping the case
  likelihood entirely moves the factor only to ×2.12, so the tension is bounded.

### Posterior sensitivity (full re-runs, `…_sensitivity.json`)

| variant | case factor | death factor | implied true CFR |
|---|---|---|---|
| **BASE** | **×2.25 [1.68, 3.05]** | **×1.55 [1.32, 1.90]** | 0.362 |
| `harm_D` = 1.000 (block spurious) | ×2.20 | ×1.56 | 0.358 |
| `harm_D` = 0.942 (block wholly real) | ×2.28 | ×1.55 | 0.364 |
| `rho_out` at the four-province pooled 0.674 | ×2.20 | ×1.50 | 0.358 |
| `rho_out` at last round's 0.635 | ×2.24 | ×1.55 | 0.362 |
| `resid` at last round's 0.915 | ×2.23 | ×1.53 | 0.361 |
| `resid` at its lower bound 0.805 | ×2.39 | ×1.71 | 0.375 |
| `c_true` at the pooled BDBV 0.328 | ×2.41 | ×1.53 | 0.332 |
| external case likelihood off | ×2.12 | ×1.53 | 0.378 |
| external death likelihood off | ×2.24 | ×1.54 | 0.361 |
| external death likelihood at full weight | ×2.26 | ×1.57 | 0.364 |

Deterministic single-parameter sweeps (printed by the model) span ×1.52–×5.02 on cases as
`c_true` moves across its full benchmark range, and ×1.19–×1.83 on deaths as `rho_out` moves
from the WHO burial-completion reading to its floor. `c_true` and `rho_out` remain the two
parameters that matter most.

---

## 7. Comparison with the previous round (2026-10-27)

`prior_forecasts/` is not mounted in this run; the comparison is against
`forecasts/underreporting/2026-10-27_full.csv` in the repository.

| | 2026-10-27 (anchor 2026-10-24) | **2026-11-03 (anchor 2026-10-31)** |
|---|---|---|
| cases, reporting rate | 0.453 [0.335, 0.610] | **0.445 [0.328, 0.594]** |
| cases, factor | ×2.21 [1.64, 2.99] | **×2.25 [1.68, 3.05]** |
| deaths, reporting rate | 0.649 [0.528, 0.762] | **0.644 [0.525, 0.756]** |
| deaths, factor | ×1.54 [1.31, 1.89] | **×1.55 [1.32, 1.90]** |

**What I changed, and why**

1. **Added `harm_D`.** Last round had no term for count harmonisation, because no harmonisation
   episode was live. The 29 Oct Ituri exercise (+314 deaths, published and withdrawn) is a
   quantified, documented disagreement between the series and INSP's own provincial
   reconciliation, and the task names count harmonisation as a signal to assess. It is modelled
   as a separate named parameter rather than folded into `resid`, with the ever-reported /
   series bases kept explicitly distinct so that late arrival is not read as underreporting.
   Effect: about +0.05 on the case factor.
2. **Reversed last round's `resid` rise (0.915 → 0.903).** Last round raised it on a single
   signal — testing volume +14% at falling positivity. That reversed inside the week
   (−12.9% volume, positivity 13.8% → 16.1%), and the completeness of provincial transmission
   into the national tables got worse (the epicentre's one-day blackout, both Ubangi provinces
   absent, Tshopo out of DHIS2, investigation 92.6% → 87.1%). **Lesson carried forward:** a
   one-window testing-throughput move is not evidence of an ascertainment trend; it should move
   the median by less than it did last round.
3. **`rho_out` cut again, but only 0.005 (0.635 → 0.630).** Ituri fell for a second consecutive
   window and Tshopo has effectively stopped swabbing, but North Kivu improved on the
   comparable backlog-inclusive measure and Haut-Uélé is at 0.920, so the cut is small. The
   previous round's note that its +0.010 rise two rounds ago "was the most consequential
   judgment of the round" and had to be reversed is the reason this one moves slowly.
4. **`f` nudged up (0.660 → 0.662).** The community share rebounded 0.600 → 0.668, vindicating
   the standing decision not to chase the weekly number; the lower bound is brought back in.
5. **Refreshed both external likelihoods** from the epiforecasts build of 31 Oct (data to
   25 Oct), which lowered both the case anchor (×2.25 → ×2.03 on infections) and the death
   factor (2.28 → 2.19), and cut the death temper 0.40 → 0.35 because their structural CFR
   moved further above the published BDBV range.
6. **Held `c_true`** for a fourth round, and explicitly declined to move its upper bound on the
   rise in Ituri's confirmed CFR, which is a severity-enrichment signal rather than evidence
   about the population CFR.

Net: the case factor rose ~2% and the death factor ~1%. Both intervals are essentially
unchanged in width, which is right — nothing this week narrowed the genuine uncertainty.

---

## 8. Main uncertainties

1. **`c_true` dominates the case estimate.** Across its benchmark range (0.159 health-worker
   crude to 0.525 epiforecasts structural) the case factor runs ×5.02 to ×1.52. No serosurvey
   or community study exists for this outbreak, and the health-worker subgroup — the only
   internal anchor — is both lower-bounded (earliest care) and lag-confounded.
2. **The never-alerted stage of the death channel is unmeasured.** Every swab ratio conditions
   on an alert having been raised. The Bankoko count (26 unconfirmed deaths in three weeks) is
   the only direct window on it this round, and it has no denominator.
3. **`harm_D` is unresolved at the cutoff.** The series, INSP's latest SitRep and Africa CDC's
   latest brief do not agree about 314 deaths. If the block is re-integrated next week the
   series will jump and the measured confirmed CFR with it.
4. **Alert-denominator conventions changed in North Kivu** mid-window, which makes the
   two-province pooled swab ratio non-comparable with earlier rounds and is the main reason the
   `rho_out` cut is small rather than large.
5. **The epiforecasts fit is prior-dominated on cumulative infections** and assumes a structural
   CFR above every measured BDBV value; it is the only live quantitative anchor and it is
   tempered for exactly that reason, but it is also not independent of the IDM preprint.
6. **Official multipliers are 59–80 days stale.** WHO's 3–4× dates from 28 Aug on indicators to
   12 Aug, when the outbreak was less than half its present size and had reached fewer
   provinces; the direction of the staleness bias is not obvious.
7. **Composition shift.** The outbreak continues to spread into provinces with far weaker
   ascertainment (Tshopo swabbing 8% of death alerts, Bas-Uélé carrying out no burials,
   Nord-Ubangi with no treatment centre at all). These are small in volume now but they are the
   growing part, so a national average that is stable this week can deteriorate quickly.

---

## 9. Self-check

Run: `/usr/bin/python3 -I reasoning/code/2026-11-03_underreporting-full_selfcheck.py` →
**PASSED** (exit 0). The script re-reads the emitted CSV from disk and re-derives the anchor
independently from the series. Confirmed:

- `reporting_rate` ∈ (0,1] on every row; `underreporting_rate` ∈ [0,1); `underreporting_factor`
  ≥ 1.
- Per metric the three quantities are the **same distribution** under the transforms: for every
  index *i*, `underreporting_rate[i] = 1 − reporting_rate[18−i]` (tolerance 5e-4) and
  `underreporting_factor[i] = 1 / reporting_rate[18−i]` (tolerance 5e-3), checked for the
  median and all nine bound pairs — e.g. cases: median 0.445 → 0.555 and ×2.25;
  `underreporting_rate` lo90 0.406 = 1 − 0.594 (`reporting_rate` hi90);
  `underreporting_factor` hi90 3.05 = 1/0.328 (`reporting_rate` lo90).
- Ordering `lo90 ≤ lo80 ≤ … ≤ lo10 ≤ median ≤ hi10 ≤ … ≤ hi90` on all six rows.
- Exactly **6 rows**; header matches the contract exactly; no `horizon` or `days_from_anchor`
  column; `country` = DRC on every row; `anchor_date` = 2026-10-31 matches the series-derived
  anchor; rates to 3 dp and factor to 2 dp.
- Case/death difference justified in §6 and consistent in sign (`rho_C` < `rho_D`).
- Every CSV value is a posterior quantile produced by
  `reasoning/code/2026-11-03_underreporting-full_model.py`; no forecast value is typed into any
  script.
- Every current-outbreak figure traces to an in-repo file (`DRC_numerical_data_daily.csv` for
  all counts; the summary JSONs for the window indicators), and every web input is cited in §3
  with a URL and a date, all published at or before 2026-11-03T00:00Z.
