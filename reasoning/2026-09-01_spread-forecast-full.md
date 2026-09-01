# Cross-border spillover forecast — BDBV 2026 — forecast_date 2026-09-01

**Output CSV:** `/home/user/Ebola-Forecast-Claude-all-data-Full/forecasts/spread/2026-09-01_full.csv`
**Model script:** `/home/user/Ebola-Forecast-Claude-all-data-Full/reasoning/2026-09-01_spread-forecast-full_model.py`
**Self-check script:** `/home/user/Ebola-Forecast-Claude-all-data-Full/reasoning/2026-09-01_spread-forecast-full_validate.py`

- `forecast_date` = **2026-09-01** (run context, a Tuesday)
- `anchor_date` = **2026-08-30** — INSP situation report N°108, reporting day 30 Aug 2026:
  **6,100** cumulative confirmed cases, **2,950** confirmed deaths (CFR 48.4%), 60 of 151 health
  zones affected across six provinces. §1.
- `source_countries` = **DRC** — Uganda's outbreak has been declared over. §2.
- Neighbour set = **10 forecast targets** (§3); horizons `+1..+4` = **2026-09-06, 2026-09-13,
  2026-09-20, 2026-09-27** (Sundays; `days_from_anchor` 7 / 14 / 21 / 28)
- 10 neighbours × 2 events × 4 horizons + 8 `ANY_NEIGHBOUR` rows = **88 rows**

This document forecasts **spillover risk to neighbours only**. It contains no forecast for the
DRC itself, and the DRC never appears as a `neighbour_country`.

---

## 0. Headline

| Neighbour | `imported_case` +1 / +2 / +3 / +4 | `local_transmission` +1 / +2 / +3 / +4 | +4 last run (08-25) |
|---|---|---|---|
| **Uganda** | 0.07 / 0.13 / 0.18 / **0.23** | 0.01 / 0.01 / 0.01 / 0.02 | 0.29 |
| **South Sudan** | 0.02 / 0.03 / 0.04 / **0.06** | 0.01 / 0.01 / 0.01 / 0.01 | 0.11 |
| **Rwanda** | 0.01 / 0.02 / 0.04 / **0.05** | 0.01 / 0.01 / 0.01 / 0.01 | 0.05 |
| **Kenya** | 0.01 / 0.01 / 0.02 / **0.03** | 0.01 / 0.01 / 0.01 / 0.01 | 0.04 |
| **Republic of the Congo** | 0.01 / 0.01 / 0.01 / **0.01** | 0.01 at every horizon | 0.02 |
| **Central African Republic** | 0.01 / 0.01 / 0.01 / **0.01** | 0.01 at every horizon | 0.02 |
| **Burundi** | 0.01 / 0.01 / 0.01 / **0.01** | 0.01 at every horizon | 0.01 |
| **Tanzania** | 0.01 / 0.01 / 0.01 / **0.01** | 0.01 at every horizon | 0.01 |
| **Zambia** | 0.01 / 0.01 / 0.01 / **0.01** | 0.01 at every horizon | 0.01 |
| **Angola** | 0.01 / 0.01 / 0.01 / **0.01** | 0.01 at every horizon | 0.01 |
| **`ANY_NEIGHBOUR`** | 0.11 / 0.21 / 0.29 / **0.36** | 0.01 / 0.01 / 0.03 / 0.05 | 0.46 |

Two-decimal rounding compresses six neighbours onto 0.01. The **unrounded** four-week
`imported_case` values, which carry the model's actual ordering, are:

| Uganda | S. Sudan | Rwanda | Kenya | RoC | CAR | Burundi | Tanzania | Zambia | Angola |
|---|---|---|---|---|---|---|---|---|---|
| 0.2332 | 0.0579 | 0.0454 | 0.0263 | 0.0118 | 0.0106 | 0.0086 | 0.0075 | 0.0049 | 0.0044 |

The series continues to fall: `ANY_NEIGHBOUR` `imported_case` +4 has gone 0.52 (2026-08-18)
→ 0.46 (2026-08-25) → **0.36**, and Uganda 0.35 → 0.29 → **0.23**. Three things drive that
this week and none of them is a re-tuned prior: another zero-importation week lengthens the
calibration window, the DRC's national weekly case count fell for a third consecutive week,
and WHO formally declared Uganda's outbreak over on 25 August after 42 days without a case.

---

## 1. Anchor, and the daily-CSV column scramble

`data/processed/DRC_numerical_data_daily.csv` carries, on the row labelled **2026-08-30**,
`national_cumulative_confirmed_cases` = **39** and `national_cumulative_recovered_cases` =
**6100**. `data/processed/DRC_numerical_data_daily_metadata.json` records exactly those two
values in its `insp_fallback` block, sourced from
<https://insp.cd/sitrep-n108-mvebdb-30-08-2026/> (SitRep N°108, PDF
<https://insp.cd/wp-content/uploads/2026/08/SitRep_MVEBDB_108_30_08_2026.pdf>), and lists
`national_cumulative_confirmed_deaths` among its `missing_columns` — the fallback grid parser
mis-assigned the columns. `data/spread-summaries/spread_summary.json` (DRC country record)
quotes the same report as **6,100 cumulative confirmed cases and 2,950 confirmed deaths (CFR
48.4%)**, 59 new confirmed cases that day in Ituri (44), North Kivu (8), Haut-Uélé (6) and
Bas-Uélé (1). So **6,100 is the case cumulative** and 39 is not a cumulative figure at all.
The same scramble affects 2026-08-29, -27, -23, -21 and -12/13/14. The clean GitHub-sourced
series (metadata `github`, `latest_date` 2026-08-28) independently gives 5,945 / 2,862 /
1,327 / 896 for 2026-08-28, matching INSP N°106 in the spread summary exactly.

**Independent reconciliation (executed as an assertion in the model script).** The 21 daily
provincial new-case splits quoted in `spread_summary.json` for 2026-08-10 … 2026-08-30 sum to
**1,719**, and 6,100 − 4,381 (the clean CSV row for 2026-08-09) = **1,719** exactly. Province
split over that window: **Ituri 1,255 (73.0%), North Kivu 341 (19.8%), Haut-Uélé 111 (6.5%),
Tshopo 8, Bas-Uélé 4, South Kivu 0.**

