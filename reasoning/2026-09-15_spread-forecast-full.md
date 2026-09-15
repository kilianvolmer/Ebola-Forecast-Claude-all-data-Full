# Cross-border spillover forecast — BDBV 2026 — forecast_date 2026-09-15

**Output CSV:** `/home/user/Ebola-Forecast-Claude-all-data-Full/forecasts/spread/2026-09-15_full.csv`
**Model script:** `/home/user/Ebola-Forecast-Claude-all-data-Full/reasoning/2026-09-15_spread-forecast-full_model.py`
**Self-check script:** `/home/user/Ebola-Forecast-Claude-all-data-Full/reasoning/2026-09-15_spread-forecast-full_validate.py` (all checks pass)

- `forecast_date` = **2026-09-15** (run context, a Tuesday)
- `anchor_date` = **2026-09-12** — INSP situation report N°121, reporting day 12 Sep 2026:
  **7,200** cumulative confirmed cases, **3,475** confirmed deaths (CFR 48.3%), **62 of 167**
  health zones affected across **seven** provinces. §1
- `source_countries` = **DRC** — Uganda's outbreak was declared over on 28 July 2026 and WHO
  still records it as ended at data-as-of 6 Sep 2026. §2
- Neighbour set = **10 forecast targets** (§3); horizons `+1..+4` = **2026-09-20, 2026-09-27,
  2026-10-04, 2026-10-11** (Sundays; `days_from_anchor` **8 / 15 / 22 / 29**)
- 10 neighbours × 2 events × 4 horizons + 8 `ANY_NEIGHBOUR` rows = **88 rows**

This document forecasts **spillover risk to neighbours only**. It contains no forecast for the
DRC itself, and the DRC never appears as a `neighbour_country`.

---

## 0. Headline

| Neighbour | `imported_case` +1 / +2 / +3 / +4 | `local_transmission` +1 / +2 / +3 / +4 | +4 last run (09-08) |
|---|---|---|---|
| **Uganda** | 0.08 / 0.14 / 0.21 / **0.26** | 0.01 / 0.01 / 0.02 / 0.03 | 0.25 |
| **South Sudan** | 0.02 / 0.03 / 0.05 / **0.07** | 0.01 at every horizon | 0.06 |
| **Rwanda** | 0.02 / 0.03 / 0.04 / **0.05** | 0.01 at every horizon | 0.05 |
| **Kenya** | 0.01 / 0.02 / 0.02 / **0.03** | 0.01 at every horizon | 0.03 |
| **Republic of the Congo** | 0.01 / 0.01 / 0.01 / **0.02** | 0.01 at every horizon | 0.01 |
| **Central African Republic** | 0.01 / 0.01 / 0.01 / **0.02** | 0.01 at every horizon | 0.01 |
| **Burundi** | 0.01 / 0.01 / 0.01 / **0.01** | 0.01 at every horizon | 0.01 |
| **Tanzania** | 0.01 / 0.01 / 0.01 / **0.01** | 0.01 at every horizon | 0.01 |
| **Zambia** | 0.01 / 0.01 / 0.01 / **0.01** | 0.01 at every horizon | 0.01 |
| **Angola** | 0.01 / 0.01 / 0.01 / **0.01** | 0.01 at every horizon | 0.01 |
| **`ANY_NEIGHBOUR`** | 0.13 / 0.24 / 0.33 / **0.41** | 0.01 / 0.01 / 0.03 / 0.06 | 0.39 |

Two-decimal rounding compresses four neighbours onto 0.01. The **unrounded** four-week
`imported_case` values, which carry the model's actual ordering, are:

| Uganda | S. Sudan | Rwanda | Kenya | RoC | CAR | Burundi | Tanzania | Zambia | Angola |
|---|---|---|---|---|---|---|---|---|---|
| 0.2630 | 0.0653 | 0.0543 | 0.0297 | 0.0178 | 0.0158 | 0.0103 | 0.0101 | 0.0055 | 0.0050 |

**Two things moved this week, and the second is the more important.**

1. **The rebound is now a trend.** Weekly confirmed cases to the anchor are
   **569 → 527 → 563 → 596** (§1). The log-linear slope over those four weeks is **+0.0205/wk**,
   the first *positive* slope in this series since it was first fitted — where last week it was
   −0.0512/wk. `ANY_NEIGHBOUR` `imported_case` +4 has gone 0.58 (08-11) → 0.52 → 0.46 → 0.36 →
   0.39 → **0.41**.
2. **The outbreak crossed into a seventh province, ~1,900 km west of the epicentre, and onto
   the CAR/Republic-of-the-Congo river frontier.** On 10 September INSP confirmed a case in
   **Bulu health zone, Sud Ubangi** — a 23-year-old man who had left South Kivu on 10 July,
   **transited Kisangani** (a room of the REKAPI polyclinic in Kabondo, Tshopo, was decontaminated
   after his passage) and was confirmed post-mortem by swab in Bulu (§1, §5). Sud Ubangi's Zongo
   crossing faces **Bangui**; its Libenge crossing faces the **Republic of the Congo's Likouala**.
   This is realised long-range dissemination down the river axis, not a modelled one, and it is
   why RoC and CAR both leave 0.01 for the first time.

Pushing the other way, and why the moves are small: a **twelfth consecutive week with zero
detected importation into any neighbour**, which lengthens the calibration window and lowers the
base weekly hazard from 0.05067 to **0.04844**; and a genuine improvement in the DRC's exit
filter — **all eleven of Ituri's strategic points of entry and control were functional (100%) on
7, 9, 10, 11 and 12 September, against one of eleven (9.1%) on 5 September** (§6).

---

## 1. Anchor, horizons and the national trajectory

