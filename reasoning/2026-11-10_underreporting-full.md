# Current-underreporting nowcast — 2026 Bundibugyo outbreak, DR Congo

**forecast_date** 2026-11-10 · **information cutoff** 2026-11-10T00:00Z · **country** DRC
**anchor_date** 2026-11-07 · **anchor** 10,920 cumulative confirmed cases / 5,323 cumulative confirmed deaths

**Output** `forecasts/underreporting/2026-11-10_full.csv` (6 rows)
**Code**
`reasoning/code/2026-11-10_underreporting-full_model.py` (produces the CSV),
`reasoning/code/2026-11-10_underreporting-full_selfcheck.py` (re-reads and validates the CSV),
`reasoning/code/2026-11-10_underreporting-full_sensitivity.py` (full posterior re-runs),
with `…_cfr.json`, `…_diagnostics.json` and `…_sensitivity.json` written alongside.

| metric | reporting rate (median) | 90% interval | underreporting rate | **underreporting factor** | 90% interval |
|---|---|---|---|---|---|
| cases | 0.453 | 0.335 – 0.606 | 0.547 | **× 2.21** | 1.65 – 2.99 |
| deaths | 0.651 | 0.530 – 0.762 | 0.349 | **× 1.54** | 1.31 – 1.89 |

This is a **present-state nowcast keyed to `anchor_date`**: of all true BDBV cases (by symptom
onset) and deaths (by date of death) in DRC up to 2026-11-07, the share **ever** reported as
laboratory-confirmed, including reports that arrive after the anchor. It is *not* a four-week
forecast of counts, regime or spillover, and it is *not* the late-reporting task — reports
still pending are **not** underreporting here.

---

## 1. Frame and anchor

`anchor_date` is **derived in code, never asserted**: the latest date on or before the cutoff on
which `data/processed/DRC_numerical_data_daily.csv` reports cumulative confirmed cases or
deaths. That is **2026-11-07**, carrying both columns, which **agrees** with the runtime
contract (the model prints `AGREES`; had they differed the file would have won and this
paragraph would say so).

```
C_T = 10,920 confirmed cases        D_T = 5,323 confirmed deaths
crude CFR = 5,323 / 10,920 = 0.4875          (INSP SitRep N°177 prints 48.7%)
recovered (series, same date) = 2,940        suspected cases in isolation = 1,010
resolved-case CFR = 5,323 / (5,323 + 2,940) = 0.6442
outcome-known share = (5,323 + 2,940) / 10,920 = 0.7567
```

The series is monotone in both columns over all 167 usable rows and never has deaths above
cases (asserted in the model).

### 1.1 The known series gap at 2026-11-02 — handled explicitly

The series carries **no row for 2026-11-02** because INSP published no situation report for
that reporting day: the numbering runs N°171 (reporting day 1 Nov) straight to N°173
(reporting day 3 Nov), and the `report_history` in `data/{spread,context,npi}-summaries`
contains `2026-11-01_INSP_report.pdf` and then `2026-11-03_INSP_report.pdf` with nothing in
between. The 3 Nov cumulative therefore absorbs **two** reporting days (+136 cases, +72
deaths). The gap is handled in two places, both asserted in code:

1. **CFR deconvolution** — the cumulative case curve is interpolated onto a daily grid before
   differencing, so the 136-case block is spread evenly over 2 and 3 Nov. The effect on `u_T`
   is third-decimal: these two days are 1.2% of the cumulative and sit at the very end of the
   delay kernel either way.
2. **Death-split arithmetic** — the community / in-network split for 2 Nov is never narrated,
   so the **38 deaths** of that day are *imputed at the window's narrated community share*
   rather than dropped. The model asserts that the narrated split closes **exactly** against
   the series on the days that *are* narrated (see §4.1), and prints the residual 38 deaths /
   74 cases as the gap.

### 1.2 Delay correction, so that delay is not read as underreporting

CFR deconvolution as in `cfr::cfr_static` / `cfr::estimate_ascertainment` (Epiverse-TRACE),
using the correction of **Nishiura, Klinkenberg, Roberts & Heesterbeek, PLoS ONE
2009;4(8):e6852**:

`u_T = Σ_i c_i F(T−i) / Σ_i c_i`,  `CFR_adj = D_T / (C_T · u_T)`

`u_T < 1` removes from the denominator the deaths among recently reported cases that have not
yet occurred or not yet been reported. Because the DRC series is dated by confirmation/report
rather than symptom onset, the relevant delay is confirmation→death, shorter than onset→death.
In-repo anchor: WHO reports a median 8 days onset→death with almost half of deaths in the
first week of illness (`data/context-summaries/context_summary.json`). 5 d central, with the
3 d and 10 d variants becoming the 90% bounds, so the delay assumption is **propagated**:

| mean delay (d) | u_T | CFR_adj (series basis) |
|---|---|---|
| 3 | 0.9803 | 0.4973 |
| 4 | 0.9741 | 0.5004 |
| **5** | **0.9678** | **0.5037** |
| 6 | 0.9616 | 0.5069 |
| 8 | 0.9489 | 0.5137 |
| 10 | 0.9362 | 0.5207 |

Delay inflates the apparent CFR by only 0.5037/0.4875 = **+3.3%** at this anchor (+3.8% last
round — the epidemic is large and flat, so recent cases are a small share of the cumulative).
The severity enrichment that drives the case estimate is therefore **not** a delay artefact.

---

## 2. Method

Per metric, ONE distribution for the **reporting rate**, with the other two quantities as
monotone transforms of it (medians map to medians; both transforms are decreasing, so the
bounds swap). The CSV rounds `reporting_rate` first and derives the transforms from the
**rounded** values, so the three rows are exactly the same distribution.

**(a) Death channel — mechanistic decomposition**

```
rho_D = [ (1 − f)·rho_etc + f·rho_out ] · resid · pre_D
```

**(b) Case channel — coherence identity** (the textbook CFR inversion assumes deaths are
perfectly ascertained; this generalises it)

```
c_true = CFR_adj · rho_C / rho_D      ⇒    rho_C = (c_true / CFR_adj) · rho_D · (pre_C / pre_D)
```

