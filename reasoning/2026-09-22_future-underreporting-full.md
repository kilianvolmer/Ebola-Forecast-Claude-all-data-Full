# Reporting-delay / backfill nowcast — most recent reporting week
## 2026 Bundibugyo virus disease outbreak (DR Congo; Uganda conditional)

**forecast_date** 2026-09-22 (Tuesday)
**current_week_ending** 2026-09-20 (Sunday) — ISO week **2026-W38**, Mon 2026-09-14 → Sun 2026-09-20
**anchor_date** DRC **2026-09-19**; Uganda **2026-07-28**
**Output** `forecasts/future_underreporting/2026-09-22_full.csv` (36 rows = 2 countries × 2 metrics × 9)

> **What this is.** For the cohort of cases (and deaths) whose *occurrence* falls in week 38, this
> note estimates the fraction **not** in that week's own report (`unreported_this_week`, horizon 0),
> the **incremental** fraction that arrives as **late reports** in each of the following four weeks
> (`late_report_fraction`, +1..+4), and the **cumulative** fraction still missing at the end of each
> of those weeks (`still_unreported_fraction`). All fractions are of the week's **TRUE** occurrences.
>
> **What this is not.** It is not a four-week count forecast, and it is not the permanent
> undercount. The permanent undercount is estimated separately in
> `forecasts/underreporting/2026-09-15_full.csv`; it enters here only as the ceiling `alpha` on what
> can ever be reported. `still_unreported_fraction` at **+4** is the **bridge** between the two:
> it is (permanent undercount) + (the slice of recoverable delay still in flight after four weeks).

---

## 1. Sources

### 1.1 In-repo outbreak figures (all outbreak numbers below trace to these)

| File | Content used | Coverage |
|---|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | national cumulative confirmed cases / deaths by INSP SitRep **data day** | 2026-05-14 → **2026-09-18** (7,614 / 3,676) |
| `data/processed/DRC_numerical_data_daily_metadata.json` | provenance of the daily series; INSP fallback for 2026-09-18 = SitRep **N°127**, `https://insp.cd/sitrep-n127-mvebdb-18-09-2026/`; GitHub mirror `INRB-UMIE/BDBV2026-Data` latest 2026-09-16; 49 recorded GitHub-vs-parser conflicts | — |
| `data/spread-summaries/spread_summary.json` | per-SitRep daily new confirmations, community post-mortem deaths, intra-CTE deaths, provincial split; **SitRep N°128, reporting day 2026-09-19: 7,672 cumulative cases / 3,699 deaths**; country records (DRC `active`, Uganda `ended`, France `ended`, Germany medevac) | INSP to **2026-09-19** |
| `data/context-summaries/context_summary.json` | 32 `surveillance_data_quality` records incl. laboratory backlog/capacity, reporting-completeness statements, contact-tracing denominators, post-mortem swab coverage, WHO onset→death interval | INSP to **2026-09-19**, AfroWHO to 2026-09-13, AfricaCDC to 2026-09-13 |
| `data/npi-summaries/npi_summary.json`, `data/pharma-summaries/pharma_summary.json` | screened for backlog / turnaround / retrospective language (no additional current-week delay signal) | to 2026-09-19 |
| `data/web_research/flexible_summary.json` | ECDC CDTR **week 38 (12–18 Sep 2026)**; Uganda end-of-outbreak dates (MoH 2026-07-28; WHO 2026-08-25 after 42 days); PLOS GPH detection-cascade paper | to 2026-09-18 |
| `data/web_research/{acceptance,effectiveness,other_findings}_summary.json`, `screened_sources.json` | screened; no current-week reporting-delay signal beyond the above | — |
| `data/processed/uganda/numerical_data_uganda_cases.csv`, `..._numerical_values.csv`, `..._metadata.json` | Uganda case series **frozen at 2026-07-28**, cumulative 20 cases / 2 deaths, `dashboard_updated_relative: "Updated 56 days ago"` | to **2026-07-28** |
| `data/raw/bdbv2026_mobility_data/` + `data/processed/README_bdbv2026_mobility_data.md` | mobility mirror `checked_at` **2026-07-27**; OSRM static, IOM DTM weekly to 2025-12-22, Flowminder monthly to 2026-04, short-trip snapshots to 2026-06-08 | — |
| `forecasts/underreporting/2026-09-15_full.csv` | **alpha** = permanent ascertainment (DRC anchor 2026-09-12, Uganda anchor 2026-09-06) | — |
| `reasoning/2026-09-15_future-underreporting-full.md` + `_frame.json` + `_diagnostics.json` | prior cycle, used as a **prior and as an ex-post test**, not copied | — |

**Mobility note.** The mobility mirror carries **no current-week reporting signal**: its most recent
component (Flowminder April-2026 relocations, HDX resources updated 2026-07-01) predates the cohort
week by more than two months and the manifest has been unchanged since `checked_at` 2026-07-27. Its
only bearing on this note is structural — the corridors it maps (Ituri artisanal-mining zones, the
seven DRC→Uganda points of entry with 448–1,308 mean daily passengers) are exactly the
insecure/mobile areas where INSP reports the weakest upward data flow, which is the qualitative
argument for keeping a fat right tail on the delay distribution rather than a quantitative input.