`data/processed/DRC_numerical_data_daily.csv` gives **2026-09-12 → 7,200 cumulative confirmed
cases / 3,475 confirmed deaths**, and 2026-09-12 is the last dated row carrying a confirmed-case
value. `data/processed/DRC_numerical_data_daily_metadata.json` records the series as the
INRB-UMIE GitHub mirror of the INSP sitrep files
(<https://raw.githubusercontent.com/INRB-UMIE/BDBV2026-Data/main/data/insp_sitrep/processed/>),
with the `insp_fallback` block pointing at **SitRep N°121 for 12 September 2026**
(<https://insp.cd/sitrep-n121-mvebdb-12-09-2026/>,
PDF <https://insp.cd/wp-content/uploads/2026/09/SitRep_MVEBDB_121_12_09_2026.pdf>), values
7,200 / 3,475. `data/spread-summaries/spread_summary.json` (DRC country record) quotes the same
report as **7,200 confirmed cases and 3,475 confirmed deaths (CFR 48.3%)**, 87 new confirmations
that day in Ituri (44), North Kivu (37), Haut-Uélé (3) and Tshopo (3). The two agree exactly;
asserted in the model script and re-checked independently in the self-check script.

*Data caveat, recorded and not used:* the same `insp_fallback` block reads
`national_cumulative_recovered_cases` as **"7"** for 2026-09-12, against 1,671 on 2026-09-10 in
the CSV itself — a grid-parse artefact. This forecast reads only confirmed cases and confirmed
deaths, so it is unaffected; the self-check asserts the artefact's presence so it cannot be
mistaken for a real collapse in recoveries.

**Weekly national confirmed cases** (7-day windows ending at the anchor, from the clean CSV):

| window | cases |
|---|---|
| 2026-08-16 … 08-22 | 569 |
| 2026-08-23 … 08-29 | 527 |
| 2026-08-30 … 09-05 | 563 |
| **2026-09-06 … 09-12** | **596** |

OLS log-linear slope over the four points is **+0.02052/wk** (ratio 1.0207), against −0.05124/wk
last run. Damped 50% (structural prior, retained — symmetrically, it now damps an *increase*),
`rho` = exp(0.5 × 0.02052) = **1.0103**. This is the first run in which forward exportation
pressure is modelled as rising rather than decaying, and WHO's assessment of 6 September is
consistent with it: risk of further spread **very high** within the country and **high** for
neighbouring countries sharing land borders, with the outbreak remaining a PHEIC
(`spread_summary.json`, DRC record).

**Independent reconciliation** (executed as assertions in the model script). The 21 daily
provincial splits for 2026-08-23 … 2026-09-12 sum to **1,686**, exactly equal to the national
cumulative delta 7,200 − 5,514. **There is no unattributed case this run** (last run had one).
Every province's running total additionally reproduces every cumulative figure INSP actually
published — Ituri 4,972 (N°107) and 5,615 (N°121); North Kivu 775 (N°104), 828 (N°107) and 1,269
(N°121); Haut-Uélé 245 (N°112) and 279 (N°121); Tshopo 28, Bas-Uélé 5, Sud Ubangi 1 (N°121).

One day needed reconstruction. **SitRep N°115 (reporting day 6 September) is not summarised** in
`spread_summary.json`. Its provincial split is recovered exactly from the cumulatives that *are*
quoted: Ituri 5,406 (N°116) − 41 (N°116's new cases) − 5,326 (N°114) = **39**; North Kivu 1,066 −
27 − 1,000 = **39**; Haut-Uélé 256 − 3 − 249 = **4**. 39 + 39 + 4 = 82 = the national delta
6,686 − 6,604 in the daily CSV. Asserted.

Province split over the window:

| province | window cases | share | last run's window (08-16…09-05) |
|---|---|---|---|
| Ituri | 1,008 | 59.8% | 68.3% |
| **North Kivu** | **555** | **32.9%** | 24.4% |
| Haut-Uélé | 106 | 6.3% | 6.7% |
| Tshopo | 13 | 0.8% | 0.5% |
| Bas-Uélé | 3 | 0.2% | 0.2% |
| **Sud Ubangi** | **1** | **0.1%** | — (new) |
| South Kivu | 0 | 0% | 0% |

**The centre of gravity is moving north-west and south.** North Kivu is now a third of the
outbreak (32.9%, from 24.4% and 19.8% in the two preceding runs) and took **54.9% of the day's
national cases on 11 September** — more than Ituri. WHO's external situation report 17 (data as
of 6 September) records North Kivu at its highest incidence since the outbreak began, +47.4%
between the two most recent 21-day periods, against Ituri −18.3%.

**Horizons.** Reporting week-ending is **Sunday**: WHO's weekly external situation reports carry
"data as of" 6 Sep (report 17), 30 Aug (16 — report 17 states it added 586 cases to report 16's
total, and 6,686 − 586 = 6,100 = the CSV row for 2026-08-30), 23 Aug (15), 16 Aug (14), 9 Aug
(13), 2 Aug (12) and 26 Jul (11) — all Sundays. The anchor, 12 September, is a **Saturday**, so
the four week-endings on/after `forecast_date` 2026-09-15 are **20, 27 September, 4 and 11
October**, i.e. **8, 15, 22 and 29 days from the anchor**. The model accumulates hazard day by
day over those windows rather than in whole weeks (§4), giving weeks-equivalent exposures of
1.150 / 2.168 / 3.196 / 4.235.

---

## 2. Source-country set: DRC only. Uganda is a forecast target

The task frame names DRC **and Uganda** as affected and instructs that the neighbour set be
adjusted if that set changes. On the in-repo evidence it has changed, and the change still holds
at this anchor:

| Evidence | In-repo location | Says |
|---|---|---|
| **WHO weekly external situation report 17, data as of 6 Sep 2026** | `spread_summary.json` (Uganda) | Uganda's outbreak status **ended**; no new confirmed case or death in the last seven days; totals unchanged at 20 confirmed cases / 2 confirmed deaths (+1 probable each) |
| Spread summary, Uganda country record | `spread_summary.json` | status **"ended"**, last confirmed case **2026-06-21** |
| Africa CDC executive brief No. 71, data of 27 July (published 28 July 2026) | `spread_summary.json`, `context_summary.json` #21 | Uganda's **Ministry of Health declared the outbreak over on 28 July 2026** |
| Uganda MoH dashboard series | `data/processed/uganda/numerical_data_uganda_cases.csv` | cumulative flat at **20** from 2026-06-21 to the dashboard as-of date 2026-07-28; 15 imported, 5 local |
| Spread summary, DRC country record | `spread_summary.json` | status **"active"**, last confirmed case **2026-09-12**, 62 of 167 health zones, seven provinces |

So **`source_countries` = DRC**, and **Uganda is forecast as a neighbour**: any further
laboratory-confirmed BDBV case there is a re-introduction, which is exactly the `imported_case`
event as defined. This is the seventh consecutive run on which the source set is DRC alone.

The published CSV is therefore a **superset** of the nine-country set named in the task frame:
it carries all nine, plus Uganda as a tenth target. Were Uganda instead treated as a source, its
eight rows would simply be dropped and `ANY_NEIGHBOUR` recomputed over the remaining nine —
which would take `imported_case` +4 from 0.41 to about **0.21**. That sensitivity is stated here
so the choice is transparent and reversible.

WHO is explicit that "ended" does not mean safe: report 17 continues to assess the risk of spread
to countries sharing land borders with the DRC as **high**, and report 15 noted that "the
continued high level of transmission in neighbouring eastern Democratic Republic of the Congo
means the risk of cross-border reintroduction remains" (`spread_summary.json`, Uganda record).

---

## 3. Neighbour set and exclusions

**Included (10).** The task's rule — the union of DRC's and Uganda's land-border neighbours,
minus the affected countries — with the affected set now `{DRC}` yields DRC's nine land
neighbours plus Kenya:

**Uganda, South Sudan, Rwanda, Kenya, Burundi, Central African Republic, Republic of the Congo,
Tanzania, Zambia, Angola.**

Uganda is in the set because it is no longer affected (§2). Kenya has no DRC land border and
enters only through the union with Uganda's neighbours; it is retained because (a) the task frame
names it, (b) it is the onward leg of the Northern Corridor from the outbreak zone through
Kampala to Nairobi/Mombasa — WHO Kenya's feature of 10 September 2026 puts **more than 3,000
people crossing at Busia daily** on that corridor (`flexible_summary.json` #205), (c) WHO
assessed Kenya's designated isolation units and finalised SOPs specifically "to strengthen
readiness for a potential importation event" (`context_summary.json` #159, 12 July 2026), and
(d) IOM places Kenya in its Priority 2 tier (#206). **Kenya's inclusion is a structural prior**;
its land channel is modelled solely as Uganda transit at 6% of Uganda's land term.

**Excluded.**

- **France** and **Germany** — both hold laboratory-confirmed BDBV records in
  `spread_summary.json` (France: an ALIMA intensive-care physician confirmed at Charles de Gaulle
  on 24 June 2026; Germany: a US humanitarian logistics worker medically evacuated to Frankfurt).
  Neither shares a land border with an affected country and both are isolated imported/medevac
  events, which the frame excludes. Neither generated a secondary case.
- **Ethiopia** — in IOM's Priority 2 tier (#206) and the medRxiv continental importation ranking
  (#39), but no land border with DRC or Uganda.
- **Italy (Viadana)** — the location `Viadana` in `spread_summary.json` is the **Bas-Uélé health
  zone**, not the Italian town; it is a DRC location, not a neighbour.

Static border geography was used **only** to enumerate this set. Every risk-relevant quantity
below is either evidence-based or explicitly labelled a structural prior.

---

## 4. Method

A **force-of-importation survival model with an effective-distance kernel**, applied per
neighbour per day and accumulated to each horizon:

```
lambda_j(t)      = kappa * alpha_j * [ (1-phi)*Lhat_j + phi*Hhat_j ] * rho^(t/7)
P_imported_j(+k) = 1 - exp( - sum_{t=1..D_k} lambda_j(t)/7 ),   D_k = 8, 15, 22, 29 days
```

**Land channel `L_j`** — an effective-distance kernel over the DRC's 519 health zones with
gateway-throughput catchment normalisation and a per-province exit-control multiplier:

```
L_j  = sum_z  chi_prov(z) * A_z * sum_{g in gates_j} s_g * exp(-T(z,g)/tau) / D_g
D_g  = sum over ALL 519 DRC health zones z' of exp(-T(z',g)/tau)
```

`T(z,g)` is OSRM road travel time in minutes
(`data/raw/bdbv2026_mobility_data/data/osrm/processed/osrm__travel_time__static.matrix.csv`,
519×519, `period: 2026-03`, `retrieved_on: 2026-03-17`); `tau` = 450 min; `A_z` is the
health-zone case count over the 21 days to the anchor (§5); `s_g` is mean daily passengers
through gateway `g` (§6); `D_g` is the gateway's travel-time-weighted catchment — the denominator
that stops a busy border post from being credited to every origin at once.

**Hub channel `H_j`** — long-range travel out of the affected region (regional trunk road, air,
river), a structural prior normalised to Uganda = 1.00 (§6). `phi` = 0.50 splits the Uganda
hazard evenly between the two channels.

**`alpha_j`** — a *relative* ascertainment multiplier, Uganda = 1.00 **by construction** (κ is
calibrated on Uganda, so α_Uganda must be 1 to avoid double counting), the rest placed from the
WHO Q3-2026 readiness scores (§7).

### Calibration of κ

Uganda has detected **no importation since 21 June 2026**. Days at risk and event-free:
2026-06-22 … 2026-09-12 inclusive = **83 days = 11.857 weeks**, zero events. A Jeffreys
`Gamma(0.5, 11.857)` posterior mean weekly hazard = 0.5 / 11.857 = **0.04217/wk** (0.04605/wk at
last week's anchor).

That window-average hazard is scaled to current pressure by `A_recent / A_cal`, where
`A_cal` = (7,200 − 1,048) / 11.857 = **518.8 cases/wk** (the window's national average, 1,048
being the clean CSV row for 2026-06-21) and `A_recent` = **596 cases/wk** (6–12 Sep) → ratio
**1.149**. This gives **κ = 0.048440** and a current Uganda base hazard of **0.04844/wk**.

### Forward exportation pressure

`rho` = 1.0103 (§1); the day-level factor is `rho^(1/7)` = 1.00147. Weeks-equivalent exposure to
each horizon: **1.150 / 2.168 / 3.196 / 4.235**; per-block increments 1.150 / 1.018 / 1.028 /
1.039.

### Blends against external assessments

1. **Chamla, Belizaire, Co, Jinadu, Mamadu, Atagbaza (WHO), *Lancet Infect Dis*, 25 Jun 2026**,
   doi:10.1016/S1473-3099(26)00320-8 — in-repo `flexible_summary.json` #5. 12-week importation
   probabilities Uganda 94.2%, South Sudan 69.3%, Rwanda 8.6%, Burundi 2.0% → weekly hazards
   0.2373, 0.0984, 0.00749, 0.00168. Blended in **log space at weight 0.25**. The published
   values supersede the SSRN preprint's (Uganda 79.9 / South Sudan 37.5 / Rwanda 3.0 /
   Burundi 0.4), which are not used. The weight is deliberately low: that model was calibrated to
   598 cases as of 8 June, and its Uganda hazard is **4.9×** the realised zero-importation record
   over the twelve weeks since, so the empirical calibration dominates and the Lancet model
   contributes mainly **relative ordering** (it is what pulls Rwanda down from the road kernel's
   over-estimate — see §8).
2. **WHO's own importation tier**, applied as a log-space constraint at weight 0.40 on the two
   members of that tier the road kernel systematically under-sees:
   - WHO weekly external situation report, data as of 16 Aug 2026 (`context_summary.json` #193):
     "Uganda, South Sudan and the **Central African Republic** remaining at particularly high risk
     of importation given their proximity, established cross-border population movements and
     connectivity along major mobility corridors."
   - WHO IHR Emergency Committee, second meeting report, 28 Aug 2026 (`flexible_summary.json`
     #155): "beyond possible reintroduction into Uganda, **the risk is highest for South Sudan**,
     reflecting its connectivity with the DRC"; 15 health zones identified at highest risk of
     expansion in the coming week, four of which border Uganda, South Sudan and Rwanda; and the
     explicit note that "the Central African Republic **was not included** at the time the
     modelled estimates were calculated".

   Per the task's source-precedence rule, WHO's own current assessment outranks a 25 June model
   and a static 2026-03 routing snapshot. Reference hazards are expressed as fractions of the
   model's own Uganda hazard — the only hazard in the system with an empirical calibration — at
   **0.30 for South Sudan** (unchanged) and **0.10 for CAR** (raised from 0.08, on IOM's
   named-prefecture flag of 11 September, §6). **Both fractions are structural priors.**

### Local transmission

```
P_local_j(k) = 1 - prod_{i<=k} ( 1 - lambda_j(block i) * q_j * f(k-i) )
```

`q_j` = P(≥1 secondary case | one detected introduction), constrained to the negative-binomial
interval **[0.162, 0.400]** implied by the Ebola-specific dispersion `k = 0.18` (Althaus 2015)
with `R = 0.3` (immediate isolation) and `R = 2.9` (delayed recognition) from Toth et al. 2015:
`1 − (1 + R/k)^(−k)` — computed and asserted in the script, not quoted. Placed inside that
interval by the WHO Q3-2026 readiness score (§7).

`f(d) = [0.05, 0.35, 0.72, 0.90]` — the probability that ≥1 onward generation has occurred **and
been detected** `d` weeks after the importation block, from the BDBV mean incubation period of
**6.3 days (95% CI 5.2–7.3)** (`flexible_summary.json` #22) plus the **10–16 day** average
inter-case interval (US CDC MMWR, 11 Jun 2026; #49), i.e. a generation-plus-detection interval
centred near 13 days.

### Method references (web — method only; no current-outbreak figure was taken online)

| Reference | Verified this run | Used for |
|---|---|---|
| **Huber C, Watts A, Thomas-Bachli A, McIntyre E, Tuite A, Khan K, Cetron M, Merrill RD, "Using spatial and population mobility models to inform outbreak response approaches in the Ebola affected area, Democratic Republic of the Congo, 2018-2020", *Spat Spatiotemporal Epidemiol* 44:100558 (2023), doi:10.1016/j.sste.2022.100558** | Europe PMC `EXT_ID:36707191`, 2026-09-15 | **NEW this run.** A radiation model on drive-time plus road-network route analysis, built to place points of control and entry in the DRC's 10th EVD outbreak. Two things it gives this forecast: it validates computing the *proportionate volume of travellers* on each route rather than raw distance (the `D_g` catchment denominator), and it found that for **Beni** the road segments carrying the highest proportion of screenable travellers were **the routes into Uganda and Rwanda**, while routes to other DRC population centres carried relatively lower proportions. That is exactly the Uganda > Rwanda ordering the kernel produces now that transmission has shifted into North Kivu (§8). |
| Klamser PP, Zachariae A, Maier BF, Baranov O, Jongen C, Schlosser F, Brockmann D, "Inferring country-specific import risk of diseases from the world air transportation network", *PLOS Comput Biol* 20(1):e1011775 (2024), doi:10.1371/journal.pcbi.1011775 | <https://pmc.ncbi.nlm.nih.gov/articles/PMC10843136/> | the effective-distance import-risk framework, and its **exit probability at a node** `q_i = N(i)/[N(i)+N(Ω(i))]` — a hub's fixed throughput is shared among the origins that can reach it, with travellers distributed along a shortest-path tree from the origin. `D_g` is the travel-time-weighted analogue. |
| Otsuki S, Nishiura H, "Reduced Risk of Importing Ebola Virus Disease because of Travel Restrictions in 2014", *PLOS ONE* 11(9):e0163418 (2016), doi:10.1371/journal.pone.0163418 | Europe PMC, 2026-09-15 | a hazard-based importation model on effective distance; a **75% cut in flight routes produced only a ~20% relative and <1% absolute** reduction in importation risk. This is why the exit-control multipliers `chi` and the countervailing point-of-entry terms are kept small. |
| Kramer AM, Pulliam JT, Alexander LW, Park AW, Rohani P, Drake JM, "Spatial spread of the West Africa Ebola epidemic", *R Soc Open Sci* 3(8):160294 (2016), doi:10.1098/rsos.160294 | <https://pmc.ncbi.nlm.nih.gov/articles/PMC5108957/> | generalised gravity model in which crossing an international border reduced the transmission probability **~sixfold** (fitted border multiplier ≈ 0.167) at equal distance and population — the second external check in §9. |
| van Zandvoort K, Procter SR, Azam JM, Sherratt K, Davies NG, "The risk of global Ebola virus spread is low", *Eurosurveillance* 2026;31(24):2600508, doi:10.2807/1560-7917.ES.2026.31.24.2600508 | Europe PMC, 2026-09-15 | a per-1,000-source-cases exportation metric. **Refined this run:** the abstract gives 28 confirmed epidemic-linked cases outside Africa and, **excluding medical evacuations, a crude risk since 2000 of 0.17 cases outside Africa per 1,000 reported cases in Africa** — alongside the 2014–16 West Africa rates of 1.7 (0.95–2.7) pre-peak and 0.46 (0.17–0.73) post-peak. The paper states that "neighbouring countries are at greatest risk of cross-border spread" while analysing only intercontinental spread, so those rates are a **lower** reference for a land neighbour. §9. |
| Althaus CL, "Ebola superspreading", *Lancet Infect Dis* 2015;15(5):507-508 | (cited from prior runs) | negative-binomial dispersion `k = 0.18` (95% CI 0.10–0.26). |
| Toth DJA, Gundlapalli AV, Khader K, Pettey WBP, Rubin MA, Adler FR, Samore MH, "Estimates of Outbreak Risk from New Introductions of Ebola with Immediate and Delayed Transmission Control", *Emerg Infect Dis* 21(8):1402-1408 (2015) | <https://wwwnc.cdc.gov/eid/article/21/8/15-0170_article> | `R` = 0.3 (immediate isolation) and 2.9 (delayed) for a single introduction. |
| Rugarabamu S, George J, Mbanzulu KM, Mwanyika GO, Misinzo G, Mboera LEG, "Estimating Risk of Introduction of Ebola Virus Disease from the DRC to Tanzania", *Epidemiologia* 2022;3(1):68-80, doi:10.3390/epidemiologia3010007 | Europe PMC, 2026-09-15 | land/air/lake pathways all rated HIGH for Tanzania, **the land border crossing judged the most likely pathway**, 12 of 20 Kigoma ports unofficial — keeps Tanzania strictly above zero; but that qualitative HIGH produced **no** confirmed exportation to Tanzania across the whole 2018-2020 Nord-Kivu outbreak, which keeps it strictly low. |

---

## 5. Where transmission actually is (`A_z`), 2026-08-23 … 2026-09-12

Zone composition comes from the INSP per-zone daily breakdowns quoted in the province records of
`data/spread-summaries/spread_summary.json` (SitReps N°101–N°121). Days without a published
per-zone split are **not** allocated; the allocated composition is rescaled to each province's
observed 21-day total. Three days lack a per-zone split this window — **6 September** (N°115 is
not summarised at all), **9 September** (N°118) and **10 September** (N°119), which publish
provincial but not zone-level tables.

| province | allocated / window total | coverage | last run |
|---|---|---|---|
| Ituri | 892 / 1,008 | **88.5%** | 82.7% |
| North Kivu | 427 / 555 | **76.9%** | 87.9% |
| Haut-Uélé | 90 / 106 | **84.9%** | 100% |
| Tshopo | 13 / 13 | 100% | 100% |
| Bas-Uélé | 3 / 3 | 100% | 100% |
| **Sud Ubangi** | **1 / 1** | **100%** | — |

**The rescaling is the only approximation in this layer.**

Rescaled top zones: Bunia 244, Nizi 108, **Katwa 168**, Mangala 87, Rwampara 86, **Butembo 88**,
**Beni 83**, Komanda 65, Mongbwalu 57, Lita 51, Nia-Nia 49, Bambu 43, **Musienene 36**,
Isiro 30, Pawa 30, Wamba 30, **Tchomia 15**, **Mutwanga 4**, **Bulu 1**.

**Days since last confirmed case at the anchor, for the border-relevant zones**
(`spread_summary.json` health-zone records; every value re-derived in the self-check script):

| Zone | Faces | Last confirmed | Days | Status |
|---|---|---|---|---|
| **Tchomia** (Ituri) | Uganda / Lake Albert–Ntoroko | 2026-09-12 | **0** | active — confirmed on the anchor day; 3 cases on 11 Sep |
| **Mutwanga** (N. Kivu) | Uganda / Kasindi–Mpondwe | 2026-09-12 | **0** | active — 2 cases on 11 Sep, 1 on 12 Sep |
| **Ganga** (Bas-Uélé) | CAR / Uele axis | 2026-09-11 | 1 | active — first case in >10 days |
| **Bulu** (Sud Ubangi) | **CAR (Zongo/Bangui) and RoC (Libenge)** | 2026-09-10 | **2** | active — **newly affected, seventh province** |
| **Logo** (Ituri) | Uganda / West Nile | 2026-09-04 | 8 | active |
| **Kayna** (N. Kivu) | nearest active zone to Rwanda | 2026-09-04 | 8 | active |
| **Rimba** (Ituri) | Uganda / Mahagi territory | 2026-09-01 | 11 | active |
| **Aru** (Ituri) | Uganda **and** South Sudan | 2026-08-28 | 15 | active |
| **Boga** (Ituri) | Uganda / Ntoroko | 2026-08-24 | 19 | active |
| **Gombari** (Haut-Uélé) | South Sudan axis | 2026-08-20 | 23 | active |
| Viadana (Bas-Uélé) | CAR | 2026-08-18 | 25 | active |
| **Ariwara** (Ituri) | Uganda / Odramacaku | 2026-08-17 | 26 | active |
| Buta (Bas-Uélé) | CAR | 2026-08-12 | 31 | silent |
| **Mahagi** (Ituri) | Uganda / Goli | 2026-07-27 | **47** | **silent** — past the 42-day threshold |
| Adja (Ituri) | Uganda / South Sudan | 2026-07-26 | 48 | silent |
| Miti-Murhesa (S. Kivu) | Rwanda / Burundi | 2026-05-29 | 106 | ended |
| **Goma** (N. Kivu) | Rwanda / Gisenyi | 2026-05-25 | **110** | ended |

What has changed since the 2026-09-08 run, and why it matters for spillover:

- **The two busiest Uganda-facing zones are both confirming at the anchor.** Tchomia — the Lake
  Albert boat crossing to Ntoroko, and at **84 road-minutes from Bunia the shortest
  epicentre-to-gateway path in the whole dataset** — confirmed three cases on 11 September and
  one on 12 September, after two on 7 September and one on 8 September. Mutwanga, *on the
  Kasindi–Mpondwe crossing* (1,047 passengers/day, the second-busiest observed gateway),
  confirmed two on 11 September and one on 12 September. Last week both were 0–5 days stale;
  now both are zero.
- **North Kivu's surge feeds the Kasindi axis directly.** Katwa, Butembo and Beni sit **151, 154
  and 106 road-minutes from Mutwanga/Kasindi** and contributed 168, 88 and 83 rescaled window
  cases; Beni took 14 of North Kivu's 37 cases on 12 September and 9 of 50 on 11 September.
- **Sud Ubangi is the week's structural news.** The Bulu case left South Kivu on 10 July,
  transited Kisangani and was confirmed post-mortem in a province that faces **Bangui across the
  Ubangi at Zongo (436 road-minutes from Bulu)** and the **Republic of the Congo's Likouala at
  Libenge (385 minutes)**. Gemena, the provincial capital and airport, is 130 minutes away. The
  case carries only 1 of 1,686 window cases, so its weight in `A_z` is tiny — the institutional
  signal is carried by the hub term and by a ceiling-level `chi` (§6).
- **The West Nile belt has cooled again.** Logo 8 days, Rimba 11, Aru 15, Ariwara 26, and
  **Mahagi has now passed the 42-day threshold at 47 days**. This is the main brake on Uganda and
  South Sudan and is why Uganda rises only 0.25 → 0.26 despite everything above. Countervailing
  and logged: on 12 September two bodies were intercepted at the **Mahagi** health zone's Anzida
  and Barrière DGDA points of control, and three at **Kasenyi** (Tchomia health zone) — of the
  five, **only 40% were swabbed or secured** (`npi_summary.json` #13). Uncontrolled corpse
  movement at exactly the two crossings that matter most is a detection gap, not an absence of
  risk.
- **Bas-Uélé reactivated.** Ganga confirmed on 11 September, which INSP flagged explicitly as the
  province's first notification "after more than 10 days".
- **South Kivu remains at zero** — no confirmed case since 29 May 2026 — which is still the
  single most important fact for Burundi and Tanzania. Note that the Bulu case *originated* in
  South Kivu on 10 July, i.e. during the period when that province was already silent.

---

## 6. Gateways and channels

**Uganda gateways are observed**, from
`data/raw/bdbv2026_mobility_data/data/cross-border-movements/processed/cross_border__poe_passengers__static.csv`
(Imperial College London MRC GIDA report of 18 May 2026 citing sitreps; `retrieved_on:
2026-05-18`), asserted against the file in both scripts: **Kamango/Busunga 1,308 ·
Mutwanga/Mpondwe 1,047 · Mahagi/Goli 593 · Aru/Vurra 566 · Ariwara/Odramacaku 448 ·
Boga/Ntoroko Main 264 · Binza/Busanza 131** passengers/day. Tchomia (Lake Albert boat traffic to
Ntoroko) has **no PoE row** in that file and is carried at 150/day as a structural prior.
*Caveat recorded in the mirror's own README: the sitrep window behind these means is
undocumented, `n_poes` = 1 for every zone, and the means are unweighted.*

**All non-Uganda gateways are structural priors** on the same passengers/day scale, deliberately
**unchanged since the 2026-08-04 run** so that week-on-week movement is driven by the
epidemiology rather than by re-tuning priors.

**Exit-control multiplier `chi` by province of origin**, from `npi_summary.json` #13 (the
national point-of-entry / point-of-control entry, INSP reporting days 7–12 September 2026,
corroborated by WHO and Africa CDC) and `context_summary.json` #219, #220, #225, #226, #227,
#228:

| Province | `chi` | Evidence at the anchor |
|---|---|---|
| **Ituri** | **1.05** ↓ from 1.10 | **All eleven strategic points of entry and control functional (100%) on 7, 9, 10, 11 and 12 September**, against one of eleven (9.1%) on 5 September; national PoE reporting completeness rose 71.1% → 84.6% → 88.0% → 86.3% → 88.9% → **90.6%**. *Not* taken to 1.00: on 12 Sep only **40% of intercepted bodies were swabbed or secured** (three of five passed the Kasenyi and Mahagi points without swab documentation); insecurity still prevents commissioning of Avakubi; the Nzebi strike over non-payment continues; supervision mobility is insufficient at Rwampara and Bunia. |
| North Kivu | 1.00 (unchanged) | Still the highest alert yield in the country: a live alert from Ndando validated at Mususa (Musienene) and referred on 10 Sep; a live alert validated after in-depth investigation at Maboya (Kalunguta) and referred to Tinge on 11 Sep. Countervailing but not enough to move it: community-engagement (CREC) actors unpaid for **more than three months** (#226). |
| South Kivu | 1.10 (unchanged) | Completeness 55.5%; Kavimvira, Kalundu Port SNCC and Baraka still have no isolation facility. **Zero weight — no case in the window.** |
| Haut-Uélé | 1.30 (unchanged, at the ceiling) | Completeness fell to **54.5%** (11 Sep); five points of entry and control (Dusu, Apodo, Aungba, Gossamu, Doko) did not report on 12 Sep for want of network; providers unpaid for **more than two months** (#220). 84 thermoflash thermometers arrived on 10 Sep — logged, too small to move the multiplier. |
| Tshopo | 1.15 (unchanged) | 18 of 30 planned points of control activated (60%) on 8, 10, 11 and 12 Sep; 12 of 30 on 9 Sep. |
| **Bas-Uélé** | **1.25** ↑ from 1.20 | Reverses last run's cut. **No point-of-entry report was received from the province on 9 or 10 September**; WHO put its PoE reporting completeness at **34.6%** on 6 September; roads are impassable and its community-engagement actors are without transport and demotivated (#227, #228); the Rubi Lisanga reference health centre was closed for **23 days** (#219); and one of the two exits from isolation on 12 Sep was a patient who had **escaped** (#230). |
| **Sud Ubangi** | **1.35** (new, the new ceiling) | The province **transmits no surveillance data at all**: every alert indicator — received, verified, validated as suspected, investigated, transferred — is carried as "not available" on both 11 and 12 September, and it appears in **none** of the report's point-of-entry, infection-prevention, case-management, risk-communication or logistics sections (#225). Contact listing around its first case was still under way on 11 September. |

**The magnitude of `chi` is a structural prior and is deliberately small.** DRC screened
97.4–98.5% of **180,000–270,000 daily crossings** in the week to the anchor and generated only
**1–7 alerts a day** (`npi_summary.json` #13); Otsuki & Nishiura (2016) put the relative
importation-risk reduction achievable by travel restriction at about 20%. Point-of-entry
screening moves this forecast very little in either direction and should not be credited with
more.

**Hub channel `HUB` (structural prior, Uganda = 1.00):** Uganda 1.00 · Kenya 0.25 ·
**Republic of the Congo 0.24** ↑ · Rwanda 0.18 · South Sudan 0.14 · **Central African Republic
0.14** ↑ · **Tanzania 0.12** ↑ · Zambia 0.06 · Angola 0.06 · Burundi 0.05. **Three changes**,
each evidenced in direction:

- **Republic of the Congo 0.20 → 0.24.** The outbreak reached a seventh province on 10 September
  through Bulu, **Sud Ubangi**, whose Libenge crossing faces RoC's Likouala; the case transited
  Kisangani. INSP's own key messages for 11 and 12 September call for preparedness and response
  to be strengthened in **"the provinces of the Fluvial Corridor"** and, on 12 September, "the
  Fluvial Corridor and the other at-risk provinces" (`context_summary.json` #224) — the Congo
  River axis is now named in the national response's own priority actions. Kisangani is still
  confirming (Mangobo 12 Sep, Bafwasende 11 and 12 Sep). Held below a larger move because Tshopo
  and Sud Ubangi together carry only 14 of the window's 1,686 cases, because of the "Fleuve Congo
  Sans Ebola" river-corridor initiative (US$9m; floating laboratories and isolation hubs at
  Kisangani, Mbandaka, Kwamouth and Kinshasa; `flexible_summary.json` #125), and because IOM
  reports no positive case on any vessel arriving at Kinshasa by riverine route (#78).
- **Central African Republic 0.10 → 0.14.** **IOM Multi-Country SitRep No. 17** (reporting period
  31 Aug – 6 Sep 2026, posted 11 September; `flexible_summary.json` #206) explicitly flags
  **"high risk of cross-border spread to the Central African Republic prefectures of Haut-Mbomou
  and Mbomou given transmission in Haut-Uélé and Bas-Uélé"**, citing porous borders, informal
  crossings and movement linked to trade, family ties, health-care seeking, livelihoods,
  displacement and insecurity. This is the first named-prefecture cross-border flag for CAR in the
  repository. Corroborating in-repo movement: Ganga confirmed again on 11 September after more
  than ten days; Isiro, Pawa and Boma Mangbetu confirmed on 11–12 September; and Sud Ubangi's
  Zongo crossing faces Bangui directly.
- **Tanzania 0.10 → 0.12.** The same IOM SitRep reports DTM findings that more than 10% of
  journeys originating in affected areas of Ituri led to a zone without new cases and that nearly
  **4% of travellers leave Ituri for other locations across DRC, including Kinshasa, "as well as
  to other countries including Uganda and Tanzania"** — the first in-repo mobility observation
  naming Tanzania as a destination of travellers out of the epicentre province. A small move: it
  is a share of journeys, not a directed volume, and South Kivu (Tanzania's nearest affected
  province by lake) remains at zero.
- **Uganda, Kenya, Rwanda, South Sudan, Burundi, Zambia and Angola unchanged.** No new evidence
  moves them. Kenya's 0.25 is now at least corroborated in scale by WHO Kenya's 10 September
  feature (>3,000 crossings a day at Busia on the Northern Corridor, #205), though the value
  itself remains a prior.

---

## 7. Readiness → `alpha_j` and `q_j`

The second IHR Emergency Committee meeting report (28 Aug 2026, `flexible_summary.json` #152)
publishes the **WHO AFRO Q3-2026 BVD-specific readiness self-assessment**, 11 domains, average
percentage: **CAR 38 · Republic of Congo 50 · Tanzania 53 · Angola 64 · South Sudan 65 ·
Zambia 70 · Rwanda 94**. **No data for Burundi or Kenya.** The same report assesses "gaps in
preparedness in States Parties sharing land borders" as **high** with moderate confidence at both
17 May and 12 August. These are self-assessments, not independent evaluations — a stated
limitation. No newer assessment exists in the repository at this anchor, so the scores are
unchanged.

Countries without a published score are placed by judgment (**structural prior**), all unchanged
this run:

- **Uganda 96** — the only neighbour with a demonstrated BVD detection-and-containment record
  this year (20 cases — 15 imported, 5 local — with all 831 identified contacts completing 21-day
  follow-up; mobile laboratories at the Bwera and Arua border points; outbreak declared over
  28 July), plus a published **7-1-7 Early Action Review** in *Emerging Infectious Diseases*
  32(10), 1 September 2026, doi:10.3201/eid3210.261411 (`flexible_summary.json` #175) in which
  **all three timeliness targets were met**. Bottlenecks named were low clinical suspicion from
  atypical presentation, fragmented digital systems, gaps in cross-border data sharing and delayed
  community engagement. It is the calibration country, so `alpha` = 1.00 by construction.
- **Kenya 88** — WHO assessed its designated isolation units and finalised SOPs for a potential
  importation event (12 July 2026, `context_summary.json` #159); in August 2026 the Kenya National
  Public Health Institute with WHO and IOM trained 35 health workers and engaged 45 border
  stakeholders at Busia, Malaba and Lwakhakha, each crossing leaving with its own preparedness and
  response work plan (#205). **Held at 88 rather than raised** because the same feature names a
  residual gap: screening of small-scale traders at Busia One-Stop Border Post runs only
  08:00–18:00, with **no night-time screening** for want of staff.
- **Burundi 60** — readiness gaps named among the largest on the continent alongside South Sudan
  and CAR (#39), IOM Priority 1b (#206). IFRC's DREF operational update of 2 September 2026 (#208)
  names the corridors judged most likely to carry an importation — **Bujumbura–Goma,
  Bujumbura–Kivu and Bujumbura–Entebbe, by land and air** — and records a National Ebola
  Preparedness and Response Plan validated on 22 May 2026, one week after the outbreak
  declaration.

With `r_norm = clip((r − 30)/70, 0, 1)`: `alpha_j = min(1, 0.60 + 0.42·r_norm)` (Uganda pinned to
1.00 by construction) and `q_j = 0.162 + 0.238·(1 − r_norm)`.

| Neighbour | readiness | `alpha_j` | `q_j` |
|---|---|---|---|
| Uganda | 96 (judged) | 1.00 | 0.175 |
| Rwanda | 94 | 0.98 | 0.182 |
| Kenya | 88 (judged) | 0.95 | 0.203 |
| Zambia | 70 | 0.84 | 0.264 |
| South Sudan | 65 | 0.81 | 0.281 |
| Angola | 64 | 0.80 | 0.284 |
| Burundi | 60 (judged) | 0.78 | 0.298 |
| Tanzania | 53 | 0.74 | 0.322 |
| Republic of the Congo | 50 | 0.72 | 0.332 |
| Central African Republic | 38 | 0.65 | 0.373 |

**IOM's operational risk tiering** (`flexible_summary.json` #206, IOM Multi-Country SitRep No. 17,
31 Aug – 6 Sep 2026) is used as a cross-check on this ordering, not as an input, and is unchanged
from SitRep No. 14: Priority 1a = DRC and Uganda; **Priority 1b = Burundi, Rwanda and South
Sudan**; Priority 2 = Angola, CAR, Ethiopia, Kenya, Republic of the Congo, Tanzania and Zambia.
The same report records a cumulative **171 fatalities intercepted at points of control**, which
IOM frames as the case for expanding detection operations, and that **over 50 IOM-managed IDP
sites in Ituri and North Kivu** are impacted by the outbreak with inadequate WASH, health and
shelter services.

A new institutional countervailing item for South Sudan: Uganda and South Sudan **signed a
cross-border health security agreement on 7 September 2026** (Africa CDC, published 10 September;
`flexible_summary.json` #204), an initial three-year commitment covering cross-border surveillance
and early warning, laboratory preparedness and sample referral, screening at points of entry, IPC
coordination, case management and contact tracing, vaccination coordination and joint simulation
exercises. It is a Uganda–South Sudan instrument rather than a DRC–South Sudan one, and it carries
no funding amounts or quantified targets, so it is recorded as a qualitative brake and not used to
lower the South Sudan hazard. Africa CDC also notes South Sudan is simultaneously handling mpox,
cholera, measles and vaccine-derived poliovirus outbreaks.

---

## 8. Per-neighbour driver assessment

Model quantities: `Lhat` = land channel relative to Uganda, `Hhat` = hub channel relative to
Uganda, `lam0` = pre-blend weekly hazard, `lam` = final weekly hazard.

| Neighbour | `Lhat` | `Hhat` | `lam0`/wk | `lam`/wk | +4 `imported_case` |
|---|---|---|---|---|---|
| Uganda | 1.000 | 1.00 | 0.04844 | 0.07206 | 0.2630 |
| South Sudan | 0.198 | 0.14 | 0.00662 | 0.01593 | 0.0653 |
| Rwanda | 0.488 | 0.18 | 0.01593 | 0.01319 | 0.0543 |
| Kenya | 0.060 | 0.25 | 0.00712 | 0.00712 | 0.0297 |
| Republic of the Congo | 0.003 | 0.24 | 0.00423 | 0.00423 | 0.0178 |
| Central African Republic | 0.015 | 0.14 | 0.00243 | 0.00376 | 0.0158 |
| Burundi | 0.096 | 0.05 | 0.00276 | 0.00244 | 0.0103 |
| Tanzania | 0.014 | 0.12 | 0.00239 | 0.00239 | 0.0101 |
| Zambia | 0.004 | 0.06 | 0.00131 | 0.00131 | 0.0055 |
| Angola | 0.001 | 0.06 | 0.00119 | 0.00119 | 0.0050 |

### Uganda — `imported_case` +4 = **0.26** (was 0.25)

*Proximity of active transmission and days since last case.* The shortest paths from active
transmission to a Ugandan gateway are the shortest in the dataset: **Bunia → Tchomia 84 min**,
**Beni → Mutwanga/Kasindi 106 min**, Katwa/Butembo → Mutwanga 151–154 min, Bunia → Mahagi
198 min, Bunia → Aru 304 min. **Both of the closest border zones confirmed at the anchor** —
Tchomia and Mutwanga at 0 days. Bunia alone contributes **20.0%** of Uganda's land channel,
**Katwa 11.6%**, Nizi 8.1%, Mangala 7.5%, Rwampara 7.3%, **Beni 7.1%**.

*Realized importation precedent — the strongest evidence in the whole forecast.* Uganda is the
only neighbour that has ever recorded BDBV importation from this outbreak: **15 imported and
5 local cases, all between 15 May and 21 June 2026**, through exactly the pathways that still
exist — cross-border health-care seeking (the Kampala index case, a 59-year-old man from DRC who
sought care in Hoima and was admitted in Kampala), Lake Albert funeral travel, and long-haul
trucking (the last case, 21 June, a driver on the DRC–Uganda international route, symptomatic
from 15 June, who entered on 19 June and was isolated only on 20 June). The INRB/Nextstrain
narrative of 1 September 2026 (`flexible_summary.json` #179) attributes Uganda's cases to
**multiple independent introductions from DRC with limited local transmission** — which is both
the reason Uganda's importation hazard is the highest here and the reason its `q` is the lowest.

*Why the number rises only one point.* Upward: the national trend has turned positive; the
Kasindi/Mpondwe and Lake Albert axes are both live at the anchor; North Kivu, which feeds
Kasindi, is now a third of the outbreak. Downward: a **twelfth event-free week** cuts the base
hazard 0.05067 → 0.04844; **Mahagi has passed 42 days** and the whole West Nile belt (Logo 8,
Rimba 11, Aru 15, Ariwara 26, Adja 48) has cooled; Ituri's strategic points of entry went from
9.1% to 100% functional. **0.26 implies one importation every ~13 weeks under current
conditions** (final hazard 0.0721/wk) — between the 15-in-5.4-weeks initial regime and the
0-in-12-weeks recent one, and much closer to the latter.

*`local_transmission` +4 = 0.03.* 0.26 × `q` 0.175 × the ~60% chance an onward generation is both
produced and detected inside the window. Uganda's realised record supports the low `q`: of 15
importations, the 5 local cases clustered almost entirely around case 1.

### South Sudan — `imported_case` +4 = **0.07** (was 0.06)

*Drivers.* The **Ariwara–Aru–Mahagi corridor** links the affected area to Uganda's West Nile
region and onward to **Eastern Equatoria State**. Haut-Uélé's Isiro, Pawa, Boma Mangbetu and
Wamba remain active (Isiro and Pawa on 11 Sep, Boma Mangbetu on 12 Sep) and Isiro and Wamba are
282 and 402 minutes from Dungu. **Haut-Uélé carries the country's weakest exit filter**
(`chi` 1.30) and its PoE reporting completeness fell to 54.5% on 11 September with five sites
unable to transmit on 12 September. WHO's IHR Emergency Committee ranks South Sudan second after
Uganda (28 Aug), the medRxiv continental ranking puts it top of the high-risk destinations with
the largest readiness gap (#39), IOM tiers it Priority 1b, and International Medical Corps
describes importation risk there as high because of transient populations and porous borders
(#207). Readiness 65%.

*Why it rises with Uganda but stays far below it.* The road kernel puts South Sudan's land
channel at 0.198 of Uganda's, essentially flat, because Aru is 15 days stale, Adja 48 days, and
the Haut-Uélé zones that actually **touch** the South Sudan border — Aba, Faradje, Dungu,
Doruma — **remain unaffected**. The Lancet model's 69.3%/12wk (0.0984/wk) has not been borne out:
**zero confirmed importations into South Sudan in the 17 weeks of this outbreak.** The published
0.07 is the WHO-tier blend pulling the kernel's 0.0066/wk up to 0.0159/wk — it keeps South Sudan
unambiguously second, as WHO requires, without reproducing a model estimate the record has
already falsified. The 7 September Uganda–South Sudan agreement is a qualitative brake logged in
§7 but not quantified.

### Rwanda — `imported_case` +4 = **0.05** (unchanged)

*Drivers.* Rwanda has the **largest land channel after Uganda** in the raw kernel (0.488, up from
0.461), because the Goma–Gisenyi crossing is the busiest in the region (3,000/day, structural
prior) and North Kivu's surge feeds it: **Katwa contributes 16.4% of Rwanda's land channel**,
Butembo 9.6% and Beni 8.0%. Kayna, 149 road-minutes from Goma and the nearest active zone to the
Rwandan border anywhere in the dataset, is 8 days stale; Lubero (206 min from Goma) took 5 cases
on 11 September. Huber et al. (2023) is directly on point: for **Beni**, the routes into Uganda
and Rwanda carried the highest proportion of screenable travellers of any road segments.

*Countervailing and still decisive.* **Goma health zone has recorded no confirmed case since 25
May 2026** — 110 days — and WHO's report 17 names Goma as the only North Kivu health zone with no
case during 17 August – 6 September. Rwanda has the **highest measured readiness on the continent
at 94%**, with IOM having trained 575 Rwandan health workers. The Lancet model puts Rwanda at
8.6%/12wk (0.0075/wk), well below the kernel, and pulls it down. Net: held at 0.05, with Kayna
and Lubero logged as the leading indicators to watch (§10).

*Stated limitation.* The static 2026-03 OSRM snapshot does not know that the Butembo–Goma RN2
axis runs through conflict-constrained territory (`flexible_summary.json` #98, #122 quantify ACLED
armed-group violence in the outbreak provinces). The kernel therefore **over-states** Rwanda's
land channel, and the Lancet blend is doing the corrective work.

### Kenya — `imported_case` +4 = **0.03** (unchanged)

No DRC land border. All of Kenya's exposure is second-order: the Uganda transit corridor (6% of
Uganda's land term, a structural prior) plus the largest non-Uganda hub term (0.25) for the
Nairobi air hub. New corroboration on scale: **more than 3,000 people cross at Busia daily**
alongside freight on the Northern Corridor running Mombasa → Uganda → Rwanda, Burundi, South
Sudan and DRC (WHO Kenya, 10 Sep 2026, #205). Kenya has recorded no BDBV case. Preparedness is
real but partial — 35 health workers trained and per-crossing work plans at Busia, Malaba and
Lwakhakha, against **no night-time screening of small-scale traders at Busia**. Tracks Uganda,
since Uganda's hazard is its input.

### Republic of the Congo — `imported_case` +4 = **0.02** (unrounded 0.0178; was 0.0144)

**Leaves the 0.01 floor for the first time.** Essentially no road channel (`Lhat` 0.003 —
Makiso-Kisangani is 2,516 road-minutes from Kinshasa, and Bulu is 2,779; the road is not the
corridor). All the risk is the **river**: the Congo from Kisangani downstream to Kinshasa and
across to Brazzaville, and now the **Ubangi**, since Sud Ubangi's Libenge crossing faces RoC's
Likouala at 385 road-minutes from Bulu. The hub term rose 0.20 → 0.24 on three concurrent
signals: the seventh province itself, reached by a traveller who **transited Kisangani**; INSP's
key messages of 11 and 12 September naming the **Fluvial Corridor provinces** as a priority for
strengthened preparedness (#224); and continuing Kisangani-area confirmations (Mangobo 12 Sep,
Bafwasende 11 and 12 Sep). Countervailing: only 14 of 1,686 window cases in Tshopo and Sud Ubangi
combined; the "Fleuve Congo Sans Ebola" initiative installing floating laboratories and isolation
hubs at Kisangani, Mbandaka, Kwamouth and Kinshasa (#125); IOM reporting no positive case on any
vessel arriving at Kinshasa by riverine route (#78); and readiness 50%.

### Central African Republic — `imported_case` +4 = **0.02** (unrounded 0.0158; was 0.0116)

**Also leaves the 0.01 floor.** The only neighbour in **WHO's top importation tier** that the road
kernel barely sees (`Lhat` 0.015). What is real and new: **IOM SitRep No. 17 of 11 September
names Haut-Mbomou and Mbomou prefectures at high risk of cross-border spread given transmission in
Haut-Uélé and Bas-Uélé** (#206) — the first named-prefecture flag in the repository — and the
seventh affected province, Sud Ubangi, puts a confirmed case **436 road-minutes from Zongo, the
crossing that faces Bangui**. Ganga is 390 road-minutes from the Bili (Bas-Uélé) crossing and
confirmed again on 11 September after more than ten days; Pawa and Isiro contribute 7.0% and 6.9%
of CAR's land channel, the largest non-Ituri shares of any neighbour's. Against that: Bas-Uélé
carries 3 of 1,686 window cases and Sud Ubangi 1; the IHR EC explicitly noted CAR was not in
WHO's modelled estimates; IOM still tiers it only Priority 2. CAR carries the **lowest readiness
score measured anywhere (38%)**, which is why it has the lowest `alpha` (0.65) and the highest `q`
(0.373) in the set — an importation there is the least likely to be caught and the most likely to
seed onward transmission. Mitigating: the Obo mobile laboratory and the Bangui framework of
14–15 August, at which CAR, DRC, RoC, South Sudan and Uganda identified priority risk corridors
(`context_summary.json` #193, `flexible_summary.json` #124).

### Burundi — `imported_case` +4 = **0.01** (unrounded 0.0103)

Land channel 0.096 via the Uvira crossing (structural prior 1,200/day), but **South Kivu has
recorded zero cases since 29 May 2026** (106 days at the anchor), so the nearest active
transmission to Uvira is Katwa at **489 road-minutes**. IOM Priority 1b; readiness gaps named
among the largest on the continent; the Kavimvira point of entry still has no isolation facility;
IFRC names the Bujumbura–Goma, Bujumbura–Kivu and Bujumbura–Entebbe corridors as the likely
routes (#208). But the Lancet model's 2.0%/12wk is the lowest it assigns to any of the four
countries it covers, and it pulls Burundi down further.

### Tanzania — `imported_case` +4 = **0.01** (unrounded 0.0101, up from 0.0083)

Rugarabamu et al. (2022) rate land, lake and air pathways all HIGH and judge the **land border
crossing the most likely pathway**, with 12 of 20 Kigoma ports unofficial and minimal screening —
which is why Tanzania is kept strictly above zero, and IOM's DTM now records Tanzania by name as
a destination of travellers leaving Ituri (#206). But that same qualitative HIGH produced **no
confirmed exportation to Tanzania across the entire 2018-2020 Nord-Kivu outbreak**, Katwa is 489
road-minutes from Uvira and 1,118 from Kalemie, South Kivu is at zero, and Tanzania has completed
a repeat readiness assessment (53%). Strictly low.

### Zambia (0.0055) and Angola (0.0050) — both **0.01**

Negligible land channels (0.004 and 0.001): every gateway (Sakania, Kasenga, Pweto, Kilwa;
Lukula, Muanda, Kahemba, Kasongo Lunda) is on the far side of the country from all seven affected
provinces. Both completed repeat readiness assessments (Zambia 70%, Angola 64%) and both sit in
IOM's Priority 2 tier. They are the floor of the published set and are held at 0.01 rather than
0.00 because four weeks is long enough for a single long-range traveller — and because the Bulu
case is precisely that: a man who left South Kivu on 10 July and surfaced 1,900 km away in Sud
Ubangi on 10 September. FEWS NET adds that border closures and road barriers have pushed traders
into **informal circuits** rather than stopping trade (#213), which raises effective porosity
everywhere.

---

## 9. `ANY_NEIGHBOUR` and external checks

`ANY_NEIGHBOUR = 1 − Π_j (1 − p_j)` over the ten neighbours, computed on the **unrounded** values,
then clipped into `[max_j p_j, Σ_j p_j]` of the **published** rows and re-enforced to be
non-decreasing and ≤ its own `imported_case` counterpart.

**The independence assumption is explicit and is an approximation.** It is wrong in the
conservative direction for a regional surge — a further deterioration in eastern DRC would raise
every neighbour's hazard at once, so the true joint probability is *lower* than the independent
product implies. It is also wrong the other way for the Uganda→Kenya pair, which shares the
Northern Corridor by construction, and now for the RoC↔CAR pair, which shares the Ubangi. Because
Uganda dominates the product (0.26 of the 0.41 at +4), the aggregate is close to Uganda's own
probability plus a modest increment.

| | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| `imported_case`: max / **ANY** / sum | 0.08 / **0.13** / 0.19 | 0.14 / **0.24** / 0.28 | 0.21 / **0.33** / 0.38 | 0.26 / **0.41** / 0.49 |
| `local_transmission`: max / **ANY** / sum | 0.01 / **0.01** / 0.10 | 0.01 / **0.01** / 0.10 | 0.02 / **0.03** / 0.11 | 0.03 / **0.06** / 0.12 |

The bounds `max_i p_i ≤ ANY ≤ Σ_i p_i` hold at every event × horizon (verified in the self-check
script). Note that for `local_transmission` nine of ten neighbours sit on the 0.01 publication
floor against unrounded values of 0.0007–0.0031, so the *rounded* independent product (0.096–0.114)
is far above the true aggregate; the self-check therefore tests `ANY ≤ 1 − Π(1 − p_published)` as
an upper bound rather than as a two-sided band.

### Check 1 — exportation rate per 1,000 source cases

van Zandvoort et al. (*Eurosurveillance* 2026;31(24):2600508) identify 28 confirmed epidemic-linked
Ebola cases outside Africa since 1976, of which only four involved travellers with latent infection
detected after border screening, and estimate that **excluding medical evacuations the crude risk
since 2000 is 0.17 cases outside Africa per 1,000 reported cases in Africa**; for 2014–16 West
Africa the rates were 1.7 (0.95–2.7) per 1,000 pre-peak and 0.46 (0.17–0.73) post-peak with
medevacs included. The paper states that "neighbouring countries are at greatest risk of
cross-border spread" while analysing only intercontinental spread, so those rates are a *lower*
reference for land neighbours.

| Rate | Value |
|---|---|
| **This model**, summed over all 10 neighbours at the anchor | **0.21** per 1,000 source cases per week |
| This outbreak, realised phase 1 (15 May – 21 Jun 2026): 15 Ugandan importations / ~1,040 DRC source cases | **14.4** per 1,000 |
| This outbreak, realised phase 2 (22 Jun – 12 Sep 2026): 0 importations / 6,152 DRC source cases, Jeffreys | **≤ 0.08** per 1,000 |
| van Zandvoort out-of-Africa, pre-peak / post-peak / medevac-excluded since 2000 | 1.7 / 0.46 / 0.17 per 1,000 |

The model sits **between the two realised regimes of this outbreak** and just above the
medevac-excluded out-of-Africa benchmark, well below the post-peak one. That is the intended
position: the phase-1 rate is 180× the phase-2 rate, the calibration is anchored on phase 2, and
the model adds a modest allowance above the bare zero-event posterior. The **phase-1 / phase-2 gap
is the single largest source of uncertainty in this forecast** (§11).

### Check 2 — the international-border penalty

Kramer et al. (2016) fitted an international border as an **~6-fold** reduction in spatial-spread
probability at equal distance and population (fitted multiplier ≈ 0.167). The DRC outbreak reached
**five new health zones in the 21-day window** (Ganga 24 Aug, Biena and Manguredjipa 26 Aug,
Kayna 4 Sep, Bulu 10 Sep) out of the 105 still-unaffected zones of the seven affected provinces
(167 − 62 at the anchor) — 0.0159/wk per zone. Uganda's modelled hazard spread over all 146
Ugandan districts is 0.00049/wk/district (a **32×** penalty); spread over its ~15 DRC-border
districts it is 0.00480/wk/district (a **3.3×** penalty). Kramer's 6× lies between the two, so the
check **brackets** the model's level rather than indicting it. The bracket has tightened this run
(last run: 44× / 4.5×), driven by the domestic spread rate falling as the unaffected-zone
denominator grew with Sud Ubangi's addition.

---

## 10. Leading indicators to watch

Ordered by how much they would move these numbers.

1. **Any confirmed case in a Ugandan district.** Uganda's outbreak is over; a single confirmed
   case there resolves the largest term in `ANY_NEIGHBOUR` outright. Watch the two mobile
   laboratories at Bwera and Arua and the digital Passenger Locator Form alerts.
2. **Tchomia and Mutwanga.** Both confirmed *on the anchor day*, on the Lake Albert–Ntoroko boat
   crossing and the Kasindi–Mpondwe road crossing respectively. A cluster in either — or a second
   week of North Kivu taking >50% of national cases while Beni, Katwa and Butembo keep rising —
   re-loads Uganda's land channel through the two shortest paths in the dataset.
3. **Contacts of the Bulu case, and any second Sud Ubangi case.** Contact listing was still under
   way on 11 September and the province transmits no surveillance data at all. A second case in
   Bulu, or a first in Gemena, Libenge or Zongo, would justify a substantially larger move on both
   RoC and CAR than the hub increments made here.
4. **Bas-Uélé's northward walk and the Mbomou frontier.** Ganga reactivated on 11 September after
   ten days, and IOM now names Haut-Mbomou and Mbomou. A case in Bondo, Monga, Bili or Ango puts
   active transmission inside 300 road-minutes of CAR.
5. **Mahagi's return, or a further West Nile cooling.** Mahagi passed 42 days at the anchor; Adja
   is at 48 and Ariwara at 26. A confirmed case in any of them re-warms the belt that carries both
   Uganda and South Sudan. Conversely, a fourth quiet week there would pull both down.
6. **Kayna, Lubero and the RN2 southward.** Kayna is 149 road-minutes from Goma and Lubero 206; a
   first case in Rutshuru, Kirotshe or Goma is the trigger to raise Rwanda. Goma's 110-day silence
   is currently the only thing holding Rwanda's large land channel down.
7. **The Kisangani river corridor.** Mangobo confirmed on 12 September and Bafwasende on 11 and
   12 September, and the Bulu case transited a Kabondo clinic. A positive case on a downstream
   vessel, or a cluster in Makiso-Kisangani, raises RoC again.
8. **Ituri's point-of-entry gains holding — and the body-swab rate.** Functionality went 9.1% →
   100% between 5 and 7 September, but only 40% of bodies intercepted on 12 September were swabbed
   or secured, at Kasenyi and Mahagi. A sustained 100% with a rising swab rate would justify
   cutting `chi` further; a relapse into strike action would reverse it.
9. **The national trajectory.** 569 → 527 → 563 → **596**. A third consecutive rising week would
   justify removing the 50% damping in the upward direction; a resumption of decline would undo
   this week's increase.

---

## 11. Key uncertainties

**Structural priors — quantities not derived from evidence, listed so they can be attacked:**

- All **non-Uganda gateway throughputs** `s_g`, and Uganda's Tchomia gateway (150/day). Only the
  seven Uganda PoE values are observed. Goma at 3,000/day drives Rwanda's land channel and Zongo
  at 500/day now drives a visible share of CAR's.
- The **hub channel `HUB`** for every neighbour — the entire representation of air, river and
  regional trunk-road travel. Only the *direction* of this run's three changes (RoC 0.20 → 0.24,
  CAR 0.10 → 0.14, Tanzania 0.10 → 0.12) is evidenced; the magnitudes are judgment.
- **`phi` = 0.50**, the land/hub split of the Uganda hazard; **`tau` = 450 min**, the kernel
  decay; **Kenya transit at 6%**.
- The **`chi` magnitudes** (1.00–1.35) and the **50% damping** of the forward growth ratio — which
  this run applies to an *increase* for the first time.
- The **WHO-tier reference fractions** (South Sudan 0.30, CAR 0.10) and the blend weights
  (Lancet 0.25, tier 0.40).
- **Readiness scores for Uganda (96), Kenya (88) and Burundi (60)**, which WHO did not publish.
- **Kenya's inclusion** in the neighbour set at all, and **Uganda's treatment as a target rather
  than a source** (§2, with the sensitivity stated there).

**Data and model limitations:**

- **The phase-1 / phase-2 exportation gap is unexplained.** Uganda absorbed 15 importations while
  the DRC accumulated ~1,040 confirmed cases, then none while it accumulated 6,152 more — a 180×
  change in the realised rate. Candidate explanations (early travellers with pre-existing Uganda
  ties moving before the response scaled; 180,000–270,000 daily crossings now screened at
  97.4–98.5%; the West Nile belt cooling through August and September; reduced ascertainment in
  Uganda after the end-of-outbreak declaration) are not separable from the in-repo evidence.
  **The whole calibration rests on the assumption that phase 2 is the current regime.** If phase
  1's conditions returned, every number here would be far too low.
- **Zone composition covers 88.5% of Ituri, 76.9% of North Kivu and 84.9% of Haut-Uélé.** The
  unallocated remainder — 6, 9 and 10 September only — is rescaled proportionally, which assumes
  the days INSP published a per-zone split are representative of the days it did not. North Kivu's
  coverage *fell* this run (87.9% → 76.9%) precisely because its two biggest days, 9 and 10
  September, are among the unallocated ones.
- **The single Sud Ubangi case is doing a lot of qualitative work on 1/1,686 of the case weight.**
  Its `A_z` contribution is negligible by construction; the RoC and CAR increases are carried by
  the hub prior and by `chi` = 1.35, both judgment. If the Bulu case proves to be an isolated
  terminal introduction with no contacts infected, those increments should be reversed.
- **The OSRM matrix is a static March 2026 routing snapshot** with no knowledge of conflict
  closures, seasonal impassability or the Butembo–Goma security situation, and INSP reports
  Bas-Uélé's roads as outright impassable. It over-states Rwanda's land channel (§8) and probably
  others. It is also the wrong instrument for the two channels that now matter most for RoC and
  CAR — the Congo and Ubangi/Uele rivers — which is why those neighbours are carried almost
  entirely on the hub term.
- **The mobility mirror is stale for cross-border purposes.** The PoE means date from 18 May 2026
  with an undocumented observation window; the IDP matrices end 2025-12-22, before this outbreak;
  the Flowminder short-trip layers end 8 June 2026 and are not origin-specific, so they cannot
  parameterise directed coupling. **No mobility layer in the repository post-dates 8 June 2026.**
  IOM's DTM onward-travel fractions (#206) and weekly Ituri flow dashboard (#185) are used
  qualitatively but are not mirrored as data.
- **The calibration rests on a single country's zero-event record.** A Jeffreys
  `Gamma(0.5, 11.857)` posterior over 83 event-free days is weakly informative, and it assumes
  Uganda's land exposure per national confirmed case has been roughly constant across the window.
  §8 argues the heating of the Kasindi and Lake Albert axes roughly offsets the West Nile cooling,
  but that is a judgment, not a measurement.
- **Ascertainment cuts both ways.** WHO's IHR Emergency Committee report of 28 August states that
  "the geographic mapping of confirmed cases likely understates the real extent of spread because
  some affected areas remain outside government control or have insecurity limiting surveillance
  and response" (#155), and WHO's report of 6 September records that only **53.2% of the 2,480
  investigated validated suspected cases were isolated and transferred** to treatment centres
  during 31 August – 6 September (`context_summary.json` #215). If the DRC's true `A_z` is larger
  and skewed toward insecure border areas, every hazard here is too low. Conversely, an
  importation into a neighbour with weak surveillance (CAR 38%, RoC 50%, Tanzania 53%) might not
  be *detected* inside four weeks, which is what `alpha_j` represents.
- **Uganda's dashboard is stale.** `numerical_data_uganda_metadata.json` records
  `dashboard_as_of_date: 2026-07-28` and "Updated 49 days ago". The zero-event record after
  28 July rests on WHO's and Africa CDC's narrative reporting in `spread_summary.json`, not on the
  dashboard series.
- **A recovered-cases parse artefact** exists in the daily-series metadata for the anchor date
  (§1). Unused here, but it is a reminder that the fallback parser can mis-read grid cells.
- **`local_transmission` is the least well-determined quantity here.** It multiplies an already
  small importation probability by a `q_j` interval whose endpoints come from two 2015 papers on
  *Ebola virus*, not BDBV, and by a detection-lag curve `f(d)` that is a smooth structural prior.
  All nine non-Uganda neighbours round to 0.01 at every horizon; the ordering inside that rounding
  is carried by `q_j`, i.e. by readiness, and should not be over-read.