Weekly national confirmed cases to the anchor: **10–16 Aug 640, 17–23 Aug 563, 24–30 Aug 516**
(differences of INSP cumulatives 4,381 → 5,021 → 5,584 → 6,100). Third consecutive weekly
decline; log-linear slope −0.1077/wk (ratio 0.898).

Reporting week-ending is **Sunday**: WHO's weekly external situation reports carry "data as of"
16 Aug 2026 (report 14), 2 Aug (report 12) and 26 Jul (report 11) — all Sundays. The anchor
itself, 30 August, is a Sunday. Horizons are therefore the next four Sundays on/after
2026-09-01: 09-06, 09-13, 09-20, 09-27.

---

## 2. Source-country set: DRC only. Uganda is now a forecast target.

The task frame names DRC **and Uganda** as affected and instructs that the neighbour set be
adjusted if that set changes. It has changed, and this week the change is complete rather than
pending:

| Evidence | In-repo location | Says |
|---|---|---|
| Spread summary, Uganda country record | `data/spread-summaries/spread_summary.json` | status **"ended"**, last confirmed case **2026-06-21** |
| Africa CDC executive brief, data of 27 July (published 28 July 2026) | `context_summary.json` #21 | Uganda's **Ministry of Health declared the outbreak over on 28 July 2026** |
| ECDC Communicable Disease Threats Report, week 35 (22–28 Aug 2026) | `flexible_summary.json` #164 | "on 25 August **WHO declared the end of the outbreak** following 42 days without a new confirmed case" |
| WHO, data as of 16 Aug 2026 | `context_summary.json` #21 | Uganda had 31 consecutive days without a new confirmed case; all contacts completed follow-up |
| Uganda MoH dashboard series | `data/processed/uganda/numerical_data_uganda_cases.csv` | cumulative flat at **20** from 2026-06-21 to the dashboard as-of date 2026-07-28; 15 imported, 5 local |
| Spread summary, DRC country record | `spread_summary.json` | status **"active"**, last confirmed case **2026-08-30**, 60 of 151 health zones, six provinces |