### 1.2 Method sources (web; used for *how* to nowcast, not for outbreak figures)

- **McGough SF, Johansson MA, Lipsitch M, Menzies NA.** *Nowcasting by Bayesian Smoothing: a
  flexible, generalizable model for real-time epidemic tracking.* PLOS Comput Biol
  2020;16(4):e1007735. <https://doi.org/10.1371/journal.pcbi.1007735> (accessed 2026-09-22).
  Source of the decomposition **occurrence intensity × delay PMF with a Dirichlet prior on the
  delay probabilities over a moving window**. Its case studies bracket the plausible range of
  delay-0 completeness: ~4% for dengue in Puerto Rico, >80% for US ILI — the DRC case series sits
  near the dengue end (≈11% conditional delay-0, §5).
- **Höhle M, an der Heiden M.** *Bayesian nowcasting during the STEC O104:H4 outbreak in Germany,
  2011.* Biometrics 2014;70(4):993–1002. <https://doi.org/10.1111/biom.12194> (accessed 2026-09-22).
  Right-truncation of the reporting-delay distribution handled conjugately via the generalized
  Dirichlet — the formal justification for treating `p_k` as a truncated delay CDF rather than as an
  empirical completion ratio.
- **van de Kassteele J, Eilers PHC, Wallinga J.** *Nowcasting the number of new symptomatic cases
  during infectious disease outbreaks using constrained P-spline smoothing.* Epidemiology
  2019;30(5):737–745. <https://doi.org/10.1097/EDE.0000000000001050> (accessed 2026-09-22).
  Source of the **unimodal-in-delay** and **near-zero at a maximum delay** shape constraints, which
  the lognormal mixture components satisfy by construction.
- **Tariq A, Yan P, Bleichrodt A, Chowell G.** *Nowcast-It: a practical toolbox for real-time
  adjustment of reporting delays in epidemic surveillance.* Viruses 2025;17(12):1598.
  <https://doi.org/10.3390/v17121598> (preprint <https://doi.org/10.1101/2025.08.19.25333998>,
  accessed 2026-09-22). Reverse-time-hazard estimator for right-truncated delays, demonstrated on
  **DRC Ebola WHO situation reports** — i.e. on exactly this data shape.
- **Tariq A, Roosa K, Mizumoto K, Chowell G.** *Assessing reporting delays and the effective
  reproduction number: the Ebola epidemic in DRC, May 2018–January 2019.* Epidemics 2019;26:128–133.
  <https://doi.org/10.1016/j.epidem.2019.01.003> (abstract via Europe PMC, accessed 2026-09-22).
  The **EVD-specific, DRC-specific delay anchor**: mean onset→report delay fell 81.1%, from
  **17.4 weeks (95% CI 13–24.1)** in May 2018 to **3.3 weeks (95% CI 2.7–4.2 ≈ 23 days)** by
  September 2018 as surveillance matured. Used as an **upper** anchor (§4.3).
- **Park SW, Akhmetzhanov AR, Charniga K, et al.** *Estimating epidemiological delay distributions
  for infectious diseases* / *Best practices for estimating and reporting epidemiological delay
  distributions.* <https://doi.org/10.1101/2024.01.12.24301247>, arXiv:2405.08841 (accessed
  2026-09-22). Source of the **+0.5-day double-interval-censoring continuity correction** and of the
  rule that a growth tilt is applied to the occurrence-day weights only, never jointly with the
  truncation correction.

**No remembered or invented delay distribution is used.** Every delay parameter in §4 is either
computed from an in-repo file or pinned to one of the citations above.

### 1.3 Scripts (this vintage)

| Path | Role |
|---|---|
| `reasoning/2026-09-22_future-underreporting-full_frame.json` | every parameter, with its in-repo or literature justification |
| `reasoning/2026-09-22_future-underreporting-full_model.py` | 400,000-draw Monte-Carlo nowcast; writes the CSV and the diagnostics |
| `reasoning/2026-09-22_future-underreporting-full_diagnostics.json` | `p_k`, implied conditional weekly delay PMF, marginal delay summaries |
| `reasoning/2026-09-22_future-underreporting-full_implied_counts.py` / `.json` | implied late case/death counts (context only) |
| `reasoning/2026-09-22_future-underreporting-full_check.py` | self-check (header, 18 rows/country, coherence, ordering, [0,1]) |

---

## 2. Frame

### 2.1 Countries

- **DRC — included, active transmission.** INSP SitRep N°128 (reporting day 2026-09-19):
  **63 of 167 health zones (37.7%)** across **seven provinces** (Ituri 28/36, North Kivu 16/34,
  Haut-Uélé 7/13, Tshopo 7/23, Bas-Uélé 3/11, South Kivu 1/34, Sud Ubangi 1/16); Dungu (Haut-Uélé)
  newly affected on 18 Sep. `spread_summary.json` country record: status `active`, last confirmed
  case 2026-09-19.