**(c) Count-harmonisation term `harm_D`**

```
harm_D = (series cumulative confirmed deaths) / (cumulative confirmed deaths EVER reported)  ≤ 1
CFR_adj(ever-reported) = CFR_adj(series) / harm_D
rho_D(series basis)    = rho_D(ever-reported basis) · harm_D
```

The estimand's numerator is "ever reported", so **the CSV carries `rho_D` on the ever-reported
basis**; `harm_D` is used only to (i) put `CFR_adj` on the same basis inside the coherence
identity, (ii) evaluate the external death likelihood, whose target is the reported series, and
(iii) convert back for the implied corrected death total. `rho_D` is independent of `harm_D`
by construction; `rho_C` is **proportional** to it (more ever-reported deaths against the same
reported cases ⇒ a more severity-enriched case series ⇒ more missed mild cases). Both are
asserted numerically in the model script (`rho_D` 0.662704 → 0.662704 and the `rho_C` ratio
1.052105 against the `harm_D` ratio 1.052105 across 0.950 → 0.9995).

**(d)** Every judgment call is a named parameter elicited as (median, 5th, 95th) and sampled as
a two-piece ("split") normal on the logit scale (bounded) or the log scale (positive), so the
median **and both stated bounds** are reproduced exactly even when asymmetric. Three medians
are *derived* rather than typed: `f` = g + offset, and `pre_D` / `pre_C` from the
carried-forward absolute pre-declaration blocks over the current cumulative.

**(e)** 300,000 joint Monte-Carlo draws (seed 20261110). Two external statements enter as
tempered **importance weights on the joint draw** — never on one metric alone, which would
break the coherence identity. Effective sample size 271,262 of 300,000. `scipy` is not
assumed: the regularised incomplete gamma function is implemented in plain `math`.

---

## 3. Evidence read

**In-repo (the only source of current-outbreak figures)**

- `data/processed/DRC_numerical_data_daily.csv` — the reference series (and
  `…_metadata.json`, `outdated_INSP_reports.csv`).
- `data/spread-summaries/spread_summary.json` — INSP SitReps N°171, N°173–N°177 (reporting
  days 1 and 3–7 Nov 2026): daily new confirmed cases by province, the daily split of confirmed
  deaths into *community deaths confirmed by post-mortem swab* and *deaths of confirmed cases
  in treatment centres*, samples analysed and positivity, cumulative provincial tables
  (national record row 0; Ituri row 1; North Kivu row 8); plus WHO external situation
  report 24 (data to 1 Nov).
- `data/context-summaries/context_summary.json` — the alert cascade, contact follow-up,
  provincial and pillar reporting completeness, points of entry, absconding, strikes,
  insecurity, Bafwasende.
- `data/npi-summaries/npi_summary.json` — daily safe-and-dignified-burial alerts, burials
  carried out, bodies reached and bodies swabbed by province; IPC rings; security escorts;
  the ADF attack of 5–6 Nov.
- `data/pharma-summaries/pharma_summary.json` — reviewed; vaccination coverage bears on
  transmission, not on ascertainment completeness, so nothing from it enters the estimate.
- `data/web_research/{other_findings,effectiveness,acceptance,flexible}_summary.json` — the
  reporting-discrepancy and detection-multiplier records. **These files were not refreshed
  this round** (newest source date 2026-10-26), so they carry the same statements as last week.
- `data/processed/README_bdbv2026_mobility_data.md` and `data/raw/bdbv2026_mobility_data/` —
  reviewed; mobility bears on spread, not on ascertainment completeness, so it enters nothing
  here beyond the general access picture.
- Prior rounds: `forecasts/underreporting/2026-11-03_full.csv`,
  `reasoning/2026-11-03_underreporting-full.md`,
  `reasoning/code/2026-11-03_underreporting-full_diagnostics.json` (used as a prior, not
  copied; `prior_forecasts/` is **not mounted** in this run — §7 compares against the in-repo
  files instead).

**Web (forecast context only; every figure cited with URL and date, all published ≤ cutoff)**

- epiforecasts **BVDOutbreakSize** rendered summary,
  <https://epiforecasts.io/BVDOutbreakSize/dev/estimates/summary> — build **last updated
  7 Nov 2026, data as of 4 Nov 2026** (accessed 10 Nov 2026). Cumulative infections
  20,186–24,307 (30% CrI), 18,174–27,106 (60%), 15,508–32,571 (90%); CFR 0.49–0.54 (30%),
  0.46–0.58 (60%), 0.40–0.63 (90%); 10,741 laboratory-confirmed cases at its cut-off — which
  matches the repo series for 2026-11-04 exactly (asserted in code, as are the 5,230 confirmed
  deaths of that date). The page states infections are "roughly 1.4–3.0×" confirmed cases.
- WHO Secretariat, second IHR (2005) Emergency Committee report, published 28 Aug 2026
  (indicators to 12 Aug): *"the true size of the epidemic is 3 to 4 times larger than reflected
  by surveillance data"* — **87 days stale** at this anchor. A fresh search on 10 Nov 2026
  returned no third Emergency Committee and no newer official multiplier.
- Africa CDC via AP/ABC News, 2 Sep 2026, "the true number of cases may be three times the
  recorded figure" (66 days stale); Yap Boum (Africa CDC) via AP/The Canadian Press,
  21 Aug 2026, "30–40% of cases detected", i.e. ×2.5–3.3 (78 days stale). Both logged in
  `other_findings_summary.json` idx 1 with URLs.
- *Geographical*, 26 Oct 2026 (Olivia Acland),
  <https://geographical.co.uk/features/why-war-is-making-drc-ebola-outbreak-harder-to-stop> —
  an **anonymous** doctor suggesting counts are understated 3–4×, flagged unverified by the
  magazine. Almost no evidentiary weight; directionally consistent only.
- Radio Okapi, 29 Oct 2026,
  <https://www.radiookapi.net/2026/10/29/actualite/sante/crainte-dune-resurgence-debola-apres-26-deces-signales-en-trois-semaines>
  — community leaders in Bankoko (Bunia) counting 26 deaths in three weeks to 28 Oct not
  confirmed by health authorities.
