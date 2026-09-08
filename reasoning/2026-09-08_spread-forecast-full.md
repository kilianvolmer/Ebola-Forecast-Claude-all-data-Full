# Cross-border spillover forecast — BDBV 2026 — forecast_date 2026-09-08

**Output CSV:** `/home/user/Ebola-Forecast-Claude-all-data-Full/forecasts/spread/2026-09-08_full.csv`
**Model script:** `/home/user/Ebola-Forecast-Claude-all-data-Full/reasoning/2026-09-08_spread-forecast-full_model.py`
**Self-check script:** `/home/user/Ebola-Forecast-Claude-all-data-Full/reasoning/2026-09-08_spread-forecast-full_validate.py`

- `forecast_date` = **2026-09-08** (run context, a Tuesday)
- `anchor_date` = **2026-09-05** — INSP situation report N°114, reporting day 5 Sep 2026:
  **6,604** cumulative confirmed cases, **3,175** confirmed deaths (CFR 48.1%), 61 of 151
  health zones affected across six provinces. §1
- `source_countries` = **DRC** — Uganda's outbreak was declared over on 28 July 2026. §2
- Neighbour set = **10 forecast targets** (§3); horizons `+1..+4` = **2026-09-13, 2026-09-20,
  2026-09-27, 2026-10-04** (Sundays; `days_from_anchor` **8 / 15 / 22 / 29**)
- 10 neighbours × 2 events × 4 horizons + 8 `ANY_NEIGHBOUR` rows = **88 rows**

This document forecasts **spillover risk to neighbours only**. It contains no forecast for the
DRC itself, and the DRC never appears as a `neighbour_country`.

---

## 0. Headline

| Neighbour | `imported_case` +1 / +2 / +3 / +4 | `local_transmission` +1 / +2 / +3 / +4 | +4 last run (09-01) |
|---|---|---|---|
| **Uganda** | 0.08 / 0.14 / 0.20 / **0.25** | 0.01 / 0.01 / 0.02 / 0.03 | 0.23 |
| **South Sudan** | 0.02 / 0.03 / 0.05 / **0.06** | 0.01 / 0.01 / 0.01 / 0.01 | 0.06 |
| **Rwanda** | 0.01 / 0.03 / 0.04 / **0.05** | 0.01 at every horizon | 0.05 |
| **Kenya** | 0.01 / 0.02 / 0.02 / **0.03** | 0.01 at every horizon | 0.03 |
| **Republic of the Congo** | 0.01 / 0.01 / 0.01 / **0.01** | 0.01 at every horizon | 0.01 |
| **Central African Republic** | 0.01 / 0.01 / 0.01 / **0.01** | 0.01 at every horizon | 0.01 |
| **Burundi** | 0.01 / 0.01 / 0.01 / **0.01** | 0.01 at every horizon | 0.01 |
| **Tanzania** | 0.01 / 0.01 / 0.01 / **0.01** | 0.01 at every horizon | 0.01 |
| **Zambia** | 0.01 / 0.01 / 0.01 / **0.01** | 0.01 at every horizon | 0.01 |
| **Angola** | 0.01 / 0.01 / 0.01 / **0.01** | 0.01 at every horizon | 0.01 |
| **`ANY_NEIGHBOUR`** | 0.13 / 0.23 / 0.32 / **0.39** | 0.01 / 0.01 / 0.03 / 0.05 | 0.36 |

Two-decimal rounding compresses six neighbours onto 0.01. The **unrounded** four-week
`imported_case` values, which carry the model's actual ordering, are:

| Uganda | S. Sudan | Rwanda | Kenya | RoC | CAR | Burundi | Tanzania | Zambia | Angola |
|---|---|---|---|---|---|---|---|---|---|
| 0.2535 | 0.0633 | 0.0506 | 0.0288 | 0.0144 | 0.0116 | 0.0096 | 0.0083 | 0.0053 | 0.0049 |

**The five-week fall in this series has stopped.** `ANY_NEIGHBOUR` `imported_case` +4 has gone
0.58 (08-11) → 0.52 → 0.46 → 0.36 → **0.39**, and Uganda 0.40 → 0.35 → 0.29 → 0.23 → **0.25**.
Three things reversed the direction, and none of them is a re-tuned prior:

1. **The DRC's national decline ended.** Seven-day confirmed-case counts to the anchor are
   **651 → 569 → 527 → 563** (§1). The three consecutive weekly declines that drove last week's
   cut became three declines and a 6.8% rebound.
2. **Active transmission moved back onto the Uganda border.** Logo confirmed on 3 and 4
   September (its first cases since 3 August), Rimba on 1 September, Tchomia on 2 and 3
   September, Mutwanga — *on the Kasindi–Mpondwe crossing* — on 31 August (§5).
3. **The horizon windows are one day longer.** The anchor is a Saturday, so +1 is 8 days out and
   +4 is 29 days, against 7 and 28 last week (§1).

Pushing the other way, and why the rise is small: an **eleventh consecutive week with zero
detected importation into any neighbour**, which lengthens the calibration window and lowers the
base hazard by 1.3%; and a small arithmetic correction to that window (§4).

---

## 1. Anchor, horizons and the national trajectory