- **Uganda — included as a *conditional* profile, but there is NO active transmission.**
  `spread_summary.json` country record: status `ended`, last confirmed case **2026-06-21**; MoH
  declared the outbreak over **2026-07-28**; WHO declared the end **2026-08-25** after 42 days
  (ECDC CDTR week 35, in `flexible_summary.json`). The national dashboard has been frozen for
  56 days. The Uganda rows therefore answer a **conditional** question — *if* an occurrence took
  place in Uganda in week 38 (re-introduction, or an undetected chain), how completely would it be
  reported — and the **expected true week-38 cohort is 0**, so the implied counts in §6 are
  deliberately given for DRC only.
- **Excluded, and noted:** **France** (single imported case, notified 2026-06-24, status `ended`)
  and **Germany** (single medevac of a humanitarian logistics worker; no onset or confirmation date;
  absent from WHO's country summary table). Both are imported/medevac only with no local
  transmission, so neither is an "affected country" for this exercise.

### 2.2 Week, anchor and cut convention

The **most recent reporting week** is the one that had ended by `forecast_date` 2026-09-22:
**ISO week 38, Mon 2026-09-14 → Sun 2026-09-20**, so `current_week_ending = 2026-09-20`.

INSP publishes the SitRep for data day *D* on *D+1* (`spread_summary.json`: "situation report N°082
for the reporting day of 4 August 2026 (published 5 August 2026)"). The last SitRep **published
within** week 38 is therefore the one for data day **Saturday 2026-09-19** — SitRep **N°128** — and

```
cut_k = 5 + 7k   days after Monday 2026-09-14
cut_0 = 5  ->  data day Sat 2026-09-19, published Sun 2026-09-20 = current_week_ending
cut_1 = 12 ->  data day Sat 2026-09-26, published Sun 2026-09-27
cut_2 = 19 ->  data day Sat 2026-10-03, published Sun 2026-10-04
cut_3 = 26 ->  data day Sat 2026-10-10, published Sun 2026-10-11
cut_4 = 33 ->  data day Sat 2026-10-17, published Sun 2026-10-18
```

so `p_k` is exactly "everything published up to and including `horizon_week_ending`".

**`anchor_date` = 2026-09-19 for DRC.** Two in-repo sources cover the cohort week and they agree on
the matching date: `DRC_numerical_data_daily.csv` ends at **2026-09-18** with **7,614 / 3,676**, and
`spread_summary.json` quotes SitRep **N°127 for 18 September** at **7,614 / 3,676** — an exact
reconciliation — and then extends the series by one day with SitRep **N°128 for 19 September** at
**7,672 / 3,699**. Both are INSP (national MoH institute), so there is no aggregator-vs-authority
conflict to resolve; the narrative source is used only where it is strictly newer. Unlike the
2026-09-15 vintage, **the cut_0 data day is observed in this vintage** rather than projected.

**`anchor_date` = 2026-07-28 for Uganda**, the frozen dashboard as-of date
(`numerical_data_uganda_metadata.json`). Uganda's `alpha` nevertheless comes from a vintage anchored
at 2026-09-06, which already prices in the dormancy.

### 2.3 Horizons

| horizon | horizon_week_ending | meaning |
|---|---|---|
| 0 | 2026-09-20 | as reported in the cohort week itself |
| +1 | 2026-09-27 | late reports arriving in week 39 |
| +2 | 2026-10-04 | late reports arriving in week 40 |
| +3 | 2026-10-11 | late reports arriving in week 41 |
| +4 | 2026-10-18 | late reports arriving in week 42 |

---

## 3. Evidence on right-truncation of week 38

### 3.1 Week-38 daily reconstruction (SitReps N°123–N°128)

| data day | SitRep | cum cases | new cases | community PM deaths | intra-CTE deaths | new deaths |
|---|---|---|---|---|---|---|
| 2026-09-13 | 122 | 7,258 | — | — | — | — |
| 2026-09-14 | 123 | 7,345 | 87 | 26 | 9 | 35 |
| 2026-09-15 | 124 | 7,404 | 59 | 16 | 16 | 32 |
| 2026-09-16 | 125 | 7,475 | 71 | 18 | 10 | 28 |
| 2026-09-17 | 126 | 7,541 | 66 | 16 | 18 | 34 |
| 2026-09-18 | 127 | 7,614 | 73 | 25 | 12 | 37 |
| 2026-09-19 | 128 | 7,672 | 58 | 13 | 10 | 23 |
| **cut_0 total** | | | **414** | **114** | **75** | **189** |

Reconciliation: 414 = 7,672 − 7,258; 189 = 3,699 − 3,510; 114 + 75 = 189. Rows 09-14…09-18 match
`DRC_numerical_data_daily.csv` exactly.

### 3.2 Magnitude of truncation — how incomplete week 38 looks

Only **Sunday 2026-09-20** lies outside the cut_0 window. Over the five clean full weeks W33–W37 of
the daily series the Sunday share of the week was

- cases 0.11875, 0.12433, 0.11434, 0.13993, 0.10140 → **mean 0.11975**
- deaths 0.14441, 0.12583, 0.14444, 0.18478, 0.12324 → **mean 0.14454**

so the **7-day-equivalent announced volume** of week 38 is

```
cases  414 / (1 - 0.11975) = 470.3
deaths 189 / (1 - 0.14454) = 220.9
```

against W37 actuals of **572 / 284**: **−17.8%** and **−22.2%** (Mon–Sat like-for-like, 414 vs 514
and 189 vs 249: **−19.5%** and **−24.1%**).

*Ex-post calibration of this step.* The 2026-09-15 vintage projected W37 at 587.0 cases / 292.9
deaths from a 6-day total of 514 / 249; the realised week was **572 / 284**, i.e. **+2.6%** and
**+3.1%** over-projection. The Sunday-share completion is therefore accurate to a few percent.

### 3.3 Is the fall real incidence or contracting ascertainment?

Three in-repo signals say a material part of the −19.5% is **reporting contraction**, i.e. recoverable:

1. **Testing throughput fell while positivity rose.** `context_summary.json` (INSP): Ituri
   **211 samples analysed / 20.9% positivity on 13 Sep → 151 / 25.2% on 19 Sep** (throughput
   −28.4%, positivity +21% relative); North Kivu **164 / 7.3% → 116 / 12.1%** (throughput −29.3%,
   positivity +66% relative). A shrinking denominator with a rising positive fraction is the
   signature of a contracting ascertainment effort, not of a proportional fall in infections.
2. **INSP says so explicitly.** For **19 Sep** it attributes the drop in national contact follow-up
   from 87.8% to **79.9%** to "a fall in reporting completeness in several health zones"; the
   contact denominator itself swung 30,541 → 32,958 (+8%) in a day. Ituri's RCCE pillar reporting
   covered **13 of 28 health zones (46.4%)** on 19 Sep, and "weak upward reporting of data in
   several health zones" is listed among Ituri's challenges on 17, 18 **and** 19 Sep.
3. **Two provinces transmitted nothing in the cohort week.** Sud Ubangi's alert indicators are
   "not available" on 19 Sep; South Kivu transmitted no alert data on 18 Sep and has dropped out of
   the point-of-entry table.

### 3.4 No backlog dump inside the cohort week

Daily increments 2026-08-01 → 2026-09-19: cases mean 80.2, sd 15.2 (threshold mean+2sd = 110.6;
only 11 Aug = 117 and 14 Aug = 116 exceed it); deaths mean 41.5, sd 9.5 (threshold 60.5; only
11 Aug = 67). **Week 38's largest daily increments are 87 cases and 37 deaths — far below threshold.**
The last true reconciliation dump was **2026-07-22 (+369 cases in one day)**, eight weeks ago; WHO
itself attributed the following week's much smaller proportional rise to "the absence of the large
retrospective data reconciliation that had inflated the previous week's rise". So week 38 contains
**no backlog inflation** to net out, and its deficit is genuine truncation.

### 3.5 Delay *shape* evidence — fast catch-up, not a multi-week queue

- **No laboratory queue.** WHO for **13 Sep 2026**: **26 active laboratories** (10 open RT-PCR,
  16 RadiOne near-point-of-care), combined capacity **>4,700 samples/day**, against demand of
  roughly **400–500 specimens/day** (WHO for 23 Aug: 3,435 specimens tested in 15–21 Aug). Capacity
  exceeds demand by an order of magnitude, so catch-up is a 1–2-week field/lab reconciliation, not
  a queue drain. This is the argument for **front-loading** the harmonisation delivery `H`.
- **…but the residual drag is field-side and persistent.** WHO still lists "improved turnaround-time
  data capture, specimen management and partner reporting" as an unresolved priority (13 Sep);
  Haut-Uélé's contact follow-up was the weakest of all reporting provinces at 73.6% on 19 Sep; the
  Tshopo 20th/26th confirmed cases remain in "absolute resistance" on 16–19 Sep with five
  resistances notified and only two broken; a body intercepted at Haut-Uélé's PK10 point of control
  on 17 Sep was forcibly recovered by the family before swabbing. This is the argument for keeping
  a fat 3–4-week-and-beyond tail.
- **Onset-curve truncation is acknowledged by the publishers themselves.** WHO shades the most
  recent epidemiological week of its symptom-onset curve as incomplete because of reporting delays
  (e.g. reports of 5 July and 2 August 2026); INSP repeats that its epidemic curve "must be
  interpreted with caution because of notification delays and the progressive consolidation of the
  data". Both statements are about the *occurrence*-date curve, which is the object of this note —
  the report-date cumulative used in §3.1 never revises backwards, which is why a reporting triangle
  cannot be formed (§4.1).
- **Report-date vs occurrence-date gap.** WHO (2026-08-02) reports a **median interval of 8 days
  from symptom onset to death**, with almost half of deaths in the first week of illness, and that
  >55% of confirmed deaths occur outside treatment facilities — so a large share of *case*
  confirmations are post-mortem and inherit onset→death plus the burial/swab/lab chain.

### 3.6 Composition shift inside the cohort week (drives the case/death split)

| quantity | W36 | W37 | W38 (cut_0) |
|---|---|---|---|
| community post-mortem deaths / all announced deaths | 207/276 = **75.0%** | 193/284 = **68.0%** | 114/189 = **60.3%** |
| intra-CTE deaths / all announced deaths | 69/276 = **25.0%** | 91/284 = **32.0%** | 75/189 = **39.7%** |
| community PM deaths / new confirmations (= deceased-at-confirmation share) | — | 193/572 = **33.7%** | 114/414 = **27.5%** |

The W36 and W37 columns are WHO's own weekly figures (community deaths 207 → 193, −6.8%;
treatment-facility deaths 69 → 91, +31.9%; community share 75.0% → 68.0%) and they **reconcile
exactly** with the daily INSP series summed over the same weeks — an independent check that the
daily reconstruction is sound.

Direction of travel: **more deaths now occur in treatment centres**, where they are announced within
a day, and **fewer case confirmations are post-mortem**, which shortens the case-confirmation delay
slightly. Against that, **post-mortem swab coverage slipped inside the cohort week** — Ituri swabbed
69/80 bodies (86.3%) on 18 Sep and 67/79 (84.8%, **12 bodies unswabbed**) on 19 Sep, against 61/66
(92.4%) on 15 Sep, and completed only 81 of 97 burials (82.0%) on 19 Sep against 88.0% on 15 Sep.

---

## 4. Model

### 4.1 Why an analytic single-week nowcast rather than a fitted triangle

NobBS, the chain ladder and the reverse-time-hazard estimator all require the reporting triangle
`n_{t,d}` = occurrences of week *t* first reported at delay *d*. **This outbreak does not publish
one.** The INSP report-date cumulative only ever moves forward and no past data day is revised in
place (the daily series is monotone non-decreasing throughout), and the occurrence-date epidemic
curve is published only as a shaded figure, never as a per-vintage table. Realised backfill of an
occurrence week therefore cannot be read off the repository. The decomposition those methods
formalise is applied instead **analytically** to the single week-38 cohort, with every ingredient
pinned to §3 or to §1.2.

### 4.2 Estimator

For each country × metric, and for each of 400,000 draws,

```
p_k = alpha * [ (1 - q) * E_u[ F_routine(cut_k - u + 0.5) ]  +  q * H_k ]

unreported_this_week    = 1 - p_0
late_report_fraction_+k = p_k - p_{k-1}
still_unreported_+k     = 1 - p_k
```

- **`alpha`** — fraction of true occurrences **ever** reported (permanent ascertainment),
  **imported unchanged** from `forecasts/underreporting/2026-09-15_full.csv` and **not re-estimated
  here**: DRC cases 0.420 (90% 0.316–0.550), DRC deaths 0.631 (0.523–0.743), Uganda cases 0.877
  (0.727–0.957), Uganda deaths 0.657 (0.467–0.798). Drawn as a Beta matched to that median and 90%
  interval, with the concentration divided by **1.12** — a 1.06 standing allowance for applying a
  cumulative-outbreak ascertainment level to one recent week's cohort, widened because that
  vintage's DRC anchor (2026-09-12) is exactly one week behind this note's (2026-09-19).
- **`q`** — share of ever-reported occurrences that reach the national total only through DHIS2
  cleaning / harmonisation / provincial reconciliation rather than the routine daily channel.
  **Raised** from the 2026-09-15 vintage (cases 0.128 → **0.145**, deaths 0.152 → **0.165**;
  Beta concentrations 33 and 31) on the §3.3 evidence: INSP explicitly flags falling reporting
  completeness in several health zones *inside the cohort week*, and two provinces transmitted no
  alert data — what is not transmitted now returns through harmonisation later, and later than the
  routine channel would deliver it.
- **`H_k`** — cumulative harmonisation delivery, Dirichlet weekly shares
  **[0.24, 0.27, 0.18, 0.11, 0.20]** over (+1, +2, +3, +4, >+4), concentration 13. Slightly
  front-loaded relative to the prior vintage because there is no laboratory queue to drain (§3.5),
  but with a fifth of the batch mass still beyond +4 for the insecure and non-transmitting zones.
- **`u`** — occurrence-day offset inside the cohort week (0 = Mon 09-14 … 6 = Sun 09-20), weighted
  by `exp(r·u)` with `r ~ N(−0.008, 0.018)` per day: centred on a mild **decline** (≈ −5.5%/week,
  between WHO's 21-day −6.1% cases / −14.7% deaths and the announced −19.5%, of which part is the
  §3.3 contraction), with an sd that comfortably spans renewed growth. The **+0.5 day** is the
  double-interval-censoring continuity correction; per Park/Charniga et al. the growth tilt is
  applied to the occurrence-day weights only, never jointly with the truncation correction.

### 4.3 Routine delay distributions `F_routine`

Lognormal mixtures whose components are the ascertainment channels **actually observed in week 38**;
each component is unimodal in delay and effectively zero at a maximum delay, per van de Kassteele
et al.

**DRC cases** — occurrence = symptom onset; event = appearance in the national confirmed total.

| component | weight | median | log-sd jitter | clip (d) | shape s | justification |
|---|---|---|---|---|---|---|
| living at confirmation | 0.725 | 6.9 d | 0.25 | [4, 12] | U(0.55, 1.00) | onset → care-seeking → sample → lab → national aggregation. Trimmed below the prior vintage's 7.0 d because the network is 26 labs with >4,700/day of capacity against ~400–500/day of demand; held back from anything faster by INSP's "weak upward reporting of data in several health zones" (17–19 Sep) and the Tshopo refusals. |
| deceased at confirmation (post-mortem swab) | **0.275** (Beta, conc 24) | 10.6 d | 0.25 | [6.5, 20] | U(0.65, 1.30) | **114 of 414** week-38 confirmations (§3.6); onset → death (WHO median **8 d**) + burial alert + swab + lab + report; heavy tail for the 12 unswabbed bodies of 19 Sep, the peripheral provinces and Sud Ubangi, whose index case had left South Kivu on 2026-07-10 and was confirmed post-mortem only on 2026-09-10. |

**DRC deaths** — occurrence = date of death.

| component | weight | median | clip (d) | shape s | justification |
|---|---|---|---|---|---|
| fast — intra-CTE death of an already-confirmed patient | **0.30** (Beta, conc 18) | 1.6 d | [0.7, 4] | U(0.45, 0.85) | observed intra-CTE share of announced deaths **75/189 = 39.7%** (W37 32.0%, W36 25.0% — a rising trend, §3.6). Set **below** the observed share because many intra-CTE deaths are of patients only just confirmed and so inherit the case-confirmation delay. |
| medium — community death → SDB alert → swab → lab → report | remainder (≈0.50) | 4.2 d | [2, 8.5] | U(0.65, 1.10) | burial pillars clear alerts within the day, but Ituri completed only 81/97 burials (82.0%) on 19 Sep against 88.0% on 15 Sep — hence 4.0 → 4.2 d. |
| slow — never alerted at the time; surfaced by later community-death investigation, record review, re-sampling | **0.20** (Beta, conc 16) | 16 d | [8, 32] | U(0.80, 1.35) | 0.19 → 0.20 on the swab-coverage slip (92.4% on 15 Sep → 84.8% on 19 Sep, 12 bodies unswabbed) and the PK10 body forcibly recovered before swabbing on 17 Sep (0% of Haut-Uélé's intercepted bodies swabbed that day). |

**Uganda** — single lognormal, cases median 6.0 d (clip [2, 16], s ∈ U(0.55, 1.00)), deaths median
7.5 d (clip [2.5, 20], s ∈ U(0.60, 1.05)); `q` = 0.06 (conc 32) with H = [0.45, 0.30, 0.13, 0.07,
0.05]. Because the outbreak is closed and the dashboard has been frozen 56 days, the **publication
channel is itself the dominant uncertainty**, so `cut_0` is drawn from a mixture rather than fixed:
0.33 → 6 (a re-introduction after a formal end-of-outbreak declaration is announced nationally the
same day), 0.50 → U{1..5} (it reaches the record only through a lagged bulletin), 0.17 → 0 (nothing
is published inside the cohort week at all).

**Resulting marginal routine delays** (`_diagnostics.json`):

| series | median | mean | F(2 d) | F(7 d) | F(14 d) | F(21 d) | F(28 d) |
|---|---|---|---|---|---|---|---|
| DRC cases | 7.75 d | **11.92 d** | 0.061 | 0.460 | 0.756 | 0.871 | 0.923 |
| DRC deaths | 3.75 d | **9.26 d** | 0.297 | 0.697 | 0.843 | 0.900 | 0.929 |
| Uganda cases | 6.25 d | 8.59 d | 0.089 | 0.576 | 0.853 | 0.937 | 0.968 |
| Uganda deaths | 7.50 d | 11.09 d | 0.064 | 0.468 | 0.769 | 0.885 | 0.936 |

*Consistency with the literature anchor.* Tariq et al. (2019) put the **mature-phase** mean
onset→report delay for DRC EVD at **3.3 weeks ≈ 23 days** (September 2018), down from 17.4 weeks at
outbreak onset. The central estimate here (11.9 days for cases) sits **well below** that, which is
the intended direction: the 2026 response publishes a **daily** national SitRep and runs 26
laboratories at >4,700 samples/day, where North Kivu 2018 had weekly WHO SitReps and a handful of
laboratories. The lognormal tails are deliberately wide enough that draws with a ~23-day mean remain
inside the posterior, which is a large part of why the 90% band on `still_unreported_+4` is ~0.23
wide for DRC cases.

---

## 5. Results — the delay PMF and how it maps to the reported quantities

### 5.1 Cumulative reported fraction of the week-38 cohort, `p_k` (medians)

| series | p_0 | p_+1 | p_+2 | p_+3 | p_+4 | alpha (ceiling) |
|---|---|---|---|---|---|---|
| DRC cases | 0.046 | 0.222 | 0.318 | 0.361 | 0.383 | 0.419 |
| DRC deaths | 0.172 | 0.425 | 0.510 | 0.553 | 0.578 | 0.633 |
| Uganda cases | 0.074 | 0.524 | 0.755 | 0.831 | 0.861 | 0.891 |
| Uganda deaths | 0.040 | 0.321 | 0.509 | 0.586 | 0.621 | 0.663 |

### 5.2 Implied **conditional** weekly delay PMF (among occurrences that will *ever* be reported)

This is the delay PMF proper — `p_k / alpha` differenced. It is the quantity comparable with the
NobBS/Höhle literature.

| series | lag 0 | +1 | +2 | +3 | +4 | >+4 |
|---|---|---|---|---|---|---|
| **DRC cases** | **0.110** | 0.422 | 0.228 | 0.103 | 0.052 | 0.087 |
| **DRC deaths** | **0.272** | 0.401 | 0.134 | 0.068 | 0.039 | 0.087 |
| Uganda cases | 0.084 | 0.504 | 0.259 | 0.086 | 0.034 | 0.034 |
| Uganda deaths | 0.060 | 0.424 | 0.284 | 0.116 | 0.052 | 0.064 |

Read: of the DRC week-38 cases that will ever be confirmed, only **11%** appear in that week's own
reports, **42%** arrive in the first following week, and **~9%** take longer than four weeks. Deaths
report on time **2.5× more often** (27%) because intra-CTE deaths of already-confirmed patients
enter the next day's table — but their long tail is just as fat (8.7% beyond +4), because
retrospective death *attribution* (community deaths never alerted, harmonisation of provincial death
registers, the Ituri "to be allocated" block) is intrinsically slower than case confirmation.
Lag-0 completeness of 0.11 for DRC cases sits near the low (dengue, ~4%) end of NobBS's two case
studies rather than the high (US ILI, >80%) end — appropriate for a report-date system whose
occurrence-to-publication median is ~8 days against a 6-day observation window.

### 5.3 Deliverable fractions (medians, of the week's TRUE occurrences)

| country | metric | `unreported_this_week` (h 0) | late +1 | late +2 | late +3 | late +4 | `still` +1 | +2 | +3 | **+4** |
|---|---|---|---|---|---|---|---|---|---|---|
| DRC | cases | **0.954** | 0.176 | 0.096 | 0.043 | 0.022 | 0.778 | 0.682 | 0.639 | **0.617** |
| DRC | deaths | **0.828** | 0.253 | 0.085 | 0.043 | 0.025 | 0.575 | 0.490 | 0.447 | **0.422** |
| Uganda | cases | **0.926** | 0.450 | 0.231 | 0.076 | 0.030 | 0.476 | 0.245 | 0.169 | **0.139** |
| Uganda | deaths | **0.960** | 0.281 | 0.188 | 0.077 | 0.035 | 0.679 | 0.491 | 0.414 | **0.379** |

90% intervals on the headline: DRC cases **0.917–0.979**, DRC deaths **0.758–0.886**,
Uganda cases **0.713–0.995**, Uganda deaths **0.826–0.995** (full 50% and 90% bands in the CSV).

Coherence holds by construction: e.g. DRC cases
0.176 + 0.096 + 0.043 + 0.022 + 0.617 = **0.954**; DRC deaths
0.253 + 0.085 + 0.043 + 0.025 + 0.422 = **0.828**.

### 5.4 The bridge to permanent underreporting — read `still_+4` carefully

(`1 − alpha` here uses the source vintage's medians 0.420 / 0.631 / 0.877 / 0.657; the drawn-alpha
medians of §5.1 differ by ≤0.002, which is why the residual column is quoted to 3 dp only.)

| country | metric | `still_+4` | permanent undercount `1 − alpha` (separate estimate) | residual **recoverable** delay beyond +4 |
|---|---|---|---|---|
| DRC | cases | 0.617 | 0.580 | **0.037** |
| DRC | deaths | 0.422 | 0.369 | **0.053** |
| Uganda | cases | 0.139 | 0.123 | 0.016 |
| Uganda | deaths | 0.379 | 0.343 | 0.036 |

So of the 0.617 of DRC week-38 cases still missing at +4, **0.580 is the separately-estimated
permanent undercount** and only **0.037** is delay still in flight. Four weeks recovers
0.954 − 0.617 = **0.337 of the true cohort**, which is **90%** of everything that delay will ever
return (0.337 / (0.337 + 0.037)). For deaths, four weeks recovers 0.406 of 0.459, or **88%**.
**Do not add `still_+4` to a permanent-undercount estimate** — it already contains it.

### 5.5 Sensitivity to the cut convention

If INSP's publication lag were D+2 rather than D+1 (so `cut_0` = 6, one more day of the cohort week
observed), `unreported_this_week` would be **0.933** for DRC cases and **0.778** for DRC deaths
instead of 0.954 and 0.828 — i.e. about 2 and 5 percentage points. This is the single largest
convention-level lever on the headline and is why §2.2 pins the D+1 lag to an explicit in-repo
quotation.

---

## 6. Implied late counts for DRC (context only — the deliverable is fractions)

Using the 7-day-equivalent announced volume of §3.2 and `alpha` (script:
`reasoning/2026-09-22_future-underreporting-full_implied_counts.py`):

| | cases | deaths |
|---|---|---|
| announced in the cut_0 window (observed) | 414 | 189 |
| 7-day-equivalent announced volume | 470.3 | 220.9 |
| implied **true** week-38 cohort (stationary) | **1,120** | **350** |
| …decline-adjusted sensitivity (×0.91) | 1,019 | 319 |
| of the cohort, reported **on time** | 52 | 60 |
| late at +1 / +2 / +3 / +4 | 197 / 108 / 48 / 25 | 89 / 30 / 15 / 9 |
| **recoverable over +1..+4** | **377** | **142** |
| still missing at +4 | 691 | 148 |
| …of which permanent undercount | 650 | 129 |
| …of which delay still in flight | 41 | 19 |

**Internal consistency.** Under stationarity the announcements observed in a week must equal the sum
over onset-weeks of each cohort's delay-slice: 52 + 197 + 108 + 48 + 25 + 41 = **470.3**, which is
exactly the 7-day-equivalent announced volume. The decomposition therefore reproduces the observed
weekly announcement volume without being fitted to it.

**Caveat on the true-cohort figure.** The stationary conversion (7-day-equivalent announced ÷ alpha)
over-states the cohort when incidence is declining, because this week's announcements reflect an
earlier, larger cohort ~1.7 weeks back. At the frame's −5.5%/week the deflator is ≈0.91, giving
~1,019 cases and ~319 deaths. The **fractions** in the CSV are unaffected — only these context
counts are.

---

## 7. Main uncertainties

1. **`alpha` is imported and one week stale** (vintage anchor 2026-09-12 vs this note's 2026-09-19).
   It dominates the DRC headline: with `alpha_cases` = 0.420, `unreported_this_week` cannot fall
   below 0.58 whatever the delay is. The 1.12 concentration divisor widens for this, but a materially
   different permanent-undercount estimate would move the headline nearly one-for-one.
2. **No observable reporting triangle.** The delay PMF is *constructed* from the observed
   ascertainment channels (§4.3), not *fitted* to realised backfill, because the repository contains
   no per-vintage occurrence-date table. It cannot be validated against realised completion; only
   the Sunday-completion step has an ex-post test (§3.2, +2.6%/+3.1%).
3. **Truncation vs true decline is genuinely confounded.** Week 38's announced volume is 17.8%
   (cases) / 22.2% (deaths) below week 37. §3.3 argues part of that is contracting ascertainment —
   falling sample throughput with rising positivity, an explicit INSP statement of falling reporting
   completeness, two silent provinces. If instead the decline is largely real, this note slightly
   over-states the recoverable backfill; if the contraction is deeper than assumed, it under-states
   it. This uncertainty is carried through `q` and the growth tilt, not resolved.
4. **Testing scale-up cuts both ways.** A 26-laboratory network with ten times the needed capacity
   accelerates catch-up (front-loading `H`), but active case-finding and re-sampling also *surface
   older occurrences*, which lengthens the apparent delay of the cohorts it reaches back into. The
   net effect on a single recent week is modest but signed ambiguously.
5. **Death attribution is structurally slower than case confirmation**, and its slow component is
   the least observable. The Ituri block of confirmed treatment-centre deaths carried as "to be
   allocated" by health zone (130 on 18 Aug, 187 on 19 Aug, 206 on 20 Aug, 366 on 5 Sep, 408 on
   8 Sep) is a *within-total* allocation problem — those deaths are already in the national
   cumulative — so it does **not** inflate national backfill; but it is a direct indicator that
   provincial death registers lag, which is what `w_slow` = 0.20 and the >+4 mass of 0.087 price in.
6. **Uganda's rows are conditional and thinly evidenced.** The outbreak is over (last case
   2026-06-21; MoH 2026-07-28; WHO 2026-08-25) and the dashboard has been frozen 56 days, so the
   expected true week-38 cohort is 0 and the dominant uncertainty is the *publication channel*, not
   the epidemiology — hence the very wide 90% band on the headline (0.713–0.995 for cases). These
   numbers should be read as a re-introduction-detection profile, never as an estimate of missing
   Ugandan cases.