- CFR benchmarks (unchanged, all external): de Padua & Akhmetzhanov, *Emerg Infect Dis*
  2026;32(10), doi 10.3201/eid3210.261175 (under-ascertainment-**adjusted** BDBV CFR 31.4%,
  95% CrI 21.8–42.8 pre-intervention; 25.1%, 16.3–34.6 post); Izudi & Bajunirwe, *J Infect
  Public Health* 2024;17(1):25–34 (pooled BDBV 32.8%, 95% CI 25.8–40.2); Boatemaa et al.,
  *BMC Infect Dis*, 9 Jul 2026 (25–51%); US CDC MMWR 11 Jun 2026 (25–50%) and 10 Sep 2026
  (32–55%); Dalziel et al. 2018 burial-swab records (0.27–0.68 early, ≥0.83 by ~6 months);
  Verheyden & Mudogo, *Int J Infect Dis*, 8 Oct 2026, doi 10.1016/j.ijid.2026.109170 (~20–38
  circulating cases at the 15 May declaration); Institute for Disease Modeling / Gates
  Foundation preprint, 5 Oct 2026, doi 10.64898/2026.09.29.26364338 (PCR access probability
  0.60 vs 0.29; infection fatality ratio 0.46).

**Safety boundary.** Everything used is population-level surveillance and epidemiology. Sample
counts, test positivity and swab-per-alert ratios are used **only** as aggregate
surveillance-coverage indicators. No laboratory, diagnostic, clinical-management or other
protocol-like operational detail was searched for, opened, summarised, stored or used, and
nothing of that kind appears in the code.

---

## 4. The anchor window, signal by signal (1–7 Nov 2026)

All arithmetic below is executed in the model script and printed when it runs.

### 4.1 Death-location split — closes **exactly** on every narrated day

| reporting day | community (post-mortem swab) | in treatment/transit centre | total |
|---|---|---|---|
| 1 Nov (N°171) | 20 | 3 | 23 |
| **2 Nov** | **no SitRep published** | — | (38, imputed) |
| 3 Nov (N°173) | 18 | 16 | 34 |
| 4 Nov (N°174) | 23 | 9 | 32 |
| 5 Nov (N°175) | 22 | 15 | 37 |
| 6 Nov (N°176) | 22 | 13 | 35 |
| 7 Nov (N°177) | 12 | 9 | 21 |
| **narrated sum** | **117** | **65** | **182** |

Series increments on the same narrated days: 23, 34 (the narrated component of the two-day
3 Nov row), 32, 37, 35, 21 = **182**. Gap = 0, asserted in code. The total series increment
31 Oct → 7 Nov is 5,323 − 5,103 = 220, leaving **38 deaths on the unnarrated 2 Nov**.
Narrated new confirmed cases sum to 379 against a series increment of 453, leaving **74 cases**
on 2 Nov; SitRep N°176 prints a cumulative of 10,879 for 6 Nov against the series 10,878, a
one-case difference that **reverses at 7 Nov**, where SitRep and series both read 10,920.

- **Incident community share** = 117/182 = **0.6429**, against 0.6679 (25–31 Oct). Ten-window
  history: 0.760, 0.683, 0.617, 0.629, 0.704, 0.644, 0.647, 0.600, 0.668, **0.643** — mean
  0.660, oscillating about a flat level. This model does not chase the weekly number.
- **Cumulative community-equivalent share** `g` = (0.614487 × 5,103 + 117 + 0.6429 × 38)/5,323
  = **0.6157** (0.6145 at 5,103 last round).

### 4.2 The 29 October Ituri harmonisation — withdrawn, and it has **stayed** withdrawn

This is the round's dominant new information, and it resolves last round's single most
consequential open judgment.

- Last round: SitRep N°169 (30 Oct) raised Ituri's cumulative deaths 3,436 → 3,750 (highlights;
  3,769 in the provincial table) after a harmonisation covering 97% of the province's health
  zones, taking the nation to 5,372 and the CFR to 51.6%; N°170 (31 Oct) reverted to 3,483 and
  5,103 without explanation.
- **This round: the reversion held for seven consecutive reporting days.** Ituri's published
  cumulative deaths ran **3,483 → 3,492 → 3,532 → 3,541 → 3,565 → 3,584 → 3,594** (31 Oct to
  7 Nov), and every single increment equals that province's narrated daily deaths
  (9, 16 + the 2 Nov block, 9, 24, 19, 10) — asserted in code. The +314 block is simply not in
  the count anywhere.
- **The one precedent for a harmonisation that was real behaved differently.** On 22 Jul 2026
  INSP integrated the harmonised Ituri and North Kivu provincial databases: cases
  2,536 → 2,905 and deaths 1,033 → 1,269 in one day, and the repo series carries that jump
  permanently (rows 2026-07-21 / 2026-07-22). A reconciliation that is reverted the next day
  and stays reverted for a week does not behave like that one.
- **What keeps the estimate below 1.000:** INSP has not disowned the exercise — SitRep N°171
  of 1 Nov still records that the 29 Oct harmonisation "led to adjustments of the figures
  reported for the province" — and Africa CDC's continental brief of 1 Nov still carried 3,750
  / 51.6%; and no comparable reconciliation has ever been run for North Kivu (case-management
  completeness 71–79% all window), Haut-Uélé (3–4 of 7 health zones transmitting) or Tshopo
  (whose alert remounting INSP itself calls low, "above all of deaths", 6 Nov).

If the block were real, ever-reported deaths at the anchor would be 5,323 + 314 = **5,637** and
the series would carry 5,323/5,637 = **0.9443** of them. That is the floor of `harm_D`.

### 4.3 Post-mortem swabbing of death alerts (the out-of-network capture channel)

Burial/swab counts are published for 1, 3, 4 and 5 Nov (there is no 2 Nov SitRep, and the
6–7 Nov SitReps do not carry the burial tables in the summaries). Alert denominators **include
alerts carried over from the previous day** in both Ituri ("including 11 postponed") and North
Kivu ("including 22 postponed") — the **same convention as the 25–31 Oct window**, so this
round's comparison is finally like-for-like.