`flexible_summary.json` #164 also records a **date discrepancy** between ECDC (last case 21 June)
and the WHO IHR Emergency Committee report of 28 August ("no new cases detected since 16 July
2026", which is the *discharge* date of the last patient). Both are authoritative; the
explicitly case-based **21 June 2026** is retained, consistent with the in-repo Uganda case
series, and it is the conservative (longer-hazard-window) choice.

So **`source_countries` = DRC**, and **Uganda is forecast as a neighbour**: any further
laboratory-confirmed BDBV case there is a re-introduction, i.e. exactly the `imported_case`
event as defined. This is the fifth consecutive run on which the source set is DRC alone.

---

## 3. Neighbour set and exclusions

**Included (10).** DRC's nine land-border neighbours — **Republic of the Congo, Central African
Republic, South Sudan, Uganda, Rwanda, Burundi, Tanzania, Zambia, Angola** — plus **Kenya**.

Kenya has no DRC land border. It is retained because (a) the task frame names it, (b) it is
Uganda's land neighbour and the onward leg of the Northern Corridor from the outbreak zone
through Kampala to Nairobi/Mombasa, and (c) WHO assessed Kenya's designated isolation units and
finalised SOPs specifically "to strengthen readiness for a potential importation event"
(`context_summary.json` #159, 12 July 2026), while IOM places Kenya in its Priority 2 tier
(`flexible_summary.json` #128). **Kenya's inclusion is a structural prior**; its land channel is
modelled solely as Uganda transit at 6% of Uganda's land term.

**Excluded.** **France** and **Germany** — both hold laboratory-confirmed BDBV records in
`spread_summary.json` (France: an ALIMA intensive-care physician who developed symptoms in
flight and was confirmed at Charles de Gaulle on 24 June 2026; Germany: a US humanitarian
logistics worker medically evacuated to Frankfurt University Hospital) — but neither shares a
land border, and the frame excludes isolated imported/medevac cases without border adjacency.
**Ethiopia** appears in IOM's Priority 2 tier (#128) and in the medRxiv continental
importation ranking (#39) but shares no land border with DRC or Uganda, so it is excluded.

Static border geography was used only to enumerate this set. Every risk-relevant quantity below
is either evidence-based or explicitly labelled a structural prior.

---

## 4. Method

A **force-of-importation survival model with an effective-distance kernel**, applied per
neighbour per week:

```
lambda_j(week i) = kappa * alpha_j * [ (1-phi)*Lhat_j + phi*Hhat_j ] * w_i
P_imported_j(+k) = 1 - exp( - sum_{i<=k} lambda_j(i) )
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
through gateway `g` (§6); `D_g` is the gateway's travel-time-weighted catchment — the
denominator that stops a busy border post from being credited to every origin at once.

**Hub channel `H_j`** — long-range travel out of the affected region (regional trunk road, air,
river), a structural prior normalised to Uganda = 1.00 (§6). `phi` = 0.50 splits the Uganda
hazard evenly between the two channels.

**`alpha_j`** — a *relative* ascertainment multiplier, Uganda = 1.00 **by construction** (κ is
calibrated on Uganda, so α_Uganda must be 1 to avoid double counting), the rest placed from the
WHO Q3-2026 readiness scores (§7).

### Calibration of κ

Uganda has detected **no importation since 21 June 2026** — 2026-06-22 … 2026-08-30 =
**69 days = 9.857 weeks**, zero events. Jeffreys `Gamma(0.5, 9.857)` posterior mean weekly
hazard = 0.5 / 9.857 = **0.05073/wk** (0.05645/wk at last week's anchor, −10%). That
window-average hazard is scaled to current pressure by `A_recent / A_cal` where `A_cal` = 505.2
cases/wk (the window's national average, (6,100 − 1,048)/10.0 wk, the 1,048 being the clean CSV
row for 2026-06-21) and `A_recent` = 516 cases/wk (24–30 Aug) → ratio **1.021**. This gives
κ = 0.051809 and a current Uganda base hazard of **0.05181/wk**.

### Forward exportation pressure

Log-linear slope over the three weekly counts (640, 563, 516) is −0.1077/wk. **Damped by 50%**
(structural prior, because three noisy weeks is a short base and WHO's assessment of 16 August
was that the outbreak "has not yet entered a clear declining phase") →
`rho` = exp(0.5 × −0.1077) = **0.9476**; `w_i = rho^i` = 0.948 / 0.898 / 0.851 / 0.806.

### Blends against external assessments

1. **Chamla, Belizaire, Co, Jinadu, Mamadu, Atagbaza (WHO), *Lancet Infect Dis*, 25 Jun 2026**,
   doi:10.1016/S1473-3099(26)00320-8 — in-repo `flexible_summary.json` #5. 12-week importation
   probabilities Uganda 94.2%, South Sudan 69.3%, Rwanda 8.6%, Burundi 2.0% → weekly hazards
   0.2373, 0.0984, 0.00749, 0.00168. Blended in **log space at weight 0.25**. The published
   values supersede the SSRN preprint's. The weight is deliberately low: the model was
   calibrated to 598 cases as of 8 June, and its Uganda hazard is 4.7× the realised
   zero-importation record over the ten weeks since, so the empirical calibration dominates and
   the Lancet contributes mainly **relative ordering** (it is what pulls Rwanda down from the
   road kernel's over-estimate — see §8).
2. **WHO's own importation tier**, applied as a log-space constraint at weight 0.40 on the two
   members of that tier the road kernel systematically under-sees:
   - WHO weekly external situation report, data as of 16 Aug 2026 (`context_summary.json` #49,
     #193): "Uganda, South Sudan and the **Central African Republic** remaining at particularly
     high risk of importation given their proximity, established cross-border population
     movements and connectivity along major mobility corridors."
   - WHO IHR Emergency Committee, second meeting report, 28 Aug 2026 (`flexible_summary.json`
     #155): "beyond possible reintroduction into Uganda, **the risk is highest for South
     Sudan**, reflecting its connectivity with the DRC"; 15 health zones identified at highest
     risk of expansion in the coming week, four of which border Uganda, South Sudan and Rwanda;
     and the explicit note that "the Central African Republic **was not included** at the time
     the modelled estimates were calculated".

   Per the task's source-precedence rule, WHO's own current assessment outranks a 25 June model
   and a static 2026-03 routing snapshot. Reference hazards are expressed as fractions of the
   model's own Uganda hazard — the only hazard in the system with an empirical calibration —
   at **0.30 for South Sudan** (second, clearly below Uganda and clearly above every other
   neighbour, as WHO's ordering requires) and **0.08 for CAR** (in the tier but below South
   Sudan, as the IHR EC's exclusion note and IOM's Priority 2 tiering require). **Both
   fractions are structural priors.**

### Local transmission

```
P_local_j(k) = 1 - prod_{i<=k} ( 1 - lambda_j(i) * q_j * f(k-i+1) )
```

`q_j` = P(≥1 secondary case | one detected introduction), constrained to the
negative-binomial interval **[0.162, 0.400]** implied by the Ebola-specific dispersion
`k = 0.18` (Althaus 2015) with `R = 0.3` (immediate isolation) and `R = 2.9` (delayed
recognition) from Toth et al. 2015: `1 − (1 + R/k)^(−k)` — computed and asserted in the script,
not quoted. Placed inside that interval by the WHO Q3-2026 readiness score (§7).

`f(d) = [0.05, 0.35, 0.72, 0.90]` — the probability that ≥1 onward generation has occurred
**and been detected** `d` weeks after the importation week, from the BDBV mean incubation
period of **6.3 days (95% CI 5.2–7.3)** (`flexible_summary.json` #22: Bongiovanni, Binetti,
Colavita, Nicastri et al., *Int J Infect Dis*, final version 6 Aug 2026 — which also records
that no documented human pre-symptomatic BDBV transmission has been reported) plus the **10–16
day** average inter-case interval (US CDC MMWR, 11 Jun 2026; `flexible_summary.json` #49), i.e.
a generation-plus-detection interval centred near 13 days.

### Method references (web — method only; no current-outbreak figure was taken online)

| Reference | Verified this run | Used for |
|---|---|---|
| Klamser PP, Zachariae A, Maier BF, Baranov O, Jongen C, Schlosser F, Brockmann D, "Inferring country-specific import risk of diseases from the world air transportation network", *PLOS Comput Biol* 20(1):e1011775 (2024), doi:10.1371/journal.pcbi.1011775 | <https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1011775> | the effective-distance import-risk framework, and its **exit probability at a node** — a gateway's fixed throughput is shared among the origins that can reach it. `D_g` is the travel-time-weighted analogue. |
| Otsuki S, Nishiura H, "Reduced Risk of Importing Ebola Virus Disease because of Travel Restrictions in 2014", *PLOS ONE* 11(9):e0163418 (2016), doi:10.1371/journal.pone.0163418 | <https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0163418> | a hazard-based importation model on effective distance; a **75% cut in flight routes produced only a ~20% relative and <1% absolute** reduction in importation risk. This is why the exit-control multipliers `chi` and the countervailing point-of-entry terms are kept small. |
| Kramer AM, Pulliam JT, Alexander LW, Park AW, Rohani P, Drake JM, "Spatial spread of the West Africa Ebola epidemic", *R Soc Open Sci* 3(8):160294 (2016), doi:10.1098/rsos.160294 | <https://pmc.ncbi.nlm.nih.gov/articles/PMC5108957/> | generalised gravity model in which crossing an international border reduced the transmission probability **~sixfold** at equal distance and population — the external sanity check in §9. |
| Althaus CL, "Ebola superspreading", *Lancet Infect Dis* 2015;15(5):507-508 | (cited from the prior run) | negative-binomial dispersion `k = 0.18` (95% CI 0.10–0.26). |
| Toth DJA, Gundlapalli AV, Khader K, Pettey WBP, Rubin MA, Adler FR, Samore MH, "Estimates of Outbreak Risk from New Introductions of Ebola with Immediate and Delayed Transmission Control", *Emerg Infect Dis* 21(8):1402-1408 (2015) | (cited from the prior run) | `R` = 0.3 (immediate isolation) and 2.9 (delayed) for a single introduction. |
| Rugarabamu S, George J, Mbanzulu KM, Mwanyika GO, Misinzo G, Mboera LEG, "Estimating Risk of Introduction of Ebola Virus Disease from the DRC to Tanzania", *Epidemiologia* 2022;3(1):68-80, doi:10.3390/epidemiologia3010007 | (cited from the prior run) | land/air/lake pathways all rated HIGH for Tanzania, 12 of 20 Kigoma ports unofficial — keeps Tanzania strictly above zero; but that qualitative HIGH produced **no** confirmed exportation to Tanzania across the whole 2018-2020 Nord-Kivu outbreak, which keeps it strictly low. |

---

## 5. Where transmission actually is (`A_z`), 2026-08-10 … 2026-08-30

Zone composition comes from the INSP per-zone daily breakdowns quoted in the province records
of `data/spread-summaries/spread_summary.json` (SitReps N°088–N°108). Days without a published
per-zone split are **not** allocated; the allocated composition is rescaled to each province's
observed 21-day total. Coverage: **Ituri 824/1,255 (65.7%), North Kivu 190/341 (55.7%),
Haut-Uélé 69/111 (62.2%), Tshopo 8/8 and Bas-Uélé 4/4 (fully enumerated).** Two border-relevant
confirmations recorded only in the health-zone records — **Ariwara** 17 Aug and **Aungba**
14 Aug — are added explicitly so they are not lost on days without a provincial split. **The
rescaling is the only approximation in this layer.**

Rescaled top zones: Bunia 376, Nizi 190, Rwampara 160, **Katwa 144**, Mangala 137, Bambu 88,
Nia-Nia 76, **Butembo 74**, **Beni 72**, Lita 50, Komanda 44, Isiro 42, Wamba 39, Mongbwalu 31.

The composition has shifted materially since the last run, and the shift matters for spillover:

- **North Kivu is the rising province.** 341 cases in this window against 314 in the last, and
  its share of the national total is up from 17.8% to 19.8% while Ituri's fell from 75.3% to
  73.0%. Katwa, Butembo and Beni sit **151, 154 and 106 road-minutes from the Mutwanga/Kasindi
  crossing** — the second-busiest observed Uganda gateway (1,047 passengers/day) — and 238–294
  minutes from Goma. North Kivu also added **three new health zones** in the window: Mutwanga
  (21 Aug, *on the Kasindi–Mpondwe crossing*), Biena and Manguredjipa (both 26 Aug).
- **The Ituri West Nile belt has cooled, but not gone quiet.** Over the whole 21-day window
  Aru recorded 1 case (28 Aug, its first since 9 Aug), Ariwara 1 (17 Aug, ending a 28-day
  silence), Mahagi **0** (silent since 27 July, 34 days at the anchor). Tchomia confirmed on
  13, 20, 21, 22, 23, 27 and 29 Aug; Boga returned on 24 Aug after being silent since 21 July.
  These are the zones that sit *at* the Uganda gateways (0 road-minutes to Vurra, Odramacaku,
  Goli, Ntoroko).
- **Bas-Uélé is spreading northward**, from one affected health zone to three: Buta (12 Aug) →
  Viadana (18 Aug) → **Ganga (24 and 30 Aug)**. Ganga is **390 road-minutes from the
  Bili (Bas-Uélé) crossing into CAR** — the shortest active-zone-to-CAR distance in the country,
  against 1,258–1,386 minutes from the Ituri epicentre.
- **Tshopo is flat**: 8 of the window's 1,719 cases, last confirmation 27 August. The Kisangani
  river-hub channel toward the Republic of the Congo therefore did **not** strengthen this week.

---

## 6. Gateways and channels

**Uganda gateways are observed**, from
`data/raw/bdbv2026_mobility_data/data/cross-border-movements/processed/cross_border__poe_passengers__static.csv`
(Imperial College London MRC GIDA report of 18 May 2026 citing sitreps; `retrieved_on:
2026-05-18`), asserted against the file in the script: Kamango/Busunga 1,308 · Mutwanga/Mpondwe
1,047 · Mahagi/Goli 593 · Aru/Vurra 566 · Ariwara/Odramacaku 448 · Boga/Ntoroko Main 264 ·
Binza/Busanza 131 passengers/day. Tchomia (Lake Albert boat traffic to Ntoroko) has **no PoE row
in that file** and is carried at 150/day as a structural prior. *Caveat recorded in the mirror's
own README: the sitrep window behind these means is undocumented, `n_poes` = 1 for every zone,
and the means are unweighted.*

**All non-Uganda gateways are structural priors** on the same passengers/day scale, deliberately
**unchanged since the 2026-08-04 run** so that week-on-week movement is driven by the
epidemiology rather than by re-tuning priors.

**Exit-control multiplier `chi` by province of origin.** From `npi_summary.json` #13 (the
national point-of-entry / point-of-control entry, INSP reporting days 23–30 August 2026,
corroborated by Africa CDC) and `context_summary.json` #194, #206, #207, #208:

| Province | `chi` | Evidence at the anchor |
|---|---|---|
| Ituri | **1.10** ↑ | Only **one of the 11 strategic points of entry and control (9.1%)** functioned without interruption on 24, 25, 26 and 29 Aug; providers at Mudzibala assaulted by six passengers who refused screening, with no uniformed security at Mudzibala, Zunguluka, Chai or Pont Chari; bodies intercepted at Mangina and Zunguluka could not be swabbed for security reasons. **Raised from 1.00** — the Ituri exit filter has degraded, not improved. |
| North Kivu | 1.00 | The **highest alert yield in the country**: Foner Kasindi / Kasindi (Mutwanga), Mukulia (Beni), Matombo (Oicha) and Kangote (Butembo) validated and referred alerts on 26–30 Aug. Against that, 3% of travellers refused screening and Wazalendo combatants had to be sensitised to secure three points of control (29 Aug). |
| South Kivu | 1.10 ↑ | Report completeness 55.5%; demotivation from non-payment. Zero weight — no case in the window. |
| Haut-Uélé | **1.30** ↑ | The weakest border filter in the country: six points of control (Dusu, Apodo, PK10 Poko road, Gossamu, Salisa, Aungba) did not report on 30 Aug amid a strike of unpaid providers, report completeness **36%** (worst nationally), the Doko point of entry does not operate at weekends, and the body intercepted at **Magambe on 26 Aug was released by security before it could be swabbed**. |
| Tshopo | 1.15 ↑ | Only **seven of 20** planned points of control activated on 26 and 29 Aug (17 of 22 had been reported on 19–22 Aug); Avakubi non-functional for security reasons; sensitisation 76.8%. |
| Bas-Uélé | 1.25 | Report completeness 45–55% and minimal response capacity, but an **active** point-of-control network on the northern axis (PK2 Titule, PK5 Nesu, PK15 Bale, PK12 Isiro, PK65 Sukisa, PK25 Koteli all notifying alerts). |

**The magnitude of `chi` is a structural prior and is deliberately small.** DRC screened
97.5–98.2% of roughly **254,000–324,000 daily crossings** in the week to the anchor and
generated only **5–14 alerts a day**; Otsuki & Nishiura (2016) put the relative
importation-risk reduction achievable by travel restriction at about 20%. Point-of-entry
screening moves this forecast very little in either direction, and should not be credited with
more.

**Hub channel `HUB` (structural prior, Uganda = 1.00):** Uganda 1.00 · Kenya 0.25 · Rwanda 0.18
· Republic of the Congo 0.18 · South Sudan **0.14** ↑ · Tanzania 0.10 · Central African Republic
**0.10** ↑ · Zambia 0.06 · Angola 0.06 · Burundi 0.05. Two changes, both evidenced in
direction only:

- **South Sudan 0.12 → 0.14.** The IHR EC report of 28 Aug ranks South Sudan next after Uganda;
  IOM SitRep 14 (`flexible_summary.json` #128) flags the spread into Bas-Uélé and rising cases
  in Haut-Uélé as raising cross-border risk toward South Sudan and CAR.
- **Central African Republic 0.03 → 0.10.** The road kernel is the wrong instrument here: the
  real corridors are the Ubangi crossing at Zongo–Bangui, the Uele/Ubangi river system draining
  the newly affected Bas-Uélé, and the Obo axis where CAR has deployed a mobile laboratory
  (#124). Four institutional signals raise the assessed size of that channel — WHO's 16 Aug
  top-tier placement (#49, #193), the Bangui cross-border meeting of 14–15 Aug convened by WHO,
  Africa CDC and CEMAC (#124), IOM naming CAR with South Sudan (#128), and Bas-Uélé going from
  one affected health zone to three. Countervailing, and why CAR stays below South Sudan's
  0.14: the IHR EC explicitly notes CAR was not in the modelled estimates, IOM tiers it only
  Priority 2, and Bas-Uélé carries **4 of the window's 1,719 cases**.
- **Republic of the Congo held at 0.18** (raised last run on the 20 Aug "Fleuve Congo Sans
  Ebola" river-corridor initiative, `flexible_summary.json` #125). Tshopo's activity is still
  tiny and its last confirmation was 27 August, while the initiative adds floating laboratories
  and isolation hubs along the Kisangani–Kinshasa corridor. No further move is evidenced.

---

## 7. Readiness → `alpha_j` and `q_j`

The second IHR Emergency Committee meeting report (28 Aug 2026, `flexible_summary.json` #152)
publishes the **WHO AFRO Q3-2026 BVD-specific readiness self-assessment**, 11 domains, average
percentage: **CAR 38 · Republic of Congo 50 · Tanzania 53 · Angola 64 · South Sudan 65 ·
Zambia 70 · Rwanda 94**. **No data for Burundi or Kenya.** The same report assesses "gaps in
preparedness in States Parties sharing land borders" as **high** with moderate confidence at
both 17 May and 12 August. These are self-assessments, not independent evaluations — a stated
limitation. This is a real improvement over last run's purely narrative readiness ranking: the
detection and onward-transmission parameters are now anchored to published numbers.

Countries without a published score are placed by judgment (**structural prior**): **Uganda 96**
— no score, but the only neighbour with a demonstrated BVD detection-and-containment record this
year (20 cases — 15 imported, 5 local — with every identified contact completing 21-day
follow-up and none remaining under active monitoring; the MoH dashboard records 831 contacts
listed and 821 completed as of 28 July, WHO reported 836 completed on 19 July, and the
discrepancy is immaterial here; four activated laboratories
including mobile laboratories at the Bwera and Arua border points, point-of-entry screening and
digital Passenger Locator Forms still running, outbreak declared over); **Kenya 88** — WHO
assessed its designated isolation units and finalised SOPs for a potential importation event
(#159); **Burundi 60** — readiness gaps named among the largest on the continent alongside
South Sudan and CAR (`flexible_summary.json` #39, medRxiv 27 Jul 2026), IOM Priority 1b.

With `r_norm = clip((r − 30)/70, 0, 1)`: `alpha_j = min(1, 0.60 + 0.42·r_norm)` (Uganda pinned
to 1.00 by construction) and `q_j = 0.162 + 0.238·(1 − r_norm)`.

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

---

## 8. Per-neighbour driver assessment

Model quantities: `Lhat` = land channel relative to Uganda, `Hhat` = hub channel relative to
Uganda, `lam0` = pre-blend weekly hazard, `lam` = final weekly hazard.

| Neighbour | `Lhat` | `Hhat` | `lam0`/wk | `lam`/wk |
|---|---|---|---|---|
| Uganda | 1.000 | 1.00 | 0.05181 | 0.07579 |
| South Sudan | 0.209 | 0.14 | 0.00733 | 0.01702 |
| Rwanda | 0.449 | 0.18 | 0.01603 | 0.01325 |
| Kenya | 0.060 | 0.25 | 0.00761 | 0.00761 |
| Republic of the Congo | 0.002 | 0.18 | 0.00340 | 0.00340 |
| Central African Republic | 0.015 | 0.10 | 0.00193 | 0.00305 |
| Burundi | 0.088 | 0.05 | 0.00279 | 0.00246 |
| Tanzania | 0.013 | 0.10 | 0.00215 | 0.00215 |
| Zambia | 0.004 | 0.06 | 0.00139 | 0.00139 |
| Angola | 0.001 | 0.06 | 0.00127 | 0.00127 |

### Uganda — `imported_case` +4 = **0.23** (was 0.29)

*Proximity of active transmission and days since last case.* The shortest paths from the
epicentre to a Ugandan gateway are the shortest in the dataset: **Bunia → Tchomia 84 min**,
Bunia → Mahagi/Aru corridor ~5 h, **Beni → Mutwanga/Kasindi 106 min**, Katwa/Butembo →
Mutwanga 151–154 min. Bunia alone contributes 25% of Uganda's land channel, Nizi 12%,
Rwampara 10%, Mangala 8%, **Katwa 8%**.

*Realized importation precedent — the strongest evidence in the whole forecast.* Uganda is the
only neighbour that has ever recorded BDBV importation from this outbreak: **15 imported cases
and 5 local, all between 15 May and 21 June 2026**, through exactly the pathways that still
exist — cross-border health-care seeking (the Kampala index case via Hoima; a woman from Bunia),
Lake Albert funeral travel (the Ntoroko alert of 20 May, `context_summary.json` #24), and
long-haul trucking (the last case, 21 June, a driver on the DRC–Uganda international route who
was symptomatic from 15 June, entered on 19 June and was isolated only on 20 June, #132).
The Great Lakes phylogeographic record is stark: George, Okware and Olupot-Olupot
(`flexible_summary.json` #145, Research Square preprint, 5 June 2025, **not peer reviewed and
based on *Ebola virus* rather than BDBV genomes**) find the Lake Albert corridor accounts for
about **three-quarters of all international transitions** in a 1976–2025 posterior (Bayes
factor 32.1 DRC→Uganda, 26.4 Uganda→DRC, median 13.4 Markov-jump events). Used as
corroboration of the corridor's dominance, not as a quantitative input.

*What has changed, and why the number falls.* Ten consecutive weeks with **zero** detected
importations; WHO's formal end-of-outbreak declaration on 25 August after 42 days; a third
consecutive weekly decline in DRC case counts. The West Nile gateway zones that produced the
May–June wave have largely cooled (Mahagi 34 days silent, Ariwara and Aru one case each in
21 days). Against that, the **Kasindi/Mpondwe axis is heating**: Mutwanga became newly affected
on 21 August directly on that crossing, Beni and Katwa are rising, and North Kivu's points of
control generated repeated **validated** alerts at Foner Kasindi and Kasindi on 26–30 August.
The two effects roughly offset in the composition; the fall is driven by the calibration window
and the national decline. **0.23 implies one importation every ~13 weeks under current
conditions** — between the 15-in-5.4-weeks initial regime and the 0-in-10-weeks recent one, and
much closer to the latter.

*`local_transmission` +4 = 0.02.* 0.23 × `q` 0.175 × the ~50% chance an onward generation is
both produced and detected inside the window. Uganda's realised record supports the low `q`:
of 15 importations, the 5 local cases clustered almost entirely around case 1 (the driver who
transported him, health workers of the private facility that admitted him).

### South Sudan — `imported_case` +4 = **0.06** (was 0.11)

*Drivers.* The Ariwara–Aru–Mahagi corridor links the affected area to Uganda's West Nile region
and onward to Eastern Equatoria (WHO, 26 Jul, `context_summary.json` #49); Aru and Ariwara sit
at 0 road-minutes from the South Sudan gateway set, and Bunia is 304 minutes away. Haut-Uélé's
Isiro and Wamba are 282 and 402 minutes from Dungu. **Haut-Uélé carries the country's weakest
exit filter** (`chi` 1.30) and its cases rose in the last week of the window (Pawa 4 on 29 Aug,
5 on 30 Aug; 11 confirmations on 27 Aug at 100% positivity on 11 samples). WHO ranks South
Sudan second after Uganda (IHR EC, 28 Aug) and readiness is 65% with the largest gaps named
alongside Burundi and CAR.

*Why it nonetheless falls.* The road kernel puts South Sudan's land channel at only 0.209 of
Uganda's, because the Ituri West Nile belt that faces it has gone quiet — Mahagi 0 cases,
Aru 1, Ariwara 1 in 21 days — while Haut-Uélé's affected zones are 280–400 minutes inland. The
Lancet model's 69.3%/12wk (0.0984/wk) has not been borne out: **zero confirmed importations
into South Sudan in the 15 weeks of this outbreak.** The published 0.06 is the WHO-tier blend
pulling the kernel's 0.0073/wk up to 0.0170/wk — it keeps South Sudan unambiguously second, as
WHO requires, without reproducing a model estimate the record has already falsified.

### Rwanda — `imported_case` +4 = **0.05** (unchanged)

*Drivers.* Rwanda has the **largest land channel after Uganda** in the raw kernel (0.449),
because the Goma–Gisenyi crossing is the busiest in the region (3,000/day, structural prior) and
North Kivu's rising foci are 238–294 road-minutes away (Katwa 238, Butembo 243, Beni 294).
Countervailing and decisive: **Goma health zone has recorded no confirmed case since 25 May
2026** (`spread_summary.json`, status "ended"), WHO SitRep 14 named Goma as the only North Kivu
health zone with no case in the preceding 21 days, and Rwanda has the **highest measured
readiness on the continent at 94%**, with IOM having trained 575 Rwandan health workers in
detection, IPC, surveillance and response (`flexible_summary.json` #78). The Lancet model puts
Rwanda at 8.6%/12wk (0.0075/wk), well below the kernel, and pulls it down.

*Stated limitation.* The static 2026-03 OSRM snapshot does not know that the Butembo–Goma RN2
axis runs through conflict-constrained territory (`flexible_summary.json` #98, #122 quantify
ACLED armed-group violence in the outbreak provinces). The kernel therefore **over-states**
Rwanda's land channel, and the Lancet blend is doing the corrective work. Held at 0.05.

### Kenya — `imported_case` +4 = **0.03** (was 0.04)

No DRC land border. All of Kenya's exposure is second-order: the Uganda transit corridor (6% of
Uganda's land term, a structural prior) plus the largest non-Uganda hub term (0.25) for the
Nairobi air hub, which `flexible_summary.json` #16 names among the airline-mediated importation
gateways. WHO assessed Kenya's isolation units and finalised SOPs on 12 July; IOM tiers it
Priority 2. Falls with Uganda, since Uganda's hazard is its input.

### Republic of the Congo — `imported_case` +4 = **0.01** (unrounded 0.0118; was 0.02)

Essentially no land channel (`Lhat` 0.002 — the nearest active zone, Makiso-Kisangani, is 940+
road-minutes from any RoC gateway). All the risk is the **Congo River**: Kisangani downstream to
Kinshasa and across to Brazzaville, which the hub term at 0.18 represents. Held there because
the corridor's own activity is flat — Tshopo contributed 8 of the window's 1,719 cases and last
confirmed on 27 August — while the "Fleuve Congo Sans Ebola" initiative launched 20 August
(US$9m, >10 ministries, floating mobile laboratories and isolation hubs at Kisangani, Mbandaka,
Kwamouth and Kinshasa; `flexible_summary.json` #125) is building detection capacity along
exactly that route, and IOM reports no positive case on any vessel arriving at Kinshasa by
riverine route (#78). Readiness 50%. Highest of the six neighbours that round to 0.01.

### Central African Republic — `imported_case` +4 = **0.01** (unrounded 0.0106; was 0.02)

The only neighbour in **WHO's top importation tier** that the road kernel barely sees
(`Lhat` 0.015). What is real and new: Bas-Uélé has gone from one affected health zone to three,
and **Ganga (24 and 30 Aug) is 390 road-minutes from the Bili crossing** — the shortest
active-zone-to-CAR distance in the country, against 1,258–1,386 minutes from Ituri. Against
that: only 4 of the window's 1,719 cases, the IHR EC's explicit note that CAR was not in WHO's
modelled estimates, and IOM's Priority 2 tiering. CAR carries the **lowest readiness score
measured anywhere (38%)**, which is why it has the lowest `alpha` (0.65) and the highest `q`
(0.373) in the set — an importation there is the least likely to be caught and the most likely
to seed onward transmission if it happens. Mitigating: the Obo mobile laboratory and the Bangui
framework of 14–15 August.

### Burundi — `imported_case` +4 = **0.01** (unrounded 0.0086)

Land channel 0.088 via the Uvira crossing (structural prior 1,200/day), but South Kivu has
recorded **zero cases since 29 May 2026** (`spread_summary.json`, Miti-Murhesa "ended"), so the
nearest active transmission to Uvira is North Kivu, several hundred kilometres north. IOM
Priority 1b and readiness gaps named among the largest on the continent, but the Lancet model's
2.0%/12wk is the lowest it assigns to any of the four countries it covers, and it pulls Burundi
down further.

### Tanzania — `imported_case` +4 = **0.01** (unrounded 0.0075)

Rugarabamu et al. (2022) rate land, lake and air pathways all HIGH, with 12 of 20 Kigoma ports
unofficial and minimal screening — which is why Tanzania is kept strictly above zero. But that
same qualitative HIGH produced **no confirmed exportation to Tanzania across the entire
2018-2020 Nord-Kivu outbreak**, the Kalemie/Uvira/Moba gateways are 456+ minutes from any
weighted active zone, and Tanzania has completed a repeat readiness assessment (53%). Strictly
low.

### Zambia (0.0049) and Angola (0.0044) — both **0.01**

Negligible land channels (0.004 and 0.001): every gateway (Sakania, Kasenga, Pweto, Kilwa;
Lukula, Muanda, Kahemba, Kasongo Lunda) is on the far side of the country from all six affected
provinces. Both completed repeat readiness assessments (Zambia 70%, Angola 64%). They are the
floor of the published set and are held at 0.01 rather than 0.00 because four weeks is long
enough for a single long-range traveller and because DRC's internal spread to Tshopo and
Bas-Uélé shows the outbreak *is* moving westward along transport corridors.

---

## 9. `ANY_NEIGHBOUR`

`ANY_NEIGHBOUR = 1 − Π_j (1 − p_j)` over the ten neighbours, computed on the **unrounded**
values, then clipped into `[max_j p_j, Σ_j p_j]` of the **published** rows and re-enforced to be
non-decreasing and ≤ its own `imported_case` counterpart.

**The independence assumption is explicit and is an approximation.** It is wrong in the
conservative direction for a regional surge — a further deterioration in eastern DRC would raise
every neighbour's hazard at once, so the true joint probability is lower than the independent
product implies. It is also wrong the other way for the Uganda→Kenya pair, which shares the
Northern Corridor by construction. Because Uganda dominates the product (0.23 of the 0.36 at
+4), the aggregate is close to Uganda's own probability plus a modest increment, and the bounds
`max_i p_i ≤ ANY ≤ Σ_i p_i` hold at every event × horizon (verified in the self-check script).

| | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| `imported_case`: max / **ANY** / sum | 0.07 / **0.11** / 0.17 | 0.13 / **0.21** / 0.25 | 0.18 / **0.29** / 0.34 | 0.23 / **0.36** / 0.43 |
| `local_transmission`: max / **ANY** / sum | 0.01 / **0.01** / 0.10 | 0.01 / **0.01** / 0.10 | 0.01 / **0.03** / 0.10 | 0.02 / **0.05** / 0.11 |

### External sanity check on the border penalty

Kramer et al. (2016) fitted an international border as an **~6-fold** reduction in
spatial-spread probability at equal distance and population. The DRC outbreak reached **5 new
health zones in the 21-day window** (Viadana 18 Aug, Mutwanga 21 Aug, Ganga 24 Aug, Biena and
Manguredjipa 26 Aug) out of the 91 still-unaffected zones of the six affected provinces —
0.0183/wk per zone. Uganda's modelled hazard spread over all 146 Ugandan districts is
0.00052/wk/district (a **35×** penalty); spread over its ~15 DRC-border districts it is
0.00505/wk/district (a **3.6×** penalty). Kramer's 6× lies between the two, so the check
**brackets** the model's level rather than indicting it. It is reported here because it is the
kind of check that could have flagged a badly mis-scaled forecast, and it did not.

---

## 10. Leading indicators to watch

Ordered by how much they would move these numbers.

1. **Any confirmed case in a Ugandan district.** Uganda's outbreak is over; a single confirmed
   case there resolves the largest term in `ANY_NEIGHBOUR` outright. Watch the two mobile
   laboratories at Bwera and Arua and the digital Passenger Locator Form alerts.
2. **The Kasindi/Mpondwe axis.** Mutwanga became newly affected on 21 August *on the crossing*,
   and Foner Kasindi and Kasindi produced repeated **validated** alerts on 26–30 August. If
   Mutwanga's single case becomes a cluster, or Beni/Katwa keep rising, Uganda's land channel
   re-loads through the second-busiest observed gateway (1,047/day).
3. **Re-ignition of the Ituri West Nile belt** — a second confirmation in Aru, Ariwara or, above
   all, an end to Mahagi's 34-day silence. Those three zones host three observed Uganda
   gateways — Vurra (566/day), Odramacaku (448) and Goli (593), **1,607 passengers/day between
   them** — and are the shortest route to South Sudan's Eastern Equatoria.
4. **Bas-Uélé's northward walk.** Buta → Viadana → Ganga in 12 days. A fourth zone closer to
   Bondo/Monga/Bili would put active transmission inside 300 road-minutes of CAR and would
   justify raising CAR's hub term again.
5. **Haut-Uélé's point-of-control strike.** Six points of control were not reporting on 30
   August for want of provider payment, with 36% report completeness and a body released at
   Magambe before it could be swabbed. Payment resolution would lower `chi`; a further
   deterioration would raise both the South Sudan and CAR channels.
6. **The Kisangani river corridor.** Tshopo has been flat for a fortnight. A cluster in
   Makiso-Kisangani or a positive case on a downstream vessel would be the trigger to raise the
   Republic of the Congo (and, via the Ubangi, CAR).
7. **The national trajectory.** Three consecutive weekly declines (640 → 563 → 516). A fourth
   would justify removing the 50% damping and letting the forward pressure fall faster; a
   reversal would undo most of this week's reduction.
8. **School reopening, 1 September 2026** — today. `flexible_summary.json` #113 (medRxiv, 23 Aug
   2026, unreviewed) computes a national "introduction pressure" of ~11 infected school-age
   children reaching the school system (95% range 5.6–21), ranked highest in Bunia, Rwampara,
   Nizi, Katwa and Nia-Nia — four of the five top contributors to Uganda's land channel. Not
   incorporated into the numbers (single unreviewed preprint, and it forecasts *within*-DRC
   introduction pressure, not exportation), but it is the clearest near-term upside risk.

---

## 11. Key uncertainties

**Structural priors — quantities not derived from evidence, listed so they can be attacked:**

- All **non-Uganda gateway throughputs** `s_g`, and Uganda's Tchomia gateway (150/day). Only
  the seven Uganda PoE values are observed. Goma at 3,000/day is the single most influential of
  these and drives Rwanda's land channel.
- The **hub channel `HUB`** for every neighbour — the entire representation of air, river and
  regional trunk-road travel. Only the *direction* of this run's two changes (South Sudan
  0.12→0.14, CAR 0.03→0.10) is evidenced.
- **`phi` = 0.50**, the land/hub split of the Uganda hazard; **`tau` = 450 min**, the kernel
  decay; **Kenya transit at 6%**.
- The **`chi` magnitudes** (1.00–1.30) and the **50% damping** of the forward growth ratio.
- The **WHO-tier reference fractions** (South Sudan 0.30, CAR 0.08 of Uganda's hazard) and the
  blend weights (Lancet 0.25, tier 0.40).
- **Readiness scores for Uganda (96), Kenya (88) and Burundi (60)**, which WHO did not publish.
- **Kenya's inclusion** in the neighbour set at all.

**Data and model limitations:**

- **The daily CSV is unreliable at the anchor.** Its 2026-08-30 row is column-scrambled; the
  anchor is taken from `spread_summary.json`'s quotation of INSP N°108 and reconciled against
  the provincial daily splits (§1). Anyone reading the CSV alone would get 39 cases.
- **Zone composition covers 65.7% of Ituri, 55.7% of North Kivu and 62.2% of Haut-Uélé.** The
  unallocated remainder is rescaled proportionally, which assumes the days INSP published a
  per-zone split are representative of the days it did not. Six Ituri days (10, 11, 14, 16, 17,
  18 Aug, 431 unallocated cases) carry no usable split at all.
- **The OSRM matrix is a static March 2026 routing snapshot** with no knowledge of conflict
  closures, seasonal impassability or the Butembo–Goma security situation. It over-states
  Rwanda's land channel (§8) and probably others.
- **The mobility mirror is stale for cross-border purposes.** The PoE means date from 18 May
  2026 with an undocumented observation window; the IDP matrices end 2025-12-22, before this
  outbreak; the Flowminder short-trip layers end 8 June 2026 and are not origin-specific
  (all origin rows repeat one cohort profile), so they cannot parameterise directed coupling.
  Kilo — the 4th-ranked short-trip destination at 7.35% — is dropped entirely in
  canonicalisation. **No mobility layer in the repository post-dates 8 June 2026.**
- **The calibration rests on a single country's zero-event record.** A Jeffreys
  `Gamma(0.5, 9.857)` posterior over 69 event-free days is weakly informative, and it assumes
  Uganda's land exposure per national confirmed case has been constant across the window. §8
  argues the cooling of the West Nile belt and the heating of the Kasindi axis roughly offset,
  but that is a judgment, not a measurement.
- **Ascertainment cuts both ways.** WHO's assessment of 16 August is that "the geographic
  mapping of confirmed cases likely understates the real extent of spread because some affected
  areas remain outside government control or have insecurity limiting surveillance and response"
  (`flexible_summary.json` #155). `A_z` is therefore a lower bound on true activity, and
  `alpha_j` < 1 for eight of ten neighbours means an unobserved importation is entirely
  possible — the event forecast here is *detection*, not occurrence.
- **Two-decimal rounding destroys real differentiation** at the bottom of the table: six
  neighbours spanning an unrounded 0.44%–1.18% all publish as 0.01. The unrounded ordering is
  given in §0.
- **`local_transmission` is the least well-identified quantity here.** There has been exactly
  one instance of onward transmission from an importation in this entire outbreak (Uganda,
  May–June 2026, 5 local cases from 15 importations), so `q_j` rests on a
  negative-binomial construction with parameters borrowed from *Zaire ebolavirus* and placed by
  a self-assessed readiness score.