`data/processed/DRC_numerical_data_daily.csv` gives **2026-09-05 → 6,604 cumulative confirmed
cases / 3,175 confirmed deaths / 1,548 recovered**.
`data/processed/DRC_numerical_data_daily_metadata.json` records that every confirmed-case and
confirmed-death value to `latest_date: 2026-09-05` now comes from the INRB-UMIE GitHub mirror of
the INSP sitrep series
(`insp_sitrep__national_cumulative_confirmed_cases__daily.csv`,
<https://raw.githubusercontent.com/INRB-UMIE/BDBV2026-Data/main/data/insp_sitrep/processed/>),
with the `insp_fallback` block pointing at **SitRep N°114 for 5 September 2026**
(<https://insp.cd/sitrep-n114-mvebdb-06-09-2026/>,
PDF <https://insp.cd/wp-content/uploads/2026/09/SitRep_MVEBDB_114_05_09_2026.pdf>).
`data/spread-summaries/spread_summary.json` (DRC country record) quotes the same report as
**6,604 confirmed cases and 3,175 confirmed deaths (CFR 48.1%)**, 82 new confirmations that day
in Ituri (49), North Kivu (31) and Haut-Uélé (2). The two agree exactly, and the column scramble
that affected the 2026-08-30 row in the previous repository sync is gone — asserted in the model
script and re-checked independently in the self-check script.

**Weekly national confirmed cases** (7-day windows ending at the anchor, from the clean CSV):

| window | cases |
|---|---|
| 2026-08-09 … 08-15 | 651 |
| 2026-08-16 … 08-22 | 569 |
| 2026-08-23 … 08-29 | 527 |
| **2026-08-30 … 09-05** | **563** |

OLS log-linear slope over the four points is **−0.05124/wk** (ratio 0.950), against −0.1077/wk
over the three weeks available last run. Damped 50% (structural prior, retained because three
declines and a rebound is not a trend and because WHO's assessment of 16 August was that the
outbreak "has not yet entered a clear declining phase"), `rho` = exp(0.5 × −0.05124) = **0.9747**.

**Independent reconciliation** (executed as assertions in the model script). The 21 daily
provincial splits quoted in `spread_summary.json` for 2026-08-16 … 2026-09-05 sum to **1,658**
against a national cumulative delta of 6,604 − 4,945 = **1,659**; the one-case gap is on
2026-08-19, where the national delta is 82 and the published provincial splits account for 81.
Each province's daily sum was additionally checked against its **own** cumulative delta taken
from its province record — Ituri 5,326 − 4,194 = **1,132**, North Kivu 1,000 − 596 = **404**,
Haut-Uélé 249 − 138 = **111** — and all three match exactly. Province split over the window:

| province | window cases | share | last run's window (08-10…08-30) |
|---|---|---|---|
| Ituri | 1,132 | 68.3% | 73.0% |
| **North Kivu** | **404** | **24.4%** | 19.8% |
| Haut-Uélé | 111 | 6.7% | 6.5% |
| Tshopo | 8 | 0.5% | 0.5% |
| Bas-Uélé | 3 | 0.2% | 0.2% |
| South Kivu | 0 | 0% | 0% |

**Horizons.** Reporting week-ending is **Sunday**: WHO's weekly external situation reports carry
"data as of" 23 Aug (report 15), 16 Aug (14), 2 Aug (12) and 26 Jul (11) — all Sundays
(`spread_summary.json`, `context_summary.json`). The anchor, 5 September, is a **Saturday**, so
the four week-endings on/after `forecast_date` 2026-09-08 are **13, 20, 27 September and
4 October**, i.e. **8, 15, 22 and 29 days from the anchor**. The model accumulates hazard day by
day over those windows rather than in whole weeks (§4), giving weeks-equivalent exposures of
1.124 / 2.081 / 3.014 / 3.923.

---

## 2. Source-country set: DRC only. Uganda is a forecast target

The task frame names DRC **and, if applicable, Uganda** as affected, and instructs that the
neighbour set be adjusted if that set changes. It has changed, and the change is complete:

| Evidence | In-repo location | Says |
|---|---|---|
| Spread summary, Uganda country record | `data/spread-summaries/spread_summary.json` | status **"ended"**, last confirmed case **2026-06-21** |
| Africa CDC executive brief No. 71, data of 27 July (published 28 July 2026) | `spread_summary.json` (Uganda), `context_summary.json` #21 | Uganda's **Ministry of Health declared the outbreak over on 28 July 2026** |
| WHO weekly external situation report 15, data as of 23 Aug 2026 | `spread_summary.json` (Uganda) | 38 consecutive days without a confirmed case since the last patient was discharged on 16 July; all contacts completed follow-up; status **controlled** |
| Africa CDC brief No. 105, data of 31 Aug 2026 | `spread_summary.json` (DRC) | "DRC is the only active outbreak setting, Uganda's outbreak having been declared over on 28 July 2026" |
| UNICEF regional preparedness sitrep No. 1 (July 2026, published 28 Aug 2026) | `flexible_summary.json` #158 | Uganda's outbreak ended 28 July and **"no confirmed cases have been reported in other neighbouring countries to date"** |
| Uganda MoH dashboard series | `data/processed/uganda/numerical_data_uganda_cases.csv` | cumulative flat at **20** from 2026-06-21 to the dashboard as-of date 2026-07-28; 15 imported, 5 local |
| Spread summary, DRC country record | `spread_summary.json` | status **"active"**, last confirmed case **2026-09-05**, 61 of 151 health zones, six provinces |

So **`source_countries` = DRC**, and **Uganda is forecast as a neighbour**: any further
laboratory-confirmed BDBV case there is a re-introduction, which is exactly the `imported_case`
event as defined. This is the sixth consecutive run on which the source set is DRC alone.

WHO's 23 August assessment is explicit that this does not make Uganda safe — "the continued high
level of transmission in neighbouring eastern Democratic Republic of the Congo means the risk of
cross-border reintroduction remains" — and the rapid risk assessment of 20 August "keeps the risk
of further spread high for the neighbouring countries sharing a land border with the Democratic
Republic of the Congo, Uganda among them" (`context_summary.json` #21, #49).

---

## 3. Neighbour set and exclusions

**Included (10).** The task's rule — the union of DRC's and Uganda's land-border neighbours,
minus the affected countries — with the affected set now `{DRC}` yields DRC's nine land
neighbours plus Kenya:

**Uganda, South Sudan, Rwanda, Kenya, Burundi, Central African Republic, Republic of the Congo,
Tanzania, Zambia, Angola.**

Uganda re-enters the set because it is no longer affected (§2). Kenya has no DRC land border and
enters only through the union with Uganda's neighbours; it is retained because (a) the task frame
names it, (b) it is the onward leg of the Northern Corridor from the outbreak zone through
Kampala to Nairobi/Mombasa, (c) WHO assessed Kenya's designated isolation units and finalised
SOPs specifically "to strengthen readiness for a potential importation event"
(`context_summary.json` #22, 12 July 2026), and (d) IOM places Kenya in its Priority 2 tier
(`flexible_summary.json` #128). **Kenya's inclusion is a structural prior**; its land channel is
modelled solely as Uganda transit at 6% of Uganda's land term.

**Excluded.**

- **France** and **Germany** — both hold laboratory-confirmed BDBV records in
  `spread_summary.json` (France: an ALIMA intensive-care physician who developed symptoms in
  flight and was confirmed at Charles de Gaulle on 24 June 2026; Germany: a US humanitarian
  logistics worker medically evacuated to Frankfurt University Hospital). Neither shares a land
  border with an affected country and both are isolated imported/medevac events, which the frame
  excludes. Neither generated a secondary case (`flexible_summary.json` #73).
- **Ethiopia** — in IOM's Priority 2 tier (#128) and the medRxiv continental importation ranking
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
2026-06-22 … 2026-09-05 inclusive = **76 days = 10.857 weeks**, zero events. A Jeffreys
`Gamma(0.5, 10.857)` posterior mean weekly hazard = 0.5 / 10.857 = **0.04605/wk** (0.05073/wk at
last week's anchor). *Correction this run:* the previous run used 76 days in the numerator of the
national-pressure term but 69 in the exposure denominator of the Jeffreys posterior; both now use
the same 76-day window, which lowers κ by about 1.3%.

That window-average hazard is scaled to current pressure by `A_recent / A_cal`, where
`A_cal` = (6,604 − 1,048) / (76/7) = **511.7 cases/wk** (the window's national average, 1,048
being the clean CSV row for 2026-06-21) and `A_recent` = **563 cases/wk** (30 Aug – 5 Sep) →
ratio **1.100**. This gives **κ = 0.050666** and a current Uganda base hazard of **0.05067/wk**.

### Forward exportation pressure

`rho` = 0.9747 (§1); the day-level factor is `rho^(1/7)` = 0.99635. Weeks-equivalent exposure to
each horizon: **1.124 / 2.081 / 3.014 / 3.923**; per-block increments 1.124 / 0.957 / 0.933 /
0.909.

### Blends against external assessments

1. **Chamla, Belizaire, Co, Jinadu, Mamadu, Atagbaza (WHO), *Lancet Infect Dis*, 25 Jun 2026**,
   doi:10.1016/S1473-3099(26)00320-8 — in-repo `flexible_summary.json` #5. 12-week importation
   probabilities Uganda 94.2%, South Sudan 69.3%, Rwanda 8.6%, Burundi 2.0% → weekly hazards
   0.2373, 0.0984, 0.00749, 0.00168. Blended in **log space at weight 0.25**. The published
   values supersede the SSRN preprint's (Uganda 79.9 / South Sudan 37.5 / Rwanda 3.0 / Burundi
   0.4), which are not used. The weight is deliberately low: that model was calibrated to 598
   cases as of 8 June, and its Uganda hazard is **5.2×** the realised zero-importation record over
   the eleven weeks since, so the empirical calibration dominates and the Lancet model contributes
   mainly **relative ordering** (it is what pulls Rwanda down from the road kernel's over-estimate
   — see §8).
2. **WHO's own importation tier**, applied as a log-space constraint at weight 0.40 on the two
   members of that tier the road kernel systematically under-sees:
   - WHO weekly external situation report, data as of 16 Aug 2026 (`context_summary.json` #49):
     "Uganda, South Sudan and the **Central African Republic** remaining at particularly high risk
     of importation given their proximity, established cross-border population movements and
     connectivity along major mobility corridors."
   - WHO IHR Emergency Committee, second meeting report, 28 Aug 2026 (`flexible_summary.json`
     #155, via <https://reliefweb.int/report/democratic-republic-congo/second-meeting-ihr-emergency-committee-epidemic-ebola-bundibugyo-virus-disease-democratic-republic-congo-meeting-report-28-august-2026>):
     "beyond possible reintroduction into Uganda, **the risk is highest for South Sudan**,
     reflecting its connectivity with the DRC"; 15 health zones identified at highest risk of
     expansion in the coming week, four of which border Uganda, South Sudan and Rwanda; and the
     explicit note that "the Central African Republic **was not included** at the time the
     modelled estimates were calculated".

   Per the task's source-precedence rule, WHO's own current assessment outranks a 25 June model
   and a static 2026-03 routing snapshot. Reference hazards are expressed as fractions of the
   model's own Uganda hazard — the only hazard in the system with an empirical calibration — at
   **0.30 for South Sudan** and **0.08 for CAR**. **Both fractions are structural priors,
   unchanged from the previous run.**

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
**6.3 days (95% CI 5.2–7.3)** (`flexible_summary.json` #22: Bongiovanni, Binetti, Colavita,
Nicastri et al., *Int J Infect Dis*, final version 6 Aug 2026 — which also records that no
documented human pre-symptomatic BDBV transmission has been reported) plus the **10–16 day**
average inter-case interval (US CDC MMWR, 11 Jun 2026; `flexible_summary.json` #49), i.e. a
generation-plus-detection interval centred near 13 days.

### Method references (web — method only; no current-outbreak figure was taken online)

| Reference | Verified this run | Used for |
|---|---|---|
| Klamser PP, Zachariae A, Maier BF, Baranov O, Jongen C, Schlosser F, Brockmann D, "Inferring country-specific import risk of diseases from the world air transportation network", *PLOS Comput Biol* 20(1):e1011775 (2024), doi:10.1371/journal.pcbi.1011775 | <https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1011775> | the effective-distance import-risk framework, and its **exit probability at a node** — a gateway's fixed throughput is shared among the origins that can reach it. `D_g` is the travel-time-weighted analogue. |
| Otsuki S, Nishiura H, "Reduced Risk of Importing Ebola Virus Disease because of Travel Restrictions in 2014", *PLOS ONE* 11(9):e0163418 (2016), doi:10.1371/journal.pone.0163418 | <https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0163418> | a hazard-based importation model on effective distance; a **75% cut in flight routes produced only a ~20% relative and <1% absolute** reduction in importation risk. This is why the exit-control multipliers `chi` and the countervailing point-of-entry terms are kept small. |
| **van Zandvoort K, Procter SR, Azam JM, Sherratt K, Davies NG, "The risk of global Ebola virus spread is low: epidemiology of Ebola disease cases outside Africa, 1976 to May 2026", *Eurosurveillance* 2026;31(24):2600508, doi:10.2807/1560-7917.ES.2026.31.24.2600508 (18 Jun 2026)** | <https://pmc.ncbi.nlm.nih.gov/articles/PMC13282593/> | **NEW this run.** A per-1,000-source-cases exportation metric: 2014–16 West Africa exported **1.7 (95% CI 0.95–2.7)** cases per 1,000 source cases before the epidemic peak and **0.46 (0.17–0.73)** after it — but for cases **outside Africa**, 20 of 24 of which were medical evacuations. The paper states that "neighbouring countries are at greatest risk of cross-border spread" while analysing only intercontinental spread, so those rates are a **lower** reference for a land neighbour. Used as the §9 external check. |
| Kramer AM, Pulliam JT, Alexander LW, Park AW, Rohani P, Drake JM, "Spatial spread of the West Africa Ebola epidemic", *R Soc Open Sci* 3(8):160294 (2016), doi:10.1098/rsos.160294 | <https://pmc.ncbi.nlm.nih.gov/articles/PMC5108957/> | generalised gravity model in which crossing an international border reduced the transmission probability **~sixfold** at equal distance and population — the second external check in §9. |
| Althaus CL, "Ebola superspreading", *Lancet Infect Dis* 2015;15(5):507-508 | (cited from prior runs) | negative-binomial dispersion `k = 0.18` (95% CI 0.10–0.26). |
| Toth DJA, Gundlapalli AV, Khader K, Pettey WBP, Rubin MA, Adler FR, Samore MH, "Estimates of Outbreak Risk from New Introductions of Ebola with Immediate and Delayed Transmission Control", *Emerg Infect Dis* 21(8):1402-1408 (2015) | <https://wwwnc.cdc.gov/eid/article/21/8/15-0170_article> | `R` = 0.3 (immediate isolation) and 2.9 (delayed) for a single introduction. |
| Rugarabamu S, George J, Mbanzulu KM, Mwanyika GO, Misinzo G, Mboera LEG, "Estimating Risk of Introduction of Ebola Virus Disease from the DRC to Tanzania", *Epidemiologia* 2022;3(1):68-80, doi:10.3390/epidemiologia3010007 | (cited from prior runs) | land/air/lake pathways all rated HIGH for Tanzania, 12 of 20 Kigoma ports unofficial — keeps Tanzania strictly above zero; but that qualitative HIGH produced **no** confirmed exportation to Tanzania across the whole 2018-2020 Nord-Kivu outbreak, which keeps it strictly low. |

---

## 5. Where transmission actually is (`A_z`), 2026-08-16 … 2026-09-05

Zone composition comes from the INSP per-zone daily breakdowns quoted in the province records of
`data/spread-summaries/spread_summary.json` (SitReps N°094–N°114). Days without a published
per-zone split are **not** allocated; the allocated composition is rescaled to each province's
observed 21-day total. **Coverage improved sharply this week** because INSP published a complete
per-zone split on every day from 31 August to 5 September:

| province | allocated / window total | coverage | last run |
|---|---|---|---|
| Ituri | 936 / 1,132 | **82.7%** | 65.7% |
| North Kivu | 355 / 404 | **87.9%** | 55.7% |
| Haut-Uélé | 111 / 111 | **100%** | 62.2% |
| Tshopo | 8 / 8 | 100% | 100% |
| Bas-Uélé | 3 / 3 | 100% | 100% |

The unallocated remainder is Ituri and North Kivu on 16, 17 and 18 August only. **The rescaling
is the only approximation in this layer.**

Rescaled top zones: Bunia 319, Nizi 172, **Katwa 154**, Mangala 140, Rwampara 128, **Butembo 91**,
**Beni 74**, Bambu 69, Komanda 65, Lita 62, Nia-Nia 58, Isiro 50, Mongbwalu 47, Musienene 33,
Wamba 30, Pawa 21.

**Days since last confirmed case at the anchor, for the border-relevant zones**
(`spread_summary.json` health-zone records):

| Zone | Faces | Last confirmed | Days | Status |
|---|---|---|---|---|
| **Logo** (Ituri) | Uganda / West Nile | 2026-09-04 | 1 | active — **first cases since 3 Aug**, on 3 and 4 Sep |
| **Tchomia** (Ituri) | Uganda / Lake Albert | 2026-09-03 | 2 | active (2 Sep ×2, 3 Sep) |
| **Rimba** (Ituri) | Uganda / Mahagi territory | 2026-09-01 | 4 | active |
| **Mutwanga** (N. Kivu) | Uganda / Kasindi–Mpondwe | 2026-08-31 | 5 | active — newly affected 21 Aug |
| **Ganga** (Bas-Uélé) | CAR / Uele axis | 2026-08-30 | 6 | active |
| **Aru** (Ituri) | Uganda **and** South Sudan | 2026-08-28 | 8 | active |
| **Boga** (Ituri) | Uganda / Ntoroko | 2026-08-24 | 12 | active |
| **Gombari** (Haut-Uélé) | South Sudan axis | 2026-08-20 | 16 | active |
| Viadana (Bas-Uélé) | CAR | 2026-08-18 | 18 | active |
| **Ariwara** (Ituri) | Uganda / Odramacaku | 2026-08-17 | 19 | active |
| Buta (Bas-Uélé) | CAR | 2026-08-12 | 24 | active |
| **Mahagi** (Ituri) | Uganda / Goli | 2026-07-27 | **40** | **silent** — two days from the 42-day threshold |
| Adja (Ituri) | Uganda / South Sudan | 2026-07-26 | 41 | silent |
| Miti-Murhesa (S. Kivu) | Rwanda / Burundi | 2026-05-29 | 99 | ended |
| **Goma** (N. Kivu) | Rwanda / Gisenyi | 2026-05-25 | **103** | ended |

What has changed since the 2026-09-01 run, and why it matters for spillover:

- **The Ituri West Nile / Lake Albert belt has re-warmed.** Last week Aru, Ariwara and Mahagi had
  one case between them in 21 days and the belt was described as cooling. **Logo has now
  confirmed on two consecutive days after a month of silence**, Rimba on 1 September and Tchomia
  three times in the window's final week. Logo and Rimba are Mahagi-territory zones; Tchomia is
  the Lake Albert boat crossing to Ntoroko (Bunia → Tchomia is **84 road-minutes**, the shortest
  epicentre-to-gateway path in the dataset).
- **North Kivu is now a quarter of the outbreak** (24.4% of window cases, up from 19.8%) and
  Katwa is the country's second-largest zone. Katwa, Butembo and Beni sit **151, 154 and 106
  road-minutes from the Mutwanga/Kasindi crossing** — the second-busiest observed Uganda gateway
  at 1,047 passengers/day — and Mutwanga itself confirmed again on 31 August.
- **Kayna is a southward step toward Rwanda.** Newly affected on 4 September, it is **149
  road-minutes from Goma**, closer than Lubero (206), Katwa (238) or Butembo (243), and is the
  nearest active zone to the Rwandan border in the whole dataset. It carries only one case, so
  its weight in `A_z` is small, but the direction is the one that matters for Rwanda.
- **Bas-Uélé has gone quiet.** No confirmed case since Ganga on 30 August — six days at the
  anchor — after the Buta → Viadana → Ganga walk of 12–24 August. The northward march toward CAR
  paused this week.
- **The Kisangani river hub re-activated.** Tshopo confirmed in Mangobo (1 Sep), Kabondo and
  Makiso-Kisangani (2 Sep), so all three urban Kisangani health zones confirmed inside six days
  after a fortnight of silence. The province still carries only 8 of the window's 1,658
  attributed cases.
- **South Kivu remains at zero** — no confirmed case since 29 May 2026 — which is the single most
  important fact for Burundi and Tanzania.

---

## 6. Gateways and channels

**Uganda gateways are observed**, from
`data/raw/bdbv2026_mobility_data/data/cross-border-movements/processed/cross_border__poe_passengers__static.csv`
(Imperial College London MRC GIDA report of 18 May 2026 citing sitreps; `retrieved_on:
2026-05-18`), asserted against the file in the script: **Kamango/Busunga 1,308 ·
Mutwanga/Mpondwe 1,047 · Mahagi/Goli 593 · Aru/Vurra 566 · Ariwara/Odramacaku 448 ·
Boga/Ntoroko Main 264 · Binza/Busanza 131** passengers/day. Tchomia (Lake Albert boat traffic to
Ntoroko) has **no PoE row** in that file and is carried at 150/day as a structural prior.
*Caveat recorded in the mirror's own README: the sitrep window behind these means is
undocumented, `n_poes` = 1 for every zone, and the means are unweighted.*

**All non-Uganda gateways are structural priors** on the same passengers/day scale, deliberately
**unchanged since the 2026-08-04 run** so that week-on-week movement is driven by the
epidemiology rather than by re-tuning priors.

**Exit-control multiplier `chi` by province of origin**, from `npi_summary.json` #13 (the
national point-of-entry / point-of-control entry, INSP reporting days 2–5 September 2026,
corroborated by Africa CDC) and `context_summary.json` #76:

| Province | `chi` | Evidence at the anchor |
|---|---|---|
| Ituri | 1.10 (unchanged) | Still **only one of the 11 strategic points of entry and control (9.1%)** operating without interruption on 2, 3, 4 and 5 Sep; Avakubi non-functional for security reasons; Nzebi, Frigo, Galay, Pont Ituri, Makoko 2, Mabakese, Bey and Foner Mambasa on strike for lack of payment; **2,581 refusals of screening and 2,998 of hand washing on 5 Sep**, driven by rumours of poisoning of the water and of the thermoflash thermometers. |
| North Kivu | 1.00 (unchanged) | Still the **highest alert yield in the country**: Mususa, Maboya and Mukulia validated and referred alerts on 3 Sep; a corpse intercepted at PK5 (Beni) on 4 Sep; two corpses at Mukulia and **a live alert validated at Foner Kasindi (Mutwanga) and referred to the Kasindi health centre on 5 Sep**. |
| South Kivu | 1.10 (unchanged) | Report completeness 55.5%; Kavimvira, Kalundu Port SNCC and Baraka still have no isolation facility. **Zero weight — no case in the window.** |
| Haut-Uélé | 1.30 (unchanged, at the ceiling) | The weakest border filter in the country: report completeness fell from 64.0% to **55.0%** by 5 Sep, when five points of entry and control (Doko, Dusu, Apodo, Aungba, Gossamu) could not transmit for lack of connection; 228 refusals of screening at Magambe. |
| Tshopo | 1.15 (unchanged) | 18 of 30 planned points of control activated on 3 and 5 Sep (60%), only 12 of 30 on 4 Sep. |
| **Bas-Uélé** | **1.20** ↓ from 1.25 | **The only `chi` change this run, and the only one with clear directional evidence.** Two new points of control were activated on 4 Sep on the **CAR-facing axis (PK3 Ango and PK5 Dakwa)**, equipped by WHO with hand-washing devices, thermoflash thermometers and leg guards; PK4 on the Kisangani road was safety-assessed and is functional 24 h a day; the province notified 6 alerts on 4 Sep and 5 on 5 Sep, all investigated and invalidated. |

**The magnitude of `chi` is a structural prior and is deliberately small.** DRC screened
97.8–98.2% of **252,000–267,000 daily crossings** in the week to the anchor and generated only
**9–10 alerts a day** (`context_summary.json` #76, `npi_summary.json` #13); Otsuki & Nishiura
(2016) put the relative importation-risk reduction achievable by travel restriction at about 20%.
Point-of-entry screening moves this forecast very little in either direction and should not be
credited with more.

**Hub channel `HUB` (structural prior, Uganda = 1.00):** Uganda 1.00 · Kenya 0.25 ·
**Republic of the Congo 0.20** ↑ · Rwanda 0.18 · South Sudan 0.14 · Tanzania 0.10 · Central
African Republic 0.10 · Zambia 0.06 · Angola 0.06 · Burundi 0.05. **One change**, evidenced in
direction only:

- **Republic of the Congo 0.18 → 0.20.** The Kisangani river hub has re-activated: Mangobo
  confirmed on 1 September and Kabondo and Makiso-Kisangani on 2 September (INSP N°110/N°111),
  so all three urban Kisangani health zones confirmed inside six days after a fortnight of
  silence. WHO's assessment of 16 August named Tshopo "and particularly the Kisangani transport
  hub" as of particular concern because of its connectivity and "the potential for
  longer-distance dissemination towards Kinshasa" (`context_summary.json` #49). The move is held
  small because the province still carries 8 of 1,658 attributed window cases, because the
  "Fleuve Congo Sans Ebola" initiative of 20 August is installing floating laboratories and
  isolation hubs at Kisangani, Mbandaka, Kwamouth and Kinshasa (`flexible_summary.json` #125),
  and because IOM reports **no positive case on any vessel arriving at Kinshasa by riverine
  route** (#78).
- **Central African Republic held at 0.10.** Bas-Uélé has reported no confirmed case since
  30 August and its CAR-facing point-of-control network was strengthened on 4 September. The
  institutional signals that justified the 0.03 → 0.10 move last run (WHO's 16 Aug top-tier
  placement, the Bangui cross-border meeting of 14–15 Aug, IOM SitRep 14) are unchanged, so the
  level is retained but not raised.
- **South Sudan held at 0.14**; Uganda, Kenya, Rwanda, Tanzania, Burundi, Zambia and Angola all
  unchanged. No new evidence moves them.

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

Countries without a published score are placed by judgment (**structural prior**):

- **Uganda 96** — the only neighbour with a demonstrated BVD detection-and-containment record
  this year (20 cases — 15 imported, 5 local — with all 836 identified contacts completing 21-day
  follow-up and none remaining under active monitoring; four activated laboratories including
  mobile laboratories at the Bwera and Arua border points; outbreak declared over 28 July). New
  corroboration this run: a published **7-1-7 Early Action Review** in *Emerging Infectious
  Diseases* 32(10), 1 September 2026, doi:10.3201/eid3210.261411
  (<https://wwwnc.cdc.gov/eid/article/32/10/26-1411_article>; `flexible_summary.json` #175) in
  which **all three timeliness targets were met** — detection in 6 days, notification in under
  1 day, early response completed in 2 days — with 2,337 persons tested across 106 districts.
  Bottlenecks named were low clinical suspicion from atypical presentation, fragmented digital
  systems, gaps in cross-border data sharing and delayed community engagement.
- **Kenya 88** — WHO assessed its designated isolation units and finalised SOPs for a potential
  importation event (12 July 2026, `context_summary.json` #22).
- **Burundi 60** — readiness gaps named among the largest on the continent alongside South Sudan
  and CAR (`flexible_summary.json` #39, medRxiv 27 Jul 2026), IOM Priority 1b (#128).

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

**IOM's operational risk tiering** (`flexible_summary.json` #128, IOM Multi-Country SitRep No. 14,
10–16 Aug 2026) is used as a cross-check on this ordering, not as an input: Priority 1a = DRC and
Uganda; **Priority 1b = Burundi, Rwanda and South Sudan**; Priority 2 = Angola, CAR, Ethiopia,
Kenya, Republic of the Congo, Tanzania and Zambia. IOM also records that the Inter-Agency
Standing Committee has activated a **system-wide scale-up** — the humanitarian system's highest
emergency activation — and that it has supported over **16.5 million health screenings at 225
points of entry and control** across affected and at-risk countries, including training 575
health workers in Rwanda.

---

## 8. Per-neighbour driver assessment

Model quantities: `Lhat` = land channel relative to Uganda, `Hhat` = hub channel relative to
Uganda, `lam0` = pre-blend weekly hazard, `lam` = final weekly hazard.

| Neighbour | `Lhat` | `Hhat` | `lam0`/wk | `lam`/wk | +4 `imported_case` |
|---|---|---|---|---|---|
| Uganda | 1.000 | 1.00 | 0.05067 | 0.07453 | 0.2535 |
| South Sudan | 0.206 | 0.14 | 0.00711 | 0.01667 | 0.0633 |
| Rwanda | 0.461 | 0.18 | 0.01599 | 0.01323 | 0.0506 |
| Kenya | 0.060 | 0.25 | 0.00744 | 0.00744 | 0.0288 |
| Republic of the Congo | 0.002 | 0.20 | 0.00369 | 0.00369 | 0.0144 |
| Central African Republic | 0.015 | 0.10 | 0.00188 | 0.00299 | 0.0116 |
| Burundi | 0.091 | 0.05 | 0.00278 | 0.00245 | 0.0096 |
| Tanzania | 0.013 | 0.10 | 0.00211 | 0.00211 | 0.0083 |
| Zambia | 0.004 | 0.06 | 0.00136 | 0.00136 | 0.0053 |
| Angola | 0.001 | 0.06 | 0.00124 | 0.00124 | 0.0049 |

### Uganda — `imported_case` +4 = **0.25** (was 0.23)

*Proximity of active transmission and days since last case.* The shortest paths from active
transmission to a Ugandan gateway are the shortest in the dataset: **Bunia → Tchomia 84 min**,
**Beni → Mutwanga/Kasindi 106 min**, Katwa/Butembo → Mutwanga 151–154 min, Bunia → Mahagi
198 min, Bunia → Aru 304 min. Bunia alone contributes **21.9%** of Uganda's land channel, Nizi
11.6%, **Katwa 9.2%**, Mangala 8.9%, Rwampara 8.4%, Butembo 5.4%. Seven zones with a Ugandan
gateway confirmed inside the window, five of them within six days of the anchor (§5).

*Realized importation precedent — the strongest evidence in the whole forecast.* Uganda is the
only neighbour that has ever recorded BDBV importation from this outbreak: **15 imported and
5 local cases, all between 15 May and 21 June 2026**, through exactly the pathways that still
exist — cross-border health-care seeking (the Kampala index case, a 59-year-old man from DRC who
sought care in Kampala and died the same day, IFRC DREF MDRUG058), Lake Albert funeral travel
(the Ntoroko alert of 20 May, `context_summary.json` #24) and long-haul trucking (the last case,
21 June, a driver on the DRC–Uganda international route, symptomatic from 15 June, who entered on
19 June and was isolated only on 20 June, #132). The INRB/Nextstrain narrative of 1 September
2026 (`flexible_summary.json` #179,
<https://nextstrain.org/narratives/ebola/bdbv/drc-uganda-2026/2026-09-01>) attributes Uganda's
cases to **multiple independent introductions from DRC with limited local transmission** across
16 sequenced samples — which is both the reason Uganda's importation hazard is the highest here
and the reason its `q` is the lowest.

*Why the number rises.* Three declining DRC weeks became three declines and a rebound; the West
Nile / Lake Albert belt that had cooled has re-warmed (Logo 1 day, Tchomia 2, Rimba 4); the
Kasindi/Mpondwe axis is heating (Mutwanga active, Foner Kasindi validating alerts on 5 Sep, Katwa
now the second-largest zone in the country); and the horizon windows are one day longer. *Why the
rise is small.* An eleventh event-free week and the 76-day calibration correction cut the base
hazard by 1.3%; Mahagi remains silent at 40 days, two days from the 42-day threshold; Uganda's
detection apparatus is demonstrably fast (7-1-7 targets all met, §7).

**0.25 implies one importation every ~13 weeks under current conditions** (final hazard 0.0745/wk) — between the
15-in-5.4-weeks initial regime and the 0-in-11-weeks recent one, and much closer to the latter.

*`local_transmission` +4 = 0.03.* 0.25 × `q` 0.175 × the ~61% chance an onward generation is both
produced and detected inside the window. Uganda's realised record supports the low `q`: of 15
importations, the 5 local cases clustered almost entirely around case 1.

### South Sudan — `imported_case` +4 = **0.06** (unchanged)

*Drivers.* The **Ariwara–Aru–Mahagi corridor** links the affected area to Uganda's West Nile
region and onward to **Eastern Equatoria State** (WHO, 26 Jul and 16 Aug, `context_summary.json`
#49). Aru sits at 0 road-minutes from the South Sudan gateway set and confirmed on 28 August;
Ariwara (19 days) is 143 minutes from Aba. Haut-Uélé's Isiro and Wamba are 282 and 402 minutes
from Dungu and remain active (Isiro confirmed on the anchor day itself). **Haut-Uélé carries the
country's weakest exit filter** (`chi` 1.30) and its report completeness fell to 55% on 5
September. WHO's IHR Emergency Committee ranks South Sudan second after Uganda (28 Aug), the
medRxiv continental ranking puts it top of the high-risk destinations with the largest readiness
gap (#39), and IOM tiers it Priority 1b. Readiness 65%.

*Why it does not rise with Uganda.* The road kernel puts South Sudan's land channel at 0.206 of
Uganda's, essentially unchanged, because the two zones that face it directly contributed one case
each in 21 days and Adja is silent at 41 days; Haut-Uélé's affected zones are 280–400 minutes
inland and its window count is flat (111 vs 111); and the Haut-Uélé zones that actually touch the
South Sudan border — **Aba, Faradje, Dungu, Doruma — remain unaffected**. The Lancet model's
69.3%/12wk (0.0984/wk) has not been borne out: **zero confirmed importations into South Sudan in
the 16 weeks of this outbreak.** The published 0.06 is the WHO-tier blend pulling the kernel's
0.0071/wk up to 0.0167/wk — it keeps South Sudan unambiguously second, as WHO requires, without
reproducing a model estimate the record has already falsified.

### Rwanda — `imported_case` +4 = **0.05** (unchanged)

*Drivers.* Rwanda has the **largest land channel after Uganda** in the raw kernel (0.461, up from
0.449), because the Goma–Gisenyi crossing is the busiest in the region (3,000/day, structural
prior) and North Kivu's rising foci feed it: Katwa contributes 13.7% of Rwanda's land channel and
Butembo 8.0%. **New this week: Kayna, newly affected on 4 September, is 149 road-minutes from
Goma** — the nearest active zone to the Rwandan border anywhere in the dataset, closer than
Lubero (206), Katwa (238) or Butembo (243).

*Countervailing and still decisive.* **Goma health zone has recorded no confirmed case since 25
May 2026** — 103 days — and WHO SitRep 15 named Goma and Lubero as the North Kivu zones with no
case during 3–23 August. Rwanda has the **highest measured readiness on the continent at 94%**,
with IOM having trained 575 Rwandan health workers in detection, IPC, surveillance and response
(#78). The Lancet model puts Rwanda at 8.6%/12wk (0.0075/wk), well below the kernel, and pulls it
down. Net: held at 0.05, with Kayna logged as the leading indicator to watch (§10).

*Stated limitation.* The static 2026-03 OSRM snapshot does not know that the Butembo–Goma RN2
axis runs through conflict-constrained territory (`flexible_summary.json` #98, #122 quantify
ACLED armed-group violence in the outbreak provinces). The kernel therefore **over-states**
Rwanda's land channel, and the Lancet blend is doing the corrective work.

### Kenya — `imported_case` +4 = **0.03** (unchanged)

No DRC land border. All of Kenya's exposure is second-order: the Uganda transit corridor (6% of
Uganda's land term, a structural prior) plus the largest non-Uganda hub term (0.25) for the
Nairobi air hub, which `flexible_summary.json` #16 names among the airline-mediated importation
gateways. WHO assessed Kenya's isolation units and finalised SOPs on 12 July; IOM tiers it
Priority 2; the medRxiv continental ranking places Kenya among the high-risk destinations largely
through air connectivity (#39). Tracks Uganda, since Uganda's hazard is its input.

### Republic of the Congo — `imported_case` +4 = **0.01** (unrounded 0.0144; was 0.0118)

Essentially no land channel (`Lhat` 0.002 — Makiso-Kisangani is **2,516 road-minutes** from
Kinshasa, so the road is not the corridor). All the risk is the **Congo River**: Kisangani
downstream to Kinshasa and across to Brazzaville, which the hub term at 0.20 represents. Raised
from 0.18 this run because all three urban Kisangani health zones confirmed within six days
(§6), and because WHO's 16 August assessment singled out the Kisangani transport hub for
longer-distance dissemination towards Kinshasa. Countervailing: only 8 of 1,658 attributed window
cases; the "Fleuve Congo Sans Ebola" river-corridor initiative (US$9m, floating mobile
laboratories and isolation hubs at Kisangani, Mbandaka, Kwamouth and Kinshasa; #125); IOM
reporting no positive case on any vessel arriving at Kinshasa by riverine route, with 200-
passenger vessel alerts investigated and cleared (#78); and readiness 50%. **Now the highest of
the six neighbours that round to 0.01.**

### Central African Republic — `imported_case` +4 = **0.01** (unrounded 0.0116; was 0.0106)

The only neighbour in **WHO's top importation tier** that the road kernel barely sees
(`Lhat` 0.015). What is real: Bas-Uélé holds three affected health zones, and **Ganga is 390
road-minutes from the Bili (Bas-Uélé) crossing** — the shortest active-zone-to-CAR distance in the
country, against 1,258–1,386 minutes from the Ituri epicentre; Isiro contributes 11.2% of CAR's
land channel, the largest non-Ituri share of any neighbour's. Against that, and why CAR is held
rather than raised: **Bas-Uélé has confirmed nothing since 30 August**, its CAR-facing
point-of-control network gained two new sites on 4 September (PK3 **Ango**, PK5 Dakwa), the IHR
EC explicitly noted CAR was not in WHO's modelled estimates, and IOM tiers it only Priority 2.
CAR carries the **lowest readiness score measured anywhere (38%)**, which is why it has the
lowest `alpha` (0.65) and the highest `q` (0.373) in the set — an importation there is the least
likely to be caught and the most likely to seed onward transmission. Mitigating: the Obo mobile
laboratory and the Bangui framework of 14–15 August, at which CAR, DRC, RoC, South Sudan and
Uganda identified priority risk corridors (`flexible_summary.json` #124;
<https://reliefweb.int/report/central-african-republic/central-african-republic-hosts-cross-border-consultation-risk-bundibugyo-virus-disease>,
14 Aug 2026, and the WHO Director-General's remarks of 17 Aug 2026).

### Burundi — `imported_case` +4 = **0.01** (unrounded 0.0096)

Land channel 0.091 via the Uvira crossing (structural prior 1,200/day), but **South Kivu has
recorded zero cases since 29 May 2026** (`spread_summary.json`, Miti-Murhesa "ended", 99 days at
the anchor), so the nearest active transmission to Uvira is Katwa at **489 road-minutes**. IOM
Priority 1b and readiness gaps named among the largest on the continent, and the Kavimvira point
of entry still has no isolation facility — but the Lancet model's 2.0%/12wk is the lowest it
assigns to any of the four countries it covers, and it pulls Burundi down further.

### Tanzania — `imported_case` +4 = **0.01** (unrounded 0.0083)

Rugarabamu et al. (2022) rate land, lake and air pathways all HIGH, with 12 of 20 Kigoma ports
unofficial and minimal screening — which is why Tanzania is kept strictly above zero. But that
same qualitative HIGH produced **no confirmed exportation to Tanzania across the entire 2018-2020
Nord-Kivu outbreak**, Katwa is 489 road-minutes from Uvira and 1,118 from Kalemie, South Kivu is at zero, and Tanzania has completed a repeat readiness assessment (53%).
Strictly low.

### Zambia (0.0053) and Angola (0.0049) — both **0.01**

Negligible land channels (0.004 and 0.001): every gateway (Sakania, Kasenga, Pweto, Kilwa;
Lukula, Muanda, Kahemba, Kasongo Lunda) is on the far side of the country from all six affected
provinces. Both completed repeat readiness assessments (Zambia 70%, Angola 64%) and both sit in
IOM's Priority 2 tier. They are the floor of the published set and are held at 0.01 rather than
0.00 because four weeks is long enough for a single long-range traveller and because the DRC's
own internal spread to Tshopo and Bas-Uélé shows the outbreak *is* moving westward along
transport corridors.

---

## 9. `ANY_NEIGHBOUR` and external checks

`ANY_NEIGHBOUR = 1 − Π_j (1 − p_j)` over the ten neighbours, computed on the **unrounded** values,
then clipped into `[max_j p_j, Σ_j p_j]` of the **published** rows and re-enforced to be
non-decreasing and ≤ its own `imported_case` counterpart.

**The independence assumption is explicit and is an approximation.** It is wrong in the
conservative direction for a regional surge — a further deterioration in eastern DRC would raise
every neighbour's hazard at once, so the true joint probability is *lower* than the independent
product implies. It is also wrong the other way for the Uganda→Kenya pair, which shares the
Northern Corridor by construction. Because Uganda dominates the product (0.25 of the 0.39 at +4),
the aggregate is close to Uganda's own probability plus a modest increment, and the bounds
`max_i p_i ≤ ANY ≤ Σ_i p_i` hold at every event × horizon (verified in the self-check script).

| | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| `imported_case`: max / **ANY** / sum | 0.08 / **0.13** / 0.18 | 0.14 / **0.23** / 0.28 | 0.20 / **0.32** / 0.37 | 0.25 / **0.39** / 0.45 |
| `local_transmission`: max / **ANY** / sum | 0.01 / **0.01** / 0.10 | 0.01 / **0.01** / 0.10 | 0.02 / **0.03** / 0.11 | 0.03 / **0.05** / 0.12 |

### Check 1 — exportation rate per 1,000 source cases (new this run)

van Zandvoort et al. (*Eurosurveillance* 2026;31(24):2600508, 18 Jun 2026) estimate that the
2014–16 West Africa epidemic exported **1.7 (0.95–2.7)** cases per 1,000 source cases before the
peak and **0.46 (0.17–0.73)** after it — for cases **outside Africa**, 20 of 24 of which were
medical evacuations, while stating that "neighbouring countries are at greatest risk of
cross-border spread". Those rates are therefore a *lower* reference for land neighbours.

| Rate | Value |
|---|---|
| **This model**, summed over all 10 neighbours at the anchor | **0.22** per 1,000 source cases per week |
| This outbreak, realised phase 1 (15 May – 21 Jun 2026): 15 Ugandan importations / ~1,040 DRC source cases | **14.4** per 1,000 |
| This outbreak, realised phase 2 (22 Jun – 5 Sep 2026): 0 importations / 5,556 DRC source cases, Jeffreys | **≤ 0.09** per 1,000 |
| van Zandvoort out-of-Africa, pre-peak / post-peak | 1.7 / 0.46 per 1,000 |

The model sits **between the two realised regimes of this outbreak** and just below the
out-of-Africa post-peak benchmark. That is the intended position: the phase-1 rate is 160× the
phase-2 rate, the calibration is anchored on phase 2, and the model adds a modest allowance
above the bare zero-event posterior. The **phase-1 / phase-2 gap is the single largest source of
uncertainty in this forecast** (§11).

### Check 2 — the international-border penalty

Kramer et al. (2016) fitted an international border as an **~6-fold** reduction in spatial-spread
probability at equal distance and population. The DRC outbreak reached **six new health zones in
the 21-day window** (Viadana 18 Aug, Mutwanga 21 Aug, Ganga 24 Aug, Biena and Manguredjipa 26
Aug, Kayna 4 Sep) out of the 90 still-unaffected zones of the six affected provinces — 0.0222/wk
per zone. Uganda's modelled hazard spread over all 146 Ugandan districts is 0.00051/wk/district
(a **44×** penalty); spread over its ~15 DRC-border districts it is 0.00497/wk/district (a
**4.5×** penalty). Kramer's 6× lies between the two, so the check **brackets** the model's level
rather than indicting it.

---

## 10. Leading indicators to watch

Ordered by how much they would move these numbers.

1. **Any confirmed case in a Ugandan district.** Uganda's outbreak is over; a single confirmed
   case there resolves the largest term in `ANY_NEIGHBOUR` outright. Watch the two mobile
   laboratories at Bwera and Arua and the digital Passenger Locator Form alerts.
2. **Logo, Rimba and Tchomia.** Logo's return on 3–4 September after a month of silence is the
   week's clearest upside signal for both Uganda and South Sudan. A third consecutive Logo week,
   or an end to **Mahagi's 40-day silence** (Goli, 593 passengers/day) two days before its 42-day
   threshold, would re-load the West Nile belt.
3. **The Kasindi/Mpondwe axis.** Mutwanga confirmed again on 31 August *on the crossing*, and
   Foner Kasindi validated and referred a live alert on 5 September. If Mutwanga's two cases
   become a cluster, or Katwa/Butembo/Beni keep rising, Uganda's land channel re-loads through the
   second-busiest observed gateway (1,047/day).
4. **Kayna and the RN2 southward.** Kayna became affected on 4 September at 149 road-minutes from
   Goma — nearer the Rwandan border than any other active zone. A second Kayna case, or a first in
   Rutshuru, Kirotshe or Goma, is the trigger to raise Rwanda; Goma's 103-day silence is currently
   the only thing holding Rwanda's large land channel down.
5. **The Kisangani river corridor.** Three urban Kisangani zones confirmed inside six days after a
   fortnight of silence. A cluster in Makiso-Kisangani, or a positive case on a downstream vessel,
   is the trigger to raise the Republic of the Congo again (and, via the Ubangi, CAR).
6. **Bas-Uélé's northward walk.** Paused since 30 August. A fourth zone closer to
   Bondo/Monga/Bili would put active transmission inside 300 road-minutes of CAR and would
   justify raising CAR's hub term.
7. **Haut-Uélé's point-of-control collapse.** Report completeness fell from 64% to 55% by
   5 September with five sites unable to transmit for lack of connection. Restoration would lower
   `chi`; further deterioration would raise both the South Sudan and CAR channels.
8. **The national trajectory.** 651 → 569 → 527 → **563**. A second consecutive rising week would
   justify removing the 50% damping in the upward direction; a resumption of decline would undo
   this week's increase.
9. **Screening refusals in Ituri.** 2,581 refusals of screening and 2,998 of hand washing on
   5 September alone, driven by rumours that the water and the thermoflash thermometers are
   poisoned. If refusals scale with the poisoning rumour, Ituri's `chi` would have to rise.

---

## 11. Key uncertainties

**Structural priors — quantities not derived from evidence, listed so they can be attacked:**

- All **non-Uganda gateway throughputs** `s_g`, and Uganda's Tchomia gateway (150/day). Only the
  seven Uganda PoE values are observed. Goma at 3,000/day is the single most influential of these
  and drives Rwanda's land channel.
- The **hub channel `HUB`** for every neighbour — the entire representation of air, river and
  regional trunk-road travel. Only the *direction* of this run's single change (Republic of the
  Congo 0.18 → 0.20) is evidenced.
- **`phi` = 0.50**, the land/hub split of the Uganda hazard; **`tau` = 450 min**, the kernel
  decay; **Kenya transit at 6%**.
- The **`chi` magnitudes** (1.00–1.30) and the **50% damping** of the forward growth ratio.
- The **WHO-tier reference fractions** (South Sudan 0.30, CAR 0.08 of Uganda's hazard) and the
  blend weights (Lancet 0.25, tier 0.40).
- **Readiness scores for Uganda (96), Kenya (88) and Burundi (60)**, which WHO did not publish.
- **Kenya's inclusion** in the neighbour set at all.

**Data and model limitations:**

- **The phase-1 / phase-2 exportation gap is unexplained.** Uganda absorbed 15 importations while
  the DRC accumulated ~1,040 confirmed cases, then none while it accumulated 5,556 more — a 160×
  change in the realised rate. Candidate explanations (early travellers with pre-existing Uganda
  ties moving before the response scaled; 252,000–324,000 daily crossings now screened at
  97.8–98.6%; the West Nile belt cooling through August; reduced ascertainment in Uganda after
  the end-of-outbreak declaration) are not separable from the in-repo evidence. **The whole
  calibration rests on the assumption that phase 2 is the current regime.** If phase 1's
  conditions returned, every number here would be far too low.
- **Zone composition covers 82.7% of Ituri and 87.9% of North Kivu** (Haut-Uélé, Tshopo and
  Bas-Uélé are complete). The unallocated remainder — 16, 17 and 18 August only — is rescaled
  proportionally, which assumes the days INSP published a per-zone split are representative of the
  days it did not. Coverage is much better than last run's 65.7% / 55.7%.
- **One national case on 2026-08-19 is unattributed** to any province in the published splits
  (national delta 82, provincial splits 81). Immaterial at 0.06% of the window.
- **The OSRM matrix is a static March 2026 routing snapshot** with no knowledge of conflict
  closures, seasonal impassability or the Butembo–Goma security situation. It over-states Rwanda's
  land channel (§8) and probably others. It is also the wrong instrument for the two channels that
  matter most for RoC and CAR — the Congo and Ubangi/Uele rivers — which is why those neighbours
  are carried almost entirely on the hub term.
- **The mobility mirror is stale for cross-border purposes.** The PoE means date from 18 May 2026
  with an undocumented observation window; the IDP matrices end 2025-12-22, before this outbreak;
  the Flowminder short-trip layers end 8 June 2026 and are not origin-specific (all origin rows
  repeat one cohort profile), so they cannot parameterise directed coupling. Kilo — the 4th-ranked
  short-trip destination at 7.35% — is dropped entirely in canonicalisation. **No mobility layer
  in the repository post-dates 8 June 2026.** IOM's DTM now publishes a weekly Ituri population
  flow monitoring dashboard (week 35 on 4 September 2026, `flexible_summary.json` #185), but it is
  not mirrored in this repository and was not used.
- **The calibration rests on a single country's zero-event record.** A Jeffreys
  `Gamma(0.5, 10.857)` posterior over 76 event-free days is weakly informative, and it assumes
  Uganda's land exposure per national confirmed case has been roughly constant across the window.
  §8 argues the re-warming of the West Nile belt and the heating of the Kasindi axis roughly
  offset the earlier cooling, but that is a judgment, not a measurement.
- **Ascertainment cuts both ways.** WHO's IHR Emergency Committee report of 28 August states that
  "the geographic mapping of confirmed cases likely understates the real extent of spread because
  some affected areas remain outside government control or have insecurity limiting surveillance
  and response" (`flexible_summary.json` #155). If the DRC's true `A_z` is larger and skewed
  toward insecure border areas, every hazard here is too low. Conversely, an importation into a
  neighbour with weak surveillance (CAR 38%, RoC 50%, Tanzania 53%) might not be *detected* inside
  four weeks, which is what `alpha_j` represents.
- **Uganda's dashboard is stale.** `numerical_data_uganda_metadata.json` records
  `dashboard_as_of_date: 2026-07-28` and "Updated 42 days ago". The zero-event record after
  28 July rests on WHO's and Africa CDC's narrative reporting in `spread_summary.json`, not on the
  dashboard series.
- **`local_transmission` is the least well-determined quantity here.** It multiplies an already
  small importation probability by a `q_j` interval whose endpoints come from two 2015 papers on
  *Ebola virus*, not BDBV, and by a detection-lag curve `f(d)` that is a smooth structural prior.
  All ten neighbours except Uganda round to 0.01 at every horizon; the ordering inside that
  rounding is carried by `q_j`, i.e. by readiness, and should not be over-read.