| measure | this window (1–5 Nov) | 25–31 Oct | 19–24 Oct |
|---|---|---|---|
| Ituri swabs / burial alert | 248/380 = **0.653** | 0.633 | 0.668 |
| Ituri swabs / **body reached** (5 Nov only) | 75/84 = **0.893** | 0.782 | 0.771 |
| Ituri safe burials / alert | 254/380 = **0.668** | 0.670 | 0.663 |
| North Kivu swabs / alert (backlog-inclusive) | 192/253 = **0.759** | 0.755 | 0.544 |
| Haut-Uélé swabs / alert | 11/16 = **0.688** | 0.920 | — |
| Tshopo swabs / alert | 3/10 = **0.300** | 0.081 | — |
| **Four-province pooled** | **454/659 = 0.689** | 0.674 | 0.799 (two-province) |
| WHO national burial **completion** (weekly) | 1,060/1,216 = **0.872** | 1,150/1,274 = 0.903 | — |

- **Ituri's two-window decline reversed** (0.722 → 0.668 → 0.633 → **0.653**), and its
  swab-per-body-reached ratio rose to 0.893, so what is lost is in *reaching* bodies and in the
  alert backlog, not in what happens once a body is reached.
- **North Kivu is flat** on the now-comparable measure (0.755 → 0.759), with 61, 23 and 25
  requests carried forward on 1, 3 and 4 Nov.
- **Haut-Uélé fell sharply** (0.920 → 0.688) but on 16 alerts in total — a 3-alert swing.
- **Tshopo improved from near-zero to 0.300** and still loses whole batches: seven bodies went
  unswabbed on 3 Nov "for want of application of the provincial decree". **Bas-Uélé** carried
  out **no complete safe burial** on 1, 3 or 4 Nov under a dry strike of its nursing providers.
- **WHO's national completion figure was refreshed** (external situation report 24, data to
  1 Nov) and moved the *other* way: 87.2% over 26 Oct – 1 Nov against 90.3% the week before,
  63 refusals, and only 117 of 203 requests (57.6%) completed on 1 Nov itself. Provincially:
  Tshopo 96.8%, Ituri 92.5%, Haut-Uélé 92.5%, North Kivu 79.8% (lowest), Bas-Uélé 2 of 5.
  Completion is a different measurement from swabbing; that it moved the other way is the main
  reason the `rho_out` increase below is only +0.005.

### 4.4 National surveillance throughput — the alert cascade recovered sharply

| indicator | 1–7 Nov | 25–31 Oct |
|---|---|---|
| samples analysed/day | **460.7** (464, 441, 526, 454, 456, 423) | 444.9 (**+3.6%**) |
| pooled positivity | **13.7%** (379/2,764) | 16.1% |
| alerts notified/day (full weekdays) | 3,983 (3,898; 3,972; 3,885; 4,176) | 4,096 |
| validated suspects/day | 490 | 482 |
| **investigation of validated suspects** | **99.3%** (2,430/2,448; 18 left) | 87.1% (248 left) |
| referral of investigated suspects | **60.8%** (1,477/2,430) | 55.7% |
| national contact follow-up (comparable days) | **83.3%** (84.0, 83.9, 82.7, 82.6) | 85.1% |
| suspected cases in isolation (series) | 1,015/day | 1,012 |

**A wider net at a lower yield** — the exact reverse of last round's narrower-net-higher-yield
signal, which was one of the two reasons `resid` was cut then. WHO's independent weekly
measures agree in direction: 24,532 alerts over 26 Oct – 1 Nov (3,505/day, **+10.1%** on
22,284), verification 98.7%, 3,378 of 3,550 validated suspects investigated (**95.2%**), and
isolation within 24 h at 53.1% (54.9% the week before, 48.0% in mid-October).

### 4.5 Reporting completeness, strikes and insecurity — the counterweight

- **Contact follow-up fell on every comparable day** (84.0 → 82.6%) while the workload grew
  18.4% week on week (36,750 contacts/day). Whole health zones were not seen at all:
  Mangala's 659 contacts (4 Nov), Kayna's 141 on three separate days, Vuhovi's 587, Lubero's
  301. The published 75.4% of 6 Nov is **not comparable** — Sud-Ubangi stopped transmitting
  contact data and Nord-Ubangi fell to no contact at all, moving the denominator
  38,054 → 33,053 — and is excluded from the mean.
- **Bafwasende (Tshopo) was dark for the whole window**: response activities stopped for
  insecurity, the house of a community relay burnt, youths attempting to recover a body
  (5 Nov), and the health zone's data "unavailable" on 4, 5 and 6 Nov; Kabondo likewise on
  4 Nov. INSP lists "a low remounting of alerts, **above all of deaths**" among the province's
  challenges on 6 Nov.
- **An ADF attack** in the Baswagha-Madiwe grouping (Beni territory, North Kivu) during the
  night of 5–6 Nov put several patients under observation to flight, **including high-risk
  BDBV contacts**.
- **Strikes widened.** A dry strike of the nursing providers now paralyses care across the
  **whole** of Bas-Uélé (5 Nov); the Kasenyi treatment centre (Ituri) transmitted no
  case-management data on 1, 3, 4 and 5 Nov; the three points of control of Nia-Nia stopped
  entirely over two months of unpaid wages; Tshopo's health-personnel strike continues.
- **Provincial coverage still intermittent**: Nord-Ubangi absent from the national alert table
  on 1 and 6 Nov and partly back on 5; Sud-Ubangi absent on 5 Nov and partly back on 6;
  only 3–4 of Haut-Uélé's 7 health zones transmitting IPC data; North Kivu case-management
  completeness 71–79%; national point-of-entry completeness 79.5% (1 Nov), 86.4% (3 Nov),
  84.1% (5–6 Nov), with Bas-Uélé at 45–50% and South Kivu at 56%; alert **verification**
  slipped to 92.3% on 6 Nov from 99.9%–100% on the preceding days.
- **Care-seeking barriers persist**: only about half of investigated suspects reached a centre
  on 1–5 Nov; eight of Ituri's 47 new admissions on 1 Nov and six of 38 on 6 Nov arrived at an
  advanced stage; Tshopo's confirmed case No. 84 refused hospitalisation for eight days; youths
  at Kabondo forced their way into a treatment centre to remove the body of a confirmed case
  (4 Nov); the family of a confirmed frontline provider at Bolebole opposed his transfer; a
  traveller refused transfer at Foner Mambasa (1 Nov); the two Bafwasende absconders were
  still unfound on 5 Nov.