7. **Convention risk.** The D+1 publication lag (§2.2, §5.5) and the ISO-week definition of the
   cohort are both pinned to in-repo statements, but a different convention would move the headline
   by 2–5 points.

---

## 8. Self-check

`python3 reasoning/2026-09-22_future-underreporting-full_check.py` → **PASSED**.

- header exactly `forecast_date,anchor_date,current_week_ending,country,metric,quantity,horizon,horizon_week_ending,median,lo50,hi50,lo90,hi90`
- 36 rows = **18 per country** (1 + 4 + 4 per metric × 2 metrics); `horizon` = 0 only for
  `unreported_this_week`, `+1..+4` otherwise; `horizon_week_ending` matches the horizon everywhere
- every fraction in [0, 1], to 3 dp, and strictly inside (0, 1) — no 0.000 / 1.000
- ordering `lo90 ≤ lo50 ≤ median ≤ hi50 ≤ hi90` on all 36 rows
- per (country, metric): `unreported_this_week ≈ Σ late_+k + still_+4` and
  `still_+k = unreported_this_week − Σ_{j≤k} late_+j` within 0.0015; `still` non-increasing in k
- every outbreak figure traces to `data/processed/DRC_numerical_data_daily.csv`,
  `data/spread-summaries/spread_summary.json`, `data/context-summaries/context_summary.json`,
  `data/web_research/flexible_summary.json`, `data/processed/uganda/*` or
  `forecasts/underreporting/2026-09-15_full.csv`; every method or literature parameter carries a DOI
  in §1.2.