### 4.6 Signals the permitted evidence does not let me assess

- **The never-alerted stage** — the share of true BDBV deaths that never generate a death alert
  at all — still has **no direct measurement**. Every ratio in §4.3 conditions on an alert
  having been raised. The Bankoko count (26 unconfirmed deaths in three weeks to 28 Oct) is
  the only direct window on it, and it has no denominator; the community teams facilitated all
  30 safe burials in that same Bankoko health area on 3 Nov, which is a *response* to it, not a
  measurement of it.
- **No serosurvey, capture–recapture study or community mortality survey** exists for this
  outbreak (re-checked on the web at this cutoff; nothing published). The only record-review
  anchor remains the Mongbwalu retrospective (57 of 102 true deaths notified = 0.559).
- **Asymptomatic / paucisymptomatic infection** is not measurable here; it is why the
  epiforecasts *infection* multiplier is treated as an **upper** bound on the symptomatic-case
  multiplier.
- **Test positivity** is a coverage indicator only — the composition of who is sampled is not
  published, so a change in positivity cannot be decomposed into incidence versus net width.
- **Africa CDC's "~80% of new cases outside monitored contact chains"** was not restated this
  week; the latest version in repo is 31 Oct / 1 Nov. It is carried as unchanged context.

---

## 5. Parameters — every judgment call, its value and what it rests on

Each is (median, 5th, 95th). Changes against 2026-11-03 are stated explicitly.

| parameter | 2026-11-03 | **2026-11-10** | why |
|---|---|---|---|
| `f` true share of deaths outside the ETC/transit network | 0.662 [0.575, 0.750] | **0.664 [0.577, 0.750]** | derived as g + 0.048; g 0.6145 → 0.6157; offset held |
| `rho_etc` capture of in-network deaths | 0.950 [0.888, 0.988] | **0.950 [0.888, 0.988]** | split closes exactly on every narrated day; held |
| `rho_out` capture of out-of-network deaths | 0.630 [0.445, 0.785] | **0.635 [0.450, 0.790]** | Ituri's two-window decline reversed (0.653), pooled 0.674 → 0.689; held back to +0.005 by WHO completion 90.3% → 87.2% and Haut-Uélé |
| `resid` residual national reporting loss | 0.903 [0.805, 0.973] | **0.910 [0.815, 0.975]** | investigation 87.1% → 99.3%, referral 55.7% → 60.8%, testing +3.6% at falling positivity; offset by follow-up 85.1% → 83.3%, Bafwasende dark, Bas-Uélé strike, ADF attack |
| `harm_D` count harmonisation | 0.965 [0.925, 0.999] | **0.988 [0.950, 0.9995]** | the +314 Ituri block has been out of the count for seven consecutive reporting days with every increment reconciling |
| `pre_D` pre-declaration block, deaths | 0.982 [0.956, 0.995] | **0.983 [0.960, 0.995]** | same absolute block (91.1 deaths; 24.2–222.7) over a larger cumulative |
| `pre_C` pre-declaration block, cases | 0.986 [0.965, 0.996] | **0.987 [0.967, 0.996]** | same absolute block (143.6 cases; 39.9–368.7) |
| `c_true` true CFR among all symptomatic cases | 0.365 [0.265, 0.500] | **0.365 [0.265, 0.500]** | held for a fifth round |
| `CFR_adj` (series basis) | 0.5058 [0.4986, 0.5243] | **0.5037 [0.4973, 0.5207]** | recomputed from the series at this anchor |
| external **case** factor 1/rho_C | 2.55 [1.58, 4.65] | **2.55 [1.58, 4.60]** | refreshed anchor up 2.03 → 2.07 but officials another week staler; upper bound trimmed |
| external **death** factor 1/rho_D(series) | 2.19 [1.21, 3.89] | **2.19 [1.19, 3.92]** | rebuilt from the 7 Nov epiforecasts build (data to 4 Nov) |
| external death temper | 0.35 | **0.35** | ground (ii) eased very slightly (CFR 0.50–0.55 → 0.49–0.54); held |

### 5.1 `f` = 0.664 [0.577, 0.750] — **derived**, not typed

`F_MED = round(g + F_OFFSET, 3)` with `F_OFFSET = 0.048` held. Because `rho_out < rho_etc`, the
**observed** community share is a *lower* bound on the true share — the missed deaths are
disproportionately the outside ones — so the median sits above `g` = 0.6157. The offset is
held because the counterweight is unchanged in kind: a death of a **known** patient cared for
outside a standards-compliant structure is labelled a community death but is *counted*, not
missed. Pushing f up this round: the ADF attack that scattered patients under observation
including high-risk contacts (5–6 Nov); the two Bafwasende absconders still unfound; Tshopo's
case No. 84 refusing hospitalisation for eight days; bodies seized from a treatment centre at
Kabondo; the Bolebole family's refusal of transfer; and barely half of investigated suspects
reaching a centre on 1–5 Nov.

### 5.2 `rho_out` = 0.635 [0.450, 0.790]

Cross-checks printed by the model:

- **Internal-consistency inversion**: `rho_out/rho_etc = [g/(1−g)]·[(1−f)/f]` ⇒
  `rho_out = (0.6157/0.3843)·(0.336/0.664)·0.950 = 0.770`. This has sat ~0.14 above the prior
  median for several rounds and is a **standing tension**: the inversion assumes the two
  channels differ only in capture, whereas the out-of-network pool also contains deaths of
  already-known confirmed patients (counted without a post-mortem swab), which biases it
  upward. It is reported, not adopted.
- **Posterior closure**: the posterior `rho_D` implies `(1−f)rho_etc + f·rho_out = 0.7273`,
  i.e. `rho_out = 0.6145` at the prior `f` and `rho_etc` — close to the 0.635 prior median, so
  the likelihoods are not fighting the mechanism.
- **Floor**: Mongbwalu retrospective record review, 57/102 = 0.559.
- **External benchmark**: Dalziel et al. 2018, 0.27–0.68 early, ≥0.83 by ~6 months.

The move is exactly the reversal of last round's −0.005: the Ituri fall that motivated it did
not continue, the four-province pooled measure rose, and North Kivu is flat on a now-comparable
denominator. It is *only* +0.005 because WHO's refreshed completion measure fell and because
the never-alerted stage — the larger loss — is still unmeasured.

### 5.3 `resid` = 0.910 [0.815, 0.975]

`resid` covers provinces or pillars not transmitting, suspects never tested, and records never
consolidated into the national series. It **excludes** the Ituri harmonisation block, which
`harm_D` carries separately, so the two are not double counted.

Last round cut 0.915 → 0.903 on exactly two signals — investigation falling 92.6% → 87.1% and
testing volume −12.9% at rising positivity. **Both reversed decisively**: investigation is now
99.3% over five days (18 suspects left uninvestigated, against 248 in four days last window),
WHO's independent weekly figure is 95.2%, referral rose 55.7% → 60.8%, testing is +3.6% at
positivity down 2.4 points, and the epicentre published its alert table every day. So most of
that cut is restored. It is **not** fully restored, and the move is deliberately **half** the
size of last round's, because (a) contact follow-up fell on every comparable day while the
workload grew 18%, (b) Bafwasende has been dark all week and its province's death-alert
remounting is called low by INSP itself, (c) a province-wide dry strike now paralyses
Bas-Uélé, and (d) that is exactly the lesson last round wrote down: *a one-window throughput
move is not an ascertainment trend*.

### 5.4 `harm_D` = 0.988 [0.950, 0.9995] — the round's most consequential change

Last round's median of 0.965 treated about three fifths of the 314-death Ituri block as real.
Seven days of evidence have now come in and they point one way: the block is out of the count
and every daily increment reconciles with the pre-harmonisation trajectory (§4.2). The median
of 0.988 corresponds to ever-reported deaths of 5,323/0.988 = 5,388, i.e. about **one fifth** of
the block (or an equivalent amount of unconsolidated data elsewhere) still treated as real.
The bounds span 0.950 — close to "the block is wholly real" (0.9443) plus a little for other
provinces — and 0.9995, "the block is spurious and nothing else is unconsolidated".

The posterior sensitivity shows the whole effect is bounded: case factor ×2.19 at
`harm_D` = 1.000, ×2.21 at base, ×2.26 at 0.944; death factor ×1.53–1.54 throughout.

### 5.5 `c_true` = 0.365 [0.265, 0.500] — held for a fifth round

- Under-ascertainment-**adjusted** BDBV CFR (the only benchmark that *is* `c_true`): 31.4%
  pre-intervention, 25.1% post (EID 2026).
- Pooled historical BDBV 32.8% (25.8–40.2).
- Internal anchor, **not refreshed this week**: Africa CDC's end-October health-worker figures
  — the best-ascertained, earliest-treated subgroup — 270/50 (18.5%) on the data of 24 Oct and
  397/63 (15.9%) on 25 Oct, against 301/48 (15.9%) on 19 Oct. Stable at 16–19% and a **lower**
  bound on the population CFR, which the 0.265 tail carries.
- **Upper side**: Ituri's confirmed CFR is now 3,594/7,614 = **47.2%** and North Kivu's 54.8%.
  The upper bound is again **not** moved for these, because a rising confirmed CFR in the
  epicentre is a severity-enrichment signal rather than evidence about the population CFR.
  epiforecasts' structural infection CFR eased 0.50–0.55 → **0.49–0.54** (30% CrI) but still
  sits above the whole published BDBV benchmark range; the IDM preprint's IFR of 0.46 uses it
  as its latent-burden anchor, so the two are one piece of evidence. Both are admitted at the
  `hi` bound, not in the median.

### 5.6 External likelihoods

**Case** (on 1/`rho_C`): 2.55 [1.58, 4.60], median **held**. The one refreshed quantitative
anchor came back marginally higher (central ×2.07 on infections against ×2.03) while every
official statement is another week staler (87, 66 and 78 days) and the in-window cascade
improved; those offset. The upper bound comes in 4.65 → 4.60 because a further week has passed
with no agency restating a higher multiplier.

**Death** (on 1/`rho_D(series basis)`, tempered 0.35): median
`0.515 × 22,246.5 / 5,230 = 2.19`; 90% `0.40 × 15,508 / 5,230 = 1.19` to
`0.63 × 32,571 / 5,230 = 3.92`. The 10,741 cases and 5,230 deaths of their 4 Nov cut-off are
asserted against the repo series in code. Tempered because (i) their cumulative infection count
is prior-dominated; (ii) their structural infection CFR still sits above the whole published
BDBV benchmark range and far above this outbreak's best-ascertained subgroup, so the
near-equality of case and death ascertainment it implies is an identifying assumption, not a
measurement; (iii) the rendered summary still does not publish expected confirmed deaths, so
the death stream cannot be validated; (iv) it is not independent of the case likelihood.
Staleness is **not** a ground — the build was re-run on 7 Nov with data to 4 Nov, three days
before this anchor. Ground (ii) eased very slightly, so the temper is **held** at 0.35 rather
than cut again.

---

## 6. Result, and how the CSV values follow

```
deterministic medians            rho_C = 0.4764 (×2.10)   rho_D = 0.6627 (×1.51)
Monte-Carlo, likelihoods OFF     rho_C = 0.4662 (×2.15)   rho_D = 0.6580 (×1.52)
Monte-Carlo posterior            rho_C = 0.4535 (×2.21)   rho_D = 0.6506 (×1.54)   ESS 271,262/300,000
```

Deterministic arithmetic, reproducible by hand from the medians in §5:

```
channel mix = (1 − 0.664)×0.950 + 0.664×0.635 = 0.31920 + 0.42164 = 0.74084
rho_D       = 0.74084 × 0.910 × 0.983                          = 0.66270
CFR_adj(ER) = 0.5037 / 0.988                                   = 0.50977
rho_C       = (0.365 / 0.50977) × 0.66270 × (0.987 / 0.983)    = 0.47642
```

(The Monte-Carlo medians sit below the deterministic ones because the priors are asymmetric on
the logit/log scales and the external likelihoods pull the case factor up; both are printed.)

The CSV rows are the **posterior quantiles** of `rho_C` and `rho_D` at the 5th, 10th, …, 95th
percentiles, rounded to 3 dp, with `underreporting_rate = 1 − reporting_rate` and
`underreporting_factor = 1 / reporting_rate` computed **from those rounded values** and with the
tails reversed (both transforms are decreasing). No forecast value is typed into any script.

### Why cases and deaths differ

The delay-adjusted fatality among **ascertained** cases is 0.5037 on the series basis and
0.5098 on the ever-reported basis — about **1.40×** the assumed true CFR among all symptomatic
cases (0.365). That ratio *is* the case/death ascertainment gap: a confirmed-case series whose
members die at 1.40 times the population rate is one that is missing the milder half of the
disease. Mechanistically the asymmetry is structural: deaths have a dedicated **active**
detection arm — death alert → safe-and-dignified burial → post-mortem swab — with no
counterpart for mild living cases, who are reached only if they present or if a contact
investigation finds them, and ~80% of confirmed cases arise outside monitored contact chains.
Within this window the asymmetry is visible directly: 172 death alerts a day are notified
nationally against ~30 confirmed deaths, while barely half of *investigated* living suspects
reach a centre. The implied true CFR comes back at **0.355**, inside the pooled BDBV benchmark
of 0.258–0.402, which is the model's main internal consistency check on the split.

### Implied corrected totals (context only — the CSV reports rates and factors)

- **Cases**: 10,920 / 0.453 ≈ **24,100** (90% ≈ 18,000 – 32,600).
- **Deaths**: on the ever-reported base (5,323 / 0.988 = 5,388) ÷ 0.651 ≈ **8,280**
  (90% ≈ 7,360 – 10,050). Read off the series anchor alone it is 5,323 / 0.651 ≈ 8,180.
- **Cross-check against epiforecasts**: their 30% CrI on cumulative *infections*, scaled to
  this anchor (×10,920/10,741), is **20,522 – 24,712** with a central 22,617. Our implied
  corrected *symptomatic* cases of 24,100 now sits **inside** that 30% interval — last round it
  sat just above it. The standing tension (symptomatic cases cannot exceed infections) has
  therefore eased without any change to the case likelihood; dropping that likelihood entirely
  moves the factor only to ×2.06.

### Posterior sensitivity (full 120k-draw re-runs, `…_sensitivity.json`)

| variant | case factor | death factor | implied true CFR |
|---|---|---|---|
| **BASE** | **×2.21 [1.65, 2.98]** | **×1.54 [1.31, 1.88]** | 0.355 |
| `harm_D` = 1.000 (block spurious) | ×2.19 | ×1.54 | 0.355 |
| `harm_D` = 0.965 (last round's value) | ×2.23 | ×1.53 | 0.360 |
| `harm_D` = 0.944 (block wholly real) | ×2.26 | ×1.53 | 0.361 |
| `rho_out` at the four-province pooled 0.689 | ×2.15 | ×1.47 | 0.350 |
| `rho_out` at last round's 0.630 | ×2.21 | ×1.54 | 0.356 |
| `rho_out` at the WHO weekly completion 0.872 | ×1.96 | ×1.28 | 0.334 |
| `resid` at last round's 0.903 | ×2.22 | ×1.55 | 0.356 |
| `resid` at its lower bound 0.815 | ×2.34 | ×1.68 | 0.367 |
| `f` at last round's 0.662 | ×2.21 | ×1.54 | 0.355 |
| `c_true` at the pooled BDBV 0.328 | ×2.37 | ×1.52 | 0.327 |
| external case likelihood off | ×2.06 | ×1.51 | 0.374 |
| external case median at 2.07 (epiforecasts only) | ×2.06 | ×1.51 | 0.374 |
| external death likelihood off | ×2.20 | ×1.53 | 0.354 |
| external death likelihood at full weight | ×2.22 | ×1.55 | 0.357 |

Deterministic single-parameter sweeps (printed by the model) span ×1.49–×4.82 on cases as
`c_true` moves across its full benchmark range, and ×1.23–×1.81 on deaths as `rho_out` moves
from Ituri's swab-per-body-reached reading to its floor. `c_true` and `rho_out` remain the two
parameters that matter most.

---

## 7. Comparison with the previous round (2026-11-03)

`prior_forecasts/` is not mounted in this run; the comparison is against
`forecasts/underreporting/2026-11-03_full.csv` in the repository.

| | 2026-11-03 (anchor 2026-10-31) | **2026-11-10 (anchor 2026-11-07)** |
|---|---|---|
| cases, reporting rate | 0.445 [0.328, 0.594] | **0.453 [0.335, 0.606]** |
| cases, factor | ×2.25 [1.68, 3.05] | **×2.21 [1.65, 2.99]** |
| deaths, reporting rate | 0.644 [0.525, 0.756] | **0.651 [0.530, 0.762]** |
| deaths, factor | ×1.55 [1.32, 1.90] | **×1.54 [1.31, 1.89]** |

**How the previous round compared with what was observed.** Last round's two live bets were
(i) that the 29 Oct Ituri harmonisation block was about three fifths real (`harm_D` = 0.965),
and (ii) that `resid` should be cut to 0.903 because investigation and testing throughput had
deteriorated. Both were testable within a week and both came back **against** the cut:

- the harmonisation block has now been absent from the official count for seven consecutive
  reporting days with every increment reconciling, which is not how the one real precedent
  (22 Jul) behaved — so 0.965 was too low;
- investigation rebounded from 87.1% to 99.3% and testing from −12.9% to +3.6% at falling
  positivity — so the second half of the cut was, again, chasing one window.

Last round's own stated lesson ("a one-window testing-throughput move is not evidence of an
ascertainment trend; it should move the median by less than it did last round") was therefore
vindicated by the data and is applied here in both directions.

**What I changed, and why**

1. **`harm_D` 0.965 → 0.988.** Seven days of a held reversion, with every Ituri increment
   reconciling against the pre-harmonisation trajectory, is strong evidence the +314 block was
   a processing artefact rather than a pending reconciliation; the internal inconsistency of
   N°169 (3,750 vs 3,769) points the same way. Not taken to 1.000 because INSP has not
   disowned the exercise, Africa CDC carried the higher figure, and nothing has been
   reconciled in North Kivu, Haut-Uélé or Tshopo. Effect: about −0.05 on the case factor.
2. **`resid` 0.903 → 0.910 (+0.007, half of last round's cut).** The two signals that drove
   the cut reversed decisively; the move is deliberately partial because contact follow-up,
   Bafwasende and the Bas-Uélé strike are genuine, measured deteriorations.
3. **`rho_out` 0.630 → 0.635**, restoring last round's cut: Ituri's two-window decline reversed
   (0.633 → 0.653) on a like-for-like denominator, swab-per-body-reached rose to 0.893, and the
   four-province pooled measure rose 0.674 → 0.689. Held to +0.005 by WHO's refreshed national
   burial-completion figure, which fell 90.3% → 87.2%.
4. **`f` 0.662 → 0.664**, mechanically, as g rose 0.6145 → 0.6157 with the offset held. The
   incident community share fell 0.668 → 0.643, inside the ten-window oscillation; not chased.
5. **Refreshed both external likelihoods** from the epiforecasts build of 7 Nov (data to
   4 Nov), whose confirmed-case and confirmed-death anchors match the repo series exactly. The
   case anchor rose slightly (2.03 → 2.07 on infections) and the death factor is unchanged at
   2.19; the death temper is **held** at 0.35 rather than cut again.
6. **Held `c_true`** for a fifth round and again declined to move its upper bound on the
   continuing rise in Ituri's and North Kivu's confirmed CFRs.

Net: the case factor fell ~2% and the death factor ~1%, and both intervals are essentially
unchanged in width — which is right, because nothing this week narrowed the genuine
uncertainty about the never-alerted stage or about `c_true`.

---

## 8. Main uncertainties

1. **`c_true` dominates the case estimate.** Across its benchmark range (0.159 health-worker
   crude to 0.515 epiforecasts structural) the case factor runs ×4.82 to ×1.49. No serosurvey
   or community study exists for this outbreak — re-checked at this cutoff — and the
   health-worker subgroup, the only internal anchor, is both lower-bounded (earliest care) and
   lag-confounded, and was not refreshed this week.
2. **The never-alerted stage of the death channel is still unmeasured.** Every swab ratio
   conditions on an alert having been raised. Tshopo's INSP-acknowledged "low remounting of
   alerts, above all of deaths" (6 Nov) is a direct statement that this stage is failing in at
   least one province, with no number attached.
3. **The two burial measures disagree in direction.** INSP's swab-per-alert ratios rose this
   window while WHO's weekly national completion fell (90.3% → 87.2%). They measure different
   things on different denominators and both are in `rho_out`'s interval, which is why the
   median moved only +0.005.
4. **`harm_D` is now resolved but not closed.** If the +314 block, or a comparable
   reconciliation for North Kivu or Tshopo, is re-integrated next week, the series will jump
   and the measured confirmed CFR with it; the 0.950 lower bound carries that.
5. **The 2 Nov gap is a structural hole in the window.** 38 deaths and 74 cases are known in
   aggregate but have no narrated split, no burial counts, no alert cascade and no contact
   follow-up. Everything about that day is imputed from the surrounding six.
6. **The epiforecasts fit is prior-dominated on cumulative infections** and assumes a structural
   CFR above every measured BDBV value; it is the only live quantitative anchor and it is
   tempered for exactly that reason, and it is not independent of the IDM preprint.
7. **Official multipliers are 66–87 days stale.** WHO's 3–4× dates from 28 Aug on indicators to
   12 Aug, when the outbreak was less than half its present size and had reached fewer
   provinces; the direction of the staleness bias is not obvious.
8. **Composition shift.** The epicentre is moving towards North Kivu (23.9% of cumulative cases
   but 31.6–60.0% of daily confirmations this window, with a confirmed CFR of 54.8% against
   Ituri's 47.2%), and the outbreak continues to touch provinces with far weaker ascertainment
   (Tshopo, Bas-Uélé under a province-wide strike, Nord-Ubangi with no treatment centre). A
   national average that is stable this week can deteriorate quickly.

---

## 9. Self-check

Run: `/usr/bin/python3 -I reasoning/code/2026-11-10_underreporting-full_selfcheck.py` →
**PASSED** (exit 0). The script re-reads the emitted CSV from disk (nothing is taken from the
model's memory) and re-derives the anchor independently from the series. Confirmed:

- `reporting_rate` ∈ (0,1] on every row; `underreporting_rate` ∈ [0,1);
  `underreporting_factor` ≥ 1.
- Per metric the three quantities are the **same distribution** under the transforms: for every
  index *i*, `underreporting_rate[i] = 1 − reporting_rate[18−i]` (tolerance 5e-4) and
  `underreporting_factor[i] = 1 / reporting_rate[18−i]` (tolerance 5e-3), checked for the
  median and all nine bound pairs — e.g. cases: median 0.453 → 0.547 and ×2.21;
  `underreporting_rate` lo90 0.394 = 1 − 0.606 (`reporting_rate` hi90);
  `underreporting_factor` hi90 2.99 = 1/0.335 (`reporting_rate` lo90).
- Ordering `lo90 ≤ lo80 ≤ … ≤ lo10 ≤ median ≤ hi10 ≤ … ≤ hi90` on all six rows.
- Exactly **6 rows**; header matches the contract exactly; no `horizon` or `days_from_anchor`
  column; `country` = DRC on every row; `anchor_date` = 2026-11-07 matches the series-derived
  anchor; rates to 3 dp and factor to 2 dp.
- Case/death difference justified in §6 and consistent in sign (`rho_C` < `rho_D`).
- Every CSV value is a posterior quantile produced by
  `reasoning/code/2026-11-10_underreporting-full_model.py`; no forecast value is typed into any
  script.
- Every current-outbreak figure traces to an in-repo file (`DRC_numerical_data_daily.csv` for
  all counts; the summary JSONs for the window indicators), and every web input is cited in §3
  with a URL and a date, all published at or before 2026-11-10T00:00Z.
