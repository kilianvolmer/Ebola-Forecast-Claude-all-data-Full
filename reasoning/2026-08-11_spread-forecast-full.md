# Cross-border spillover forecast — BDBV 2026 — forecast_date 2026-08-11

**Output CSV:** `/home/user/Ebola-Forecast-Claude-all-data-Full/forecasts/spread/2026-08-11_full.csv`
**Model script:** `/home/user/Ebola-Forecast-Claude-all-data-Full/reasoning/2026-08-11_spread-forecast-full_model.py`

- `forecast_date` = **2026-08-11** (run context)
- `anchor_date` = **2026-08-07** — INSP situation report N°085, reporting day 7 Aug 2026 (4,209 cumulative confirmed / 1,916 confirmed deaths). See §3.1 for the date reconciliation.
- `source_countries` = **DRC** (Uganda's outbreak was declared over on 28 July 2026 — §2.1)
- Horizons `+1..+4` = **2026-08-16, 2026-08-23, 2026-08-30, 2026-09-06** (Sundays; `days_from_anchor` 9 / 16 / 23 / 30)
- 10 neighbours × 2 events × 4 horizons + 8 `ANY_NEIGHBOUR` rows = **88 rows**

This document forecasts **spillover risk to neighbours only**. It contains no forecast for
the DRC itself, and the DRC never appears as a `neighbour_country`.

---

## 1. Evidence base

### 1.1 In-repo (primary — every epidemiological figure below traces here)

| File | What was taken from it |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | National cumulative confirmed cases/deaths 2026-05-14 → anchor (**4,209 / 1,916**, CFR 45.5%). The 21-day national incidence at the anchor (4,209 − 2,267 = **1,942**), the 13–17 Jul increment used for the window roll-forward (2,267 − 1,963 = **304**), and the calibration-window base (1,048 on 2026-06-21). |
| `data/processed/DRC_numerical_data_daily_metadata.json` | Anchor provenance: INSP SitRep N°085, `https://insp.cd/sitrep-n085-mvebdb-07-08-2026/`, PDF `SITREP_MVEBDB_085_070826_TK-2.pdf`. Also the `insp_gap_fallbacks` entry that identifies the CSV's 2026-08-06 row as a mis-parsed 24-hour-increment grid (§3.1). |
| `data/processed/uganda/numerical_data_uganda_cases.csv` | Uganda case series to 2026-07-28: cumulative 20 confirmed, **last new confirmed case 2026-06-21**, then 37 consecutive zero days to the dashboard cut-off. This is the calibration observation. |
| `data/processed/uganda/numerical_data_uganda_numerical_values.csv` | Uganda as of 2026-07-28: 20 confirmed, **15 imported / 5 local**, 2 deaths, 18 recoveries, **0 current admissions, 0 active contacts**, 831 contacts listed and all completed, 2,482 tested, 5,465 travellers screened. |
| `data/processed/uganda/numerical_data_uganda_metadata.json` | `dashboard_as_of_date` 2026-07-28 (10 days stale at `forecast_date`). |
| `data/spread-summaries/spread_summary.json` | Per-country and per-health-zone `status`, first/last confirmed case dates and pathways; **WHO weekly external situation report 12 (data as of 2026-08-02) health-zone 21-day case table**; INSP N°081–085 daily provincial splits; Uganda's end-of-outbreak declaration; the Gombari (Haut-Uélé) and Bafwasende (Tshopo) Niania-axis importations of 5 Aug. |
| `data/context-summaries/context_summary.json` | WHO risk assessment and named corridors (#49); WHO preparedness-prioritisation framework and readiness scores (#22); South Sudan (#111), Kenya (#159), Bas-Uélé (#161) readiness records; PHEIC (#20); Africa CDC PHECS (#34); Haut-Uélé (#150, #171) and Tshopo (#156) surveillance-quality records; point-of-entry alert handling (#19); INSP research-pillar spread-dynamics finding (#162); Uganda screening-volume decline (#104); Nia-Nia outward-spread record (#140). |
| `data/npi-summaries/npi_summary.json` | Point-of-entry/point-of-control activation and alert handling by province (#13); WHO/Africa CDC travel-and-border guidance and the 18 countries with measures (#21, #65); Uganda border closure (#64), digital Passenger Locator Forms (#90), DRC–Uganda cross-border ETC/laboratory at Aru and Kasenyi (#92); Bas-Uélé preparedness mission (#126, #127); **WHO 'Fleuve sans Ebola' river-operator training in Tshopo (#136)**; **Niania–Wamba axis movement closure and 21-day quarantine centre (#137, #138)**; Haut-Uélé safe-burial and community-resistance record (#119). |
| `data/web_research/flexible_summary.json` | #5 Lancet Infect Dis stochastic SEIRD cross-border importation probabilities; #39 continental importation-risk and readiness ranking; #50 **WHO DON614 dating Uganda's declaration to 28 July 2026**; #78 **IOM Multi-Country SitRep 12 (27 Jul–2 Aug, posted 7 Aug), incl. the Kinshasa vessel alert**; #83 Flowminder Kisangani connectivity; #84 REACH regional mobility overview; #80 UNHCR refugee/reception-centre denominators; #22 BDBV natural history; #49 US CDC inter-case interval; #4 R0; #16 airline gateways; #9 mining/mobility (SSHAP); #61 EAC preparedness financing; #74 European traveller-screening policies. |
| `data/raw/bdbv2026_mobility_data/data/cross-border-movements/processed/cross_border__poe_passengers__static.csv` | **Observed** mean daily passengers at the 7 DRC→Uganda points of entry (4,357/day total), by DRC health zone. Asserted against the model's `GATES["Uganda"]`. |
| `data/raw/bdbv2026_mobility_data/data/osrm/processed/osrm__travel_time__static.matrix.csv` | 519 × 519 OSRM road **travel-time** matrix (minutes), `retrieved_on 2026-03-17` — the effective-distance layer. |
| `data/raw/bdbv2026_mobility_data/README_bdbv2026_mobility_data.md` | Dataset provenance, units, missing-value conventions and caveats — used to decide what each mobility layer may and may not support. |
| `reasoning/2026-08-04_spread-forecast-full.md`, `forecasts/spread/2026-08-04_full.csv` | Prior run, used as a **prior only** — see §8 for what changed and why. |

Three mobility layers were deliberately **not** used as risk drivers, on the README's own
caveats: `data/IDP` (coverage ends 2025-12-22, before the outbreak); `data/flowminder_short_trips`
(origin rows are duplicated cohort aggregates, not an OD matrix); and the March 2026
Flowminder inflow/outflow pair (byte-identical, so unusable for direction). The April 2026
Flowminder OD matrix is DRC-internal only and cannot score cross-border coupling.

### 1.2 Web (method and historical precedent only — no current-outbreak figures taken online)

| Source | Used for |
|---|---|
| Iannelli, Koher, Brockmann et al., *Inferring country-specific import risk of diseases from the world air transportation network*, PLOS Comput Biol 20(1):e1011775, `https://doi.org/10.1371/journal.pcbi.1011775` (accessed 2026-08-11) | The **effective-distance import-risk framework**: `d_eff = d0 − ln(P)`, import probability declining in effective distance, with a fixed-throughput exit probability at each node given by its own weight relative to its downstream catchment. Source of the **catchment normalisation** `D_g` in §4. |
| US CDC, *Estimates of Outbreak Risk from New Introductions of Ebola with Immediate and Delayed Transmission Control*, Emerg Infect Dis 21(8), Aug 2015, `https://wwwnc.cdc.gov/eid/article/21/8/15-0170_article` (accessed 2026-08-11) | Negative-binomial **branching-process bounds** on the consequence of one introduction: delayed control R₀ = 2.9 for the index case then R_c = 0.3; immediate control R = 0.3; dispersion k ∈ {0.1, 1, 10}. Used to bound `q_j` (§4). |
| Ebola outbreak in DRC and Uganda, ECDC, `https://www.ecdc.europa.eu/en/ebola-outbreak-democratic-republic-congo-and-uganda`; CDC MMWR 68(50), `https://www.cdc.gov/mmwr/volumes/68/wr/mm6850a3.htm` (accessed 2026-08-11) | **Historical spillover precedent**: the 2018–2020 DRC Nord-Kivu outbreak (~3,481 cases) on the same border produced only **4 confirmed exported cases into Uganda** in ~23 months and **zero** into Rwanda, Burundi, South Sudan or Tanzania. The low-end reality check in §6. |

Method figures brought from the web are cited at the point of use; no current-outbreak count,
date or status in this document comes from the web.

---

## 2. Frame — source set, neighbour set, exclusions

### 2.1 Uganda is no longer a source country

Three independent in-repo records agree:

1. `spread_summary.json` (Uganda country record): `status` = **`"ended"`**, last confirmed case
   **2026-06-21**; Africa CDC executive brief No. 71 (data of 27 July, published 28 July) reports
   that **Uganda's Ministry of Health declared the outbreak over on 28 July 2026**, and briefs
   No. 74–77 and 79–82 (30 Jul – 7 Aug) each retain Uganda's figures "only as historical
   cumulative totals".
2. `flexible_summary.json` #50 — **WHO Disease Outbreak News DON614 (1 August 2026)**: "WHO
   monitoring continues for 42 days from Uganda's outbreak end declaration date of **28 July
   2026** to confirm no missed transmission chains." This is WHO itself dating the declaration,
   which **reconciles** the apparent conflict with WHO's SitRep phrasing ("Uganda had gone 17
   days without a new confirmed case" on 2 August, counted from the 16 July discharge of the
   last patient — a different clock, not a contradiction).
3. Uganda's own dashboard: 0 current admissions, 0 active contacts, all 831/836 contacts
   completed 21-day follow-up.

Per the instruction to adjust the neighbour set if the affected set changes:

- **`source_countries` = `DRC`** — the only country with an ongoing outbreak.
- **Uganda moves from source to target.** Any further confirmed case there is a
  *re-introduction*, which is exactly the `imported_case` event. Omitting Uganda would drop the
  single highest-risk country in the region, and both WHO (2 Aug) and Africa CDC (every brief
  4–7 Aug) continue to assess it as such.

### 2.2 Neighbour set (10 countries)

DRC's nine land-border neighbours minus the affected country — static border geography, used
only to enumerate the set:

**Uganda, South Sudan, Rwanda, Burundi, Central African Republic, Republic of the Congo,
Tanzania, Zambia, Angola** — plus **Kenya**.

**Kenya is retained although it has no DRC land border.** It is a second-order neighbour via
the Uganda transit corridor: SSHAP's Ituri briefing (flexible_summary #9) records that the
Goli–Mahagi–Bunia road links Ituri to Uganda **and Kenya** with prevalent informal trade; WHO's
prioritisation framework places Kenya in **Priority 2**, and WHO assessed Kenyan isolation units
and finalised SOPs on 12 July 2026 "to strengthen readiness for a potential importation event",
with a **repeat readiness assessment completed by 2 August 2026**; the continental importation
ranking (#39) lists Kenya among the high-risk destinations and the airline-gateway analysis (#16)
among the higher-probability gateway countries; IOM's 11-country mobility footprint (#78)
includes Kenya. It was also in the prior run's neighbour set, so retaining it preserves
comparability. Its coupling is modelled as attenuated Uganda land transit plus the largest hub
term after Uganda — **and its inclusion is flagged as a structural prior** (§9).

### 2.3 Exclusions

- **France** (imported case 2026-06-24; recovered, discharged 4 Jul, no secondary transmission,
  29 days clear at 2 Aug) and **Germany** (Frankfurt medevac of a US humanitarian logistics
  worker from Bunia, 12 Jul 2026): isolated imported cases with **no border adjacency** —
  excluded by definition. Both are used as *evidence* for `q_j` in §4 (neither produced a
  secondary case).
- **Ethiopia, South Africa, Nigeria** and the rest of the continental high-risk list (#39): no
  DRC land border and, unlike Kenya, no documented direct overland corridor from the affected
  provinces. Excluded.
- **Bas-Uélé, Kinshasa and other unaffected DRC provinces**: internal, not neighbour countries.
  Used as leading indicators (§7).

---

## 3. Anchor and the state of the source epidemic

### 3.1 Anchor date reconciliation

`DRC_numerical_data_daily.csv` carries 4,209 / 1,916 / 828 on a row **labelled 2026-08-08**, and
the metadata records the upstream INSP-sitrep series `latest_date` 2026-08-08. But
`spread_summary.json` attributes exactly those figures to **"INSP's situation report N°085 for
the reporting day of 7 August 2026"** and sets the DRC record's `last_confirmed_case_date` to
**2026-08-07**; Africa CDC's brief No. 82 does the same for reporting date 7 August. The national
institute is the authoritative source for its own reporting day, so the anchor is dated
**2026-08-07** and `days_from_anchor` is measured from it.

Two further data-quality flags handled explicitly:

- The CSV row labelled **2026-08-06** (5 / 53 / 3 / 4 / 2) is a **mis-parsed INSP grid**: the
  metadata's `insp_gap_fallbacks` entry for that date shows the values are 24-hour *increments*
  from SitRep N°084, whose true cumulative is 4,120 / 1,887. The row is not used anywhere.
- The CSV has **no confirmed-case value for 2026-08-05**, whose true cumulative is 4,053 / 1,850
  (INSP N°083). Not needed for this forecast, but noted.

### 3.2 State of the epidemic at the anchor

| Quantity (all in-repo) | Value |
|---|---|
| Anchor | INSP SitRep N°085, reporting day **2026-08-07** |
| Cumulative confirmed cases / deaths | **4,209 / 1,916** (CFR 45.5%) |
| New confirmations on the anchor day | 89 (Ituri 73, North Kivu 12, Haut-Uélé 4; none in Tshopo or South Kivu) |
| Weekly confirmed incidence at the anchor | ~**570/week** (3,802 on 2 Aug → 4,209 on 7 Aug = 407 in 5 days), up from ~516/week the previous week |
| Confirmed cases in the 21 days to the anchor | **1,942** (4,209 − 2,267 on 17 Jul), up from WHO's 1,867 for the 21 days to 2 Aug |
| Affected health zones / provinces | **53 of 140** across 5 provinces (Ituri 28/36, North Kivu 12/34, Haut-Uélé 6/13, Tshopo 6/23, South Kivu 1/34); 246 of 3,104 health areas |
| Newly affected zones in the week | **Gombari (Haut-Uélé)** and **Bafwasende (Tshopo)** both on 5 Aug, both "linked to the Niania axis"; Gety (Ituri) reactivated 5 Aug; Lubero and Vuhovi (North Kivu) 2 Aug |
| WHO overall risk | **Very high nationally; risk of further national and international spread high; low globally.** PHEIC in force since 16 May 2026; Africa CDC PHECS since 18 May; Africa CDC risk level **HIGH**. WHO SitRep 12: the largest BDBV outbreak ever recorded, second-largest Ebola outbreak in history, **"still in an expansion phase"**, but **"no new international spread was detected during the reporting period"** |
| Next decision point | **Second IHR Emergency Committee meeting 18 August 2026** (inside horizon +1/+2), with an updated Rapid Risk Assessment in preparation (WHO DON614) |

**WHO's named cross-border corridors** (SitRep 11 and 12, via `spread_summary.json`): the
**Ariwara–Aru–Mahagi corridor** towards Uganda's West Nile region *and onward to Eastern
Equatoria State, South Sudan*; **Bunia–Nizi–Mahagi**; **Bunia–Tchomia (Lake Albert)**; and
**Beni–Kasindi**. Internally: Butembo–Beni–Goma, Bunia–Komanda–Mambasa–Nia-Nia–Kisangani, and
Bunia–Mongbwalu–Wamba–Isiro. **Every cross-border route WHO names points at Uganda or South
Sudan.**

**What changed on the ground this week — the three signals that drive this forecast.**

1. **Haut-Uélé is consolidating and moving north.** Gombari became the province's sixth affected
   health zone on 5 Aug with a case *imported from PK-51 Niania*, and Bafwasende (Tshopo) the
   same day; INSP calls this "a geographic diffusion after several days of stability". WHO
   SitRep 12: "continued increases in Isiro and Wamba indicate that the outbreak is becoming
   increasingly established in Haut-Uélé Province." Haut-Uélé's daily confirmations reached **13
   on 6 Aug**, its highest of the outbreak. Haut-Uélé sits on WHO's Bunia–Mongbwalu–Wamba–Isiro
   corridor pointing at the Aba/Faradje/Dungu frontier with South Sudan.
2. **The Haut-Uélé border filter is barely functioning.** Only **10 of 38** planned points of
   entry/control were activated on 7 Aug (26.3%), against 100% in Ituri, North Kivu and South
   Kivu; INSP attributes this to stockouts of inputs, PPE and water and to non-payment of
   providers. The province **had never notified a single alert at its points of entry since the
   start of the outbreak** until 7 Aug, when **9 of the day's 15 national alerts were notified
   there and none was validated, isolated or referred**. Contact follow-up in Haut-Uélé fell to
   **49.9% (4 Aug) → 53.2% (5 Aug) → 50.1% (6 and 7 Aug)** against a national average above 83%.
   Meanwhile the **Apodo point of control, in Gombari itself, carried 3,177 crossings on 30 July
   — 19% of the whole province's traffic**.
3. **A realised, unfiltered cross-border body transfer.** On **4 August 2026** an Ituri point of
   control notified and validated "the body of a **Sudanese national** in transit from Ombayi
   (Ariwara) to Uganda for burial" — and it was **not swabbed**. This is precisely the pathway
   INSP's own research pillar names as the cause of interprovincial and cross-border spread
   ("uncontrolled movements of patients and of dead bodies, a large number of uncontrolled border
   crossing points, and corruption at intra- and inter-provincial control points"), it involves
   both the Uganda and South Sudan channels at once, and it left no laboratory exclusion.

**Aggravating context (in-repo).** Confirmed cases in Ituri displacement sites hosting >270,000
IDPs; >2 million forcibly displaced people including >320,000 refugees in the at-risk areas, and
Ugandan reception/transit centres at ~190% of capacity with admission of DRC and South Sudanese
asylum seekers restricted (UNHCR, #80); artisanal gold mining with a highly mobile seasonal
labour force; repatriation of the dead for burial in home villages (handling of corpses carried
an adjusted odds ratio of **3.83** for infection in the 2007–08 Uganda BDBV outbreak, #22);
community deaths dominating (66.7–71.2% of confirmed deaths on 3–4 Aug ascertained only by
post-mortem swab); and patients absconding from care in Haut-Uélé and Tshopo.

**Mitigating context new this week.** The Haut-Uélé provincial incident-management system decided
a **temporary closure of population movements on the Niania–Wamba axis** and a **21-day quarantine
centre for that axis's passengers** (5 Aug); WHO's **'Fleuve sans Ebola'** project trained 85
river shipowners and river-commissariat actors in Tshopo (3–4 Aug); WHO records (2 Aug) that
**repeat readiness assessments expanded from three to six high-priority countries — Kenya, Rwanda
and Zambia joining Angola, South Sudan and Tanzania** — and that regional preparedness
deployments continue in Burundi, CAR, DRC and (re-added) South Sudan. IOM has cumulatively
supported **12.2 million health screenings at 223 points of entry/control across 11 countries**,
1.4 million in DRC in the reporting week alone.

---

## 4. Method — force-of-importation survival model

Full implementation and all parameter values: `reasoning/2026-08-11_spread-forecast-full_model.py`.

For neighbour *j* the weekly hazard of a **first laboratory-confirmed importation** is

```
lambda_j = kappa * alpha_j * [ (1-phi) * L_j/L_UGA_cal  +  phi * (A_tot/A_tot_cal) * H_j/H_UGA ]
P_imported_j(+k) = 1 - (1 - lambda_j)^k
```

Both channels are normalised to their Uganda value at the calibration point, so `phi` is
literally "the share of Uganda's hazard carried by the long-range channel".

**Land channel — effective distance with catchment normalisation and an exit-control term.**

```
L_j = SUM_z chi_prov(z) * A_z * SUM_{g in gates_j} s_g * exp(-T(z,g)/tau) / D_g
D_g = SUM over all 519 DRC health zones z' of exp(-T(z',g)/tau)
```

- `A_z` = confirmed cases in health zone *z* in the 21 days to the anchor (2026-07-18 → 08-07),
  built as follows. **Within-province zone composition** comes from the WHO SitRep 12 health-zone
  21-day table (data as of 2026-08-02), plus INSP N°081–085 for the zones first affected or
  reactivated after that cut-off (Gombari, Bafwasende, Gety) and for the border zones with a
  documented 3–7 Aug confirmation (Aru 5 Aug, Logo 3 Aug). **Province totals** are obtained by
  **rolling WHO's window forward five days**: add the INSP provincial increments for 3–7 Aug
  (Ituri 320, North Kivu 56, Haut-Uélé 29, Tshopo 2 — which reconcile exactly with the national
  series, 4,209 − 3,802 = 407) and subtract the 13–17 Jul increments that drop out (national 304,
  split on WHO's own provincial shares — a **stated approximation**, since INSP does not report
  those days by province). Rescaled to 1,942. Result: **Ituri 1,615 · North Kivu 253 ·
  Haut-Uélé 70 · Tshopo 5 · South Kivu 0**, i.e. Haut-Uélé's exportation weight rises ~45%
  against WHO's 21-day table to 2 August. Top zones: Bunia 401, Nizi 286, Rwampara 264,
  Mongbwalu 228, Katwa 120, Lita 87, Nia-Nia 72.
- `T(z,g)` = OSRM road travel time in minutes (in-repo matrix, `retrieved_on 2026-03-17`).
- `s_g` = gateway throughput. For **Uganda these are the observed** mean daily passengers from
  the in-repo PoE file (Kamango/Busunga 1,308; Mutwanga/Mpondwe 1,047; Mahagi/Goli 593;
  Aru/Vurra 566; Ariwara/Odramacaku 448; Boga/Ntoroko 264; Binza/Busanza 131 — the script asserts
  these against the file; Tchomia's Lake Albert boat traffic at 150 is a prior). For every other
  neighbour `s_g` is a **structural prior** on the same passengers/day scale, **unchanged from
  the 2026-08-04 run** so that week-on-week movement is driven by epidemiology, not re-tuned
  priors.
- `D_g` implements the effective-distance model's fixed-throughput exit logic: a border post's
  daily traffic is shared among the origin zones that can reach it, so a high-volume post sitting
  in a dense road network (Goma–Gisenyi, Kinshasa–Brazzaville) offers only a small share of its
  traffic to a distant origin zone. Without `D_g` the model attributed almost as much coupling to
  Rwanda as to Uganda, contradicting WHO's corridor assessment.
- `chi_prov` = **exit-control multiplier, new this week**: Ituri / North Kivu / South Kivu 1.00
  (100% of planned points of entry and control activated on 7 Aug), **Haut-Uélé 1.25**
  (10/38 = 26.3% activated, no alert ever notified at its PoEs until 7 Aug, and none of that
  day's 9 alerts validated, isolated or referred), **Tshopo 1.15** (6/19 = 31.6%). The
  *direction* is evidenced; the *magnitude* is a **structural prior**, and deliberately modest
  because point-of-entry screening has yielded almost no detections anywhere (WHO, 2 Aug: "no
  confirmed case was identified through point-of-entry or point-of-control screening during the
  reporting period"), so the marginal effect of activation on exportation is small.
- `tau` = 450 minutes (≈ one long day's driving). Swept over 300/450/600/900 — §6.

**Hub channel.** `H_j` is a **structural prior** on the relative volume of long-range travel out
of the affected region into country *j* (regional trunk road + air + river), normalised to
Uganda = 1.00: Kenya 0.25, Rwanda 0.18, **Republic of the Congo 0.14**, South Sudan 0.12,
Tanzania 0.10, Zambia 0.06, Angola 0.06, Burundi 0.05, CAR 0.03. Uganda dominates because
Kampala is the market and medical-referral destination for Ituri and North Kivu and because this
is the channel that actually produced the 2026 Kampala cluster (cases moved ~1,000 km from Ituri
to Kampala, not across the adjacent border). **The Republic of the Congo value is the one prior
changed this week** (0.10 → 0.14): the hub term is the only channel in which the Congo-River
corridor can be represented, and two new in-repo items bear on it — IOM Multi-Country SitRep 12
(#78) reports IOM "expanding surveillance in Kinshasa following an alert involving a vessel
carrying approximately 200 passengers with a probable case", and WHO's 'Fleuve sans Ebola' project
trained 85 river shipowners in Tshopo on 3–4 Aug (npi #136); Flowminder's Kisangani release (#83)
flags Congo-River traffic and river ports "including settlements bordering the Republic of the
Congo" as surveillance priorities. `phi` = 0.50 (structural prior; swept 0.3/0.5/0.7).

**Ascertainment.** `alpha_j` = P(an importation is detected *and* laboratory-confirmed inside the
horizon). Because the forecast event is a *detected* confirmed case, better surveillance raises
it. **Structural prior** from the in-repo WHO readiness evidence: Uganda 1.15 (32 PoEs screening,
mobile laboratories at Bwera and Arua, mandatory digital Passenger Locator Forms, 42-day
post-declaration WHO monitoring), **Rwanda 1.12**, **Kenya 1.12**, **Zambia 1.05** (all three
completed repeat readiness assessments by 2 Aug — the only change from last week), Tanzania 1.00,
Angola 0.95, Republic of the Congo 0.90, South Sudan 0.85, Burundi 0.80, CAR 0.70 (the three
largest readiness gaps per #39). The average readiness score across WHO Priority 1 and 2 countries
has been **flat at 58% since 31 May 2026**, with 31 of 47 Member States having updated their
assessment.

**Calibration of the single absolute scale `kappa`.** Uganda has detected **no importation since
its last confirmed case on 21 June 2026** — 47 days = **6.714 weeks** to the anchor — while DRC
confirmed incidence rose from 1,048 to 4,209. With 0 events the Jeffreys Gamma(0.5, 6.714)
posterior mean *window-average* weekly hazard is 0.5/6.714 = **0.0745/wk** (down from 0.0833 last
week: one more week of zero). `kappa` is solved so that `lambda_Uganda`, evaluated on a
reconstructed window-average profile, equals it. The reconstruction uses the zone set affected by
the window midpoint (15 Jul 2026; `first_case_date ≤ 2026-07-15`) with anchor relative shares,
rescaled to the window-average 21-day incidence (4,209 − 1,048)/6.714 × 3 = **1,412**. Forward
hazards are evaluated on the **anchor** profile, so the August escalation of Haut-Uélé and the
border belt raises the forward hazard **endogenously** (anchor/calibration ratio **1.38**, up from
1.14 last week). Africa CDC dates Uganda's last case to 22 June rather than 21 June; using 22 June
changes the window by one day and no published probability.

**Reconciliation with the published model.** Chamla, Belizaire, Co, Jinadu, Mamadu and Atagbaza
(WHO), *Size of the 2026 Ebola outbreak and risk of cross-border spillover from Bundibugyo virus
in Ituri Province, DR Congo*, **Lancet Infect Dis, 25 June 2026**,
`doi:10.1016/S1473-3099(26)00320-8` (in-repo #5) reports 12-week importation probabilities
**Uganda 94.2%, South Sudan 69.3%, Rwanda 8.6%, Burundi 2.0%** → constant weekly hazards 0.2373,
0.0984, 0.00749, 0.00168. The published forecast is a **log-space blend**:

| | model h/wk | Lancet h/wk | weight on model | blended h/wk | 4-week P |
|---|---|---|---|---|---|
| Uganda | 0.1023 | 0.2373 | **0.80** | 0.1210 | 0.403 |
| South Sudan | 0.0128 | 0.0984 | 0.50 | 0.0354 | 0.134 |
| Rwanda | 0.0302 | 0.00749 | 0.50 | 0.0151 | 0.059 |
| Burundi | 0.0048 | 0.00168 | 0.50 | 0.0028 | 0.011 |

Weights: **Uganda 0.80 on the model**, because Uganda's own realised record is direct evidence
and *is* the calibration target — the Lancet hazard implies P(0 events in 6.714 weeks) = 0.16, so
it is discounted but not ignored. **0.50 for South Sudan, Rwanda and Burundi**, where neither
estimate has a realised event to anchor it. The blend also fixes the model's known weakness: the
OSRM car profile under-states travel time on the conflict-affected Butembo–Beni–Goma road, so the
raw model over-weights Rwanda (0.030/wk) relative to South Sudan (0.013/wk) — the opposite of both
WHO's corridor assessment and the Lancet ordering. The blend restores South Sudan ≫ Rwanda. For
the six neighbours the Lancet does not cover, the model hazard is published unchanged.

**Consistency of the published Uganda hazard with the observed zero.** At h = 0.1210/wk,
P(0 importations in 6.714 weeks) = 0.42 — fully compatible with what actually happened. At the
Lancet hazard it would be 0.16.

**Local transmission.** An importation in week *i* yields a **detected** onward generation by
week *k* with probability `q_j · f(k−i)`, so
`P_local_j(k) = 1 − PROD_{i≤k} (1 − h_j·q_j·f(k−i))`.

- `q_j` = P(≥1 secondary case | introduction). For a negative-binomial offspring distribution
  `P(≥1 secondary) = 1 − (1 + R/k)^(−k)`: **0.21** at R = 0.3, k = 0.5 (immediate isolation) up to
  **0.62–0.74** at R = 2.9 (delayed recognition) — the CDC EID 2015 scenarios. `q_j` is placed in
  that interval by readiness: Rwanda 0.22; Uganda, Kenya 0.25; Tanzania, Zambia, Angola 0.28;
  Republic of the Congo 0.32; South Sudan, Burundi 0.45; **CAR 0.50** (largest readiness gap).
  Unchanged from last week. Realised in-repo precedent supports the spread: Uganda's 15 imported
  cases produced **5 locally acquired cases** (4 of them health workers), while the imported cases
  in **France** and **Germany** produced **none**, WHO noting that the absence of secondary
  transmission after the France case "demonstrates the effectiveness of rapid public health
  measures".
- `f(d)` = P(the onward generation is confirmed within *d* further weeks) = **[0.05, 0.35, 0.72,
  0.90]**, from BDBV mean incubation **6.3 days** (Bongiovanni et al., Int J Infect Dis, final
  published version 6 Aug 2026, in-repo #22) plus the **10–16 day** average inter-case interval
  reported by US CDC (MMWR, 11 Jun 2026, #49). A second-generation case is therefore typically
  confirmed ~2 weeks after its index — which is why every `local_transmission` curve is near the
  floor at +1 and only becomes material at +3/+4.

**`ANY_NEIGHBOUR`** = `1 − PROD_j (1 − p_j)`, computed on the **unrounded** model values (four
neighbours sit below the 0.01 reporting floor, so multiplying floored values would manufacture a
spurious aggregate — ten floors of 0.01 alone would read as 0.10), then clipped into
`[max_j p_j , SUM_j p_j]` of the published rows so the aggregate stays coherent with them.
**Assumption: approximate independence across neighbours.** This over-states the union: a regional
surge, or one index case travelling onward through two countries (Ituri → Uganda → Kenya is the
obvious case), correlates the risks. The clip guarantees `max_i p_i ≤ ANY ≤ Σ_i p_i` at every
horizon (verified — §6).

**Reporting floor.** Probabilities are published to 2 dp with a floor of **0.01**. For Burundi,
CAR, Zambia and Angola, and for most `local_transmission` cells, the model value is below 0.005;
**0.01 there should be read as "at or below one percent", not as a precise estimate**. No event
here is judged impossible and none certain.

---

## 5. Per-neighbour driver assessment

Unrounded model diagnostics (from the script). `T_min` is the road travel time from the nearest
**active** DRC health zone to that neighbour's nearest border gateway; `L/L_UGA` is the land
coupling relative to Uganda's calibration value.

| Neighbour | nearest active zone → gateway | T_min (min) | days since that zone's last case | L/L_UGA | h/wk | **+4 imported** | **+4 local** |
|---|---|---|---|---|---|---|---|
| Uganda | Tchomia → Tchomia (PoE zone) | **0** | **4** | 1.371 | 0.1210 | **0.40** | 0.06 |
| South Sudan | Aru → Aru; Ariwara → Ariwara | **0** | **2** (Aru) / 18 (Ariwara) | 0.299 | 0.0354 | **0.13** | 0.03 |
| Rwanda | Lubero → Goma | 206 | 5 | 0.586 | 0.0151 | **0.06** | 0.01 |
| Kenya | (no land border; Uganda transit) | – | – | 0.082 | 0.0154 | **0.06** | 0.01 |
| Republic of the Congo | Kabondo → Gemena (real route is the river) | 1,362 | 11 | 0.003 | 0.0057 | 0.02 | 0.01 |
| Tanzania | Lubero → Uvira | 456 | 5 | 0.017 | 0.0050 | 0.02 | 0.01 |
| Zambia | Lubero → Pweto | 1,472 | 5 | 0.005 | 0.0030 | 0.01 | 0.01 |
| Burundi | Lubero → Uvira | 456 | 5 | 0.115 | 0.0028 | 0.01 | 0.01 |
| Angola | Lubero → Kahemba | 2,289 | 5 | 0.001 | 0.0026 | 0.01 | 0.01 |
| CAR | Isiro → Bili (Bas-Uélé) | 716 | **2** | 0.015 | 0.0013 | 0.01 | 0.01 |

**Uganda — 0.12 / 0.23 / 0.32 / 0.40 (imported); 0.01 / 0.01 / 0.03 / 0.06 (local).**
By far the highest, and up one step from 0.38 last week.
*Up:* WHO (2 Aug) still assesses the risk of international spread as high along corridors
"linking the outbreak to Uganda, South Sudan and other neighbouring countries"; Africa CDC repeats
in **every brief of 4–7 August** that Mahagi, Aru and Ariwara "require sustained cross-border
readiness even though Uganda's outbreak has been declared over". Four of the seven observed PoE
zones (Mahagi 593/day, Aru 566, Ariwara 448, Boga 264) are themselves currently affected — `T_min`
= 0, which no other neighbour has except South Sudan. **Tchomia**, on Lake Albert directly opposite
Ntoroko, had 24 cases in the WHO 21-day window and a confirmed case on 3 Aug (4 days before the
anchor). The DRC's own 21-day incidence rose to 1,942 and its weekly incidence to ~570, lifting the
anchor/calibration ratio to 1.38. And the realised event of **4 August** — the unswabbed body of a
Sudanese national transiting Ariwara → Uganda for burial — is exactly the exportation mechanism
that produced Uganda's own outbreak (health-care-seeking and funeral travel) and its most recent
case (a truck driver on the DRC–Uganda route, symptomatic for four days before isolation).
Realised precedent remains the strongest of any neighbour: **15 detected imported cases**, roughly
ten times the per-case exportation rate of the 2018–2020 Nord-Kivu outbreak.
*Down:* the **6.7-week zero** is real, is longer than last week's 6.0, and is the calibration
anchor — it pulled `kappa` down 11%. Official crossings have been closed to non-essential travel
since 27 May (last confirmed in force 19 July); 32 PoEs screening; mobile laboratories at **Bwera
and Arua**; holding facilities and mandatory digital Passenger Locator Forms; the DRC–Uganda
90-day cross-border plan with the **80-bed Kasenyi ETC** and a Ugandan-installed mobile laboratory
(technical evaluation 19 July) and the Aru cross-border ETC; and WHO's own **42-day
post-declaration monitoring runs to ~8 September**, i.e. across the entire forecast horizon, which
keeps ascertainment high. Against that, Uganda's screened traveller volumes are far below the May
peak (~4,772 at 32 PoEs vs ~17,700 in late May), and WHO notes "possible informal cross-border
movement **linked to the border closures**" while FEWS NET records that the closure pushed West
Nile trade informal — the closure displaces rather than eliminates the flow.
*Net:* 0.40 at +4, between the mobility model calibrated on the zero (0.35) and the Lancet's
four-week equivalent (0.66), and self-consistent with the observed zero (P(0 in 6.7 wk) = 0.42).

**South Sudan — 0.04 / 0.07 / 0.10 / 0.13; local 0.01 / 0.01 / 0.02 / 0.03.**
The clear second, and the neighbour whose **risk composition changed most** this week even though
its level did not.
*Up:* the only country besides Uganda that WHO names as "at high risk of importation" (26 Jul),
with the Ariwara–Aru–Mahagi corridor running "onward to **Eastern Equatoria State**". `T_min` = 0
via two frontier gateway zones, and **Aru recorded a new confirmed case (a community death
confirmed by swab) on 5 August**, two days before the anchor. The **Haut-Uélé** cluster is the new
driver: its 21-day weight rose ~45% in this reconstruction, WHO judges the outbreak "increasingly
established" there, **Gombari** became affected on 5 Aug on the Niania axis and hosts the province's
highest-volume control point (**Apodo, 3,177 crossings on 30 July, 19% of provincial traffic**),
and the province's border filter is failing (10/38 points activated; 9 alerts on 7 Aug, none
validated, isolated or referred; contact follow-up ~50%). Readiness gaps remain among the largest
of any neighbour (#39), `q = 0.45` is high, and UNHCR flags South Sudan among the countries at
elevated risk from refugee movements. The 4 August unswabbed body was that of a **South Sudanese
national**.
*Down:* **twelve weeks with zero realised importation** — the single strongest piece of contrary
evidence, and consistent with the 2018–2020 precedent of zero confirmed exportations to South
Sudan over 23 months. South Sudan is also the **most heavily prepared** neighbour: a readiness
tabletop exercise (13 Jun), WHO's first regional deployment, two treatment units assessed, a
five-day integrated master training-of-trainers for 80+ frontline workers in Juba, a **completed
repeat readiness assessment** with significant score improvement (19 Jul), and a regional
deployment re-added during the week to 2 Aug. The road network on the northern axis is far thinner
than the Uganda corridor, and the **Niania–Wamba axis movement closure plus 21-day quarantine
centre (5 Aug)** directly targets the route that seeded Gombari.
*Net:* the model hazard rose 8% and the land coupling 21%, but the blend with the fixed Lancet
hazard and another week of zero leave the published value at **0.13** — flat in level, with the
risk having migrated from the West Nile belt to the Haut-Uélé/Niania axis. `local_transmission`
reaches 0.03, the second highest, because `q = 0.45`.

**Rwanda — 0.02 / 0.03 / 0.04 / 0.06; local at the floor.**
*Up:* two very high-volume crossings (Goma–Gisenyi, Bukavu–Rusizi); WHO's Butembo–Beni–Goma
corridor "connecting the outbreak area with major population centres"; North Kivu running ~13% of
the 21-day national total with Katwa 110, Butembo 41, Beni 33 and Musienene 32 cases in the WHO
window and confirmations through 5 Aug; **Lubero** (first case 2 Aug) keeps active transmission
within 206 minutes' road time of the Rwandan border; and South Kivu — silent since 29 May — now has
a live contact network again after **an imported confirmed death from Tshopo generated new contacts
requiring follow-up** there, with contacts cantoned (31 Jul). Named among the high-risk
destinations in #39, and among the countries at elevated risk from refugee movement (#80).
*Down:* the Goma health zone's episode is **ended** (single case, 25 May, 74 days before the
anchor) and Miti-Murhesa is likewise ended — so there is still **no active transmission in a DRC
health zone that physically touches Rwanda**. Rwanda is WHO Priority 1B with a comparatively strong
health system and has now **completed a repeat readiness assessment** (2 Aug), which raised its
`alpha` to 1.12. The Lancet's 8.6%/12 weeks is the second lowest of the four modelled neighbours.
The raw model put Rwanda above South Sudan; the blend corrects that, and I still regard 0.06 as the
most uncertain single number in this forecast.

**Kenya — 0.02 / 0.03 / 0.05 / 0.06; local at the floor.** Structurally different: no land border,
so the coupling is the Uganda land channel attenuated by a transit factor (0.06) plus the largest
hub term after Uganda. *Up:* named among the higher-probability international gateway countries
(#16) and among the high-risk destinations in the continental ranking (#39); the Goli–Mahagi–Bunia
road runs on to Kenya with prevalent informal trade (SSHAP); Nairobi is the regional air and
transit hub; IOM's mobility-management footprint covers Kenya (#78); and its detection capacity is
good (isolation units and SOPs assessed 12 Jul; **repeat readiness assessment completed** by 2 Aug),
which *raises* the probability that any importation is confirmed. *Down:* two borders must be
crossed, and Uganda's own screening regime stands between the epicentre and Kenya. Insensitive to
`tau` (no land gateway); moves 0.046–0.075 across the sweep.

**Republic of the Congo — 0.01 / 0.01 / 0.02 / 0.02, and the neighbour whose risk moved most in
relative terms (h/wk 0.0038 → 0.0057, +50%).** The road kernel is the wrong instrument here: the
real corridor is the **Congo River** — Kisangani (Tshopo) downstream to Kinshasa and across to
Brazzaville — which only the hub term can represent. New evidence this week: IOM is **expanding
surveillance in Kinshasa following an alert involving a vessel carrying ~200 passengers with a
probable case** (#78); WHO trained 85 river shipowners in Tshopo under 'Fleuve sans Ebola' (3–4
Aug); Flowminder flags Congo-River traffic and river ports "including settlements bordering the
Republic of the Congo" (#83); and Tshopo's affected-zone count rose to six with **Bafwasende**
(5 Aug) and Kabondo, where the zone's case was "detected in a body transported into the zone".
*Down:* Tshopo's activity is still tiny (≈5 cases in the anchor 21-day window), Makiso-Kisangani,
Lubunga and Mangobo are all silent (>21 days), the Kinshasa vessel case is **probable, not
confirmed**, and no confirmed case has ever been reported in Kinshasa. WHO Priority 2. **This is
the neighbour most likely to be under-estimated by the model's structure**, and confirmation of the
Kinshasa alert is the single leading indicator that would move it most (§7).

**Tanzania — 0.01 / 0.01 / 0.01 / 0.02.** Coupled only via Lake Tanganyika ferries (Kalemie,
Uvira → Kigoma) at 456+ minutes from the nearest active zone, plus air. WHO Priority 2; among the
high-risk destinations in #39 (largely on air mobility); one of the six countries with a completed
repeat readiness assessment. No active transmission anywhere near Tanganyika province.

**Burundi — 0.01 at every horizon.** Coupled only through Uvira/Gatumba, 456 minutes from the
nearest active zone (Lubero, ~800 km north). South Kivu has had **no confirmed case since 29 May
2026**, although the imported Tshopo death has re-created a contact network there. WHO Priority 1B,
one of the three largest readiness gaps (#39), with a regional preparedness deployment ongoing
since 19 July — so `q = 0.45` is high, but the importation hazard itself is very low. The Lancet
puts Burundi at 2.0% over **12** weeks, i.e. ~0.7% over four. UNHCR flags Burundi among the
countries at elevated risk from refugee movement.

**Zambia — 0.01; Angola — 0.01.** Both 1,470–2,290 minutes' road time from the nearest active zone
(Haut-Katanga, Kongo Central and Kwango are entirely unaffected) and neither appears in any
WHO-named corridor. Both WHO Priority 2 and both in the continental high-risk list (#39) chiefly
through air mobility and, for Zambia, the Lubumbashi–Kasumbalesa trunk road. Both have now
completed repeat readiness assessments (Zambia joining on 2 Aug, raising its `alpha` to 1.05).
Non-zero but ≤1%.

**Central African Republic — 0.01 at every horizon, but the fastest-*rising* risk in relative
terms after the Republic of the Congo.** The Haut-Uélé cluster is expanding north-west along WHO's
Bunia–Mongbwalu–Wamba–Isiro corridor towards Bas-Uélé, and **Isiro had a confirmed case two days
before the anchor**. Bas-Uélé is now generating suspected cases: **Tshopo's laboratory received and
unpacked 12 samples from Bas-Uélé suspected cases on 3 August** and continued receiving Bas-Uélé
samples on 6 August, the province depending entirely on Tshopo for confirmation. Flowminder ranks
Bondo (Bas-Uélé) 35th in Kisangani connectivity and notes it "has crossings into the Central
African Republic"; REACH (20 Jul) identifies new risk routes along National Route 4 towards Buta,
Dulia, Bondo and Satema. INSP/COUSP and WHO ran a joint preparedness mission to Buta on 26 July
from an explicitly low base. *Down:* the actual CAR crossings on that axis (Bondo, Monga, Bili,
Yakoma) are minor bush posts and Isiro → Bili is 716 minutes; the one high-volume crossing
(Zongo–Bangui) is ~1,800 minutes away. CAR carries the **largest readiness gap of any neighbour**
(#39) and therefore the **highest `q` = 0.50** and the lowest ascertainment (`alpha` = 0.70): an
importation there is the least likely to be caught early and the most likely to become local
transmission. Its rows sit at the floor only because the importation hazard is so small.

**Countervailing measures common to all neighbours.** WHO and Africa CDC continue to advise
**against** travel or trade restrictions in line with the IHR and AU instruments, and Africa CDC
explicitly calls for "borders to be kept open safely" with maintained screening and referral
around Mahagi, Aru and Ariwara — while 18 countries maintained advisories, entry restrictions,
screening, quarantine requirements or transport disruptions. Regional preparedness is coordinated
through the Continental BDBV Incident Management Support Team (Kampala, 27 June) under "One Plan,
One System, One Report" covering 11 additional high-risk countries; all ten Priority 1 and 2
countries have completed and shared contingency plans; IHR National Focal Point profiles are
updated; European and US policies have converged on risk-based management and exposure-based
monitoring rather than routine border screening (#74). Against that, the Priority 1+2 average
readiness score has been **flat at 58% since 31 May**, only 31 of 47 Member States have updated
their assessment, and #61 records that EAC preparedness rests on donor funding that has been
declining since 2025.

---

## 6. Reality checks

**Against the published model.** The Lancet SEIRD 12-week probabilities imply four-week
equivalents of Uganda 0.66, South Sudan 0.34, Rwanda 0.03, Burundi 0.007. This forecast gives
0.40 / 0.13 / 0.06 / 0.01 — lower for Uganda and South Sudan (neither has produced an importation
in the 6.7 and ~12 weeks respectively since that model was calibrated to 598 cases on 8 June),
slightly higher for Rwanda and Burundi. Ordering preserved.

**Against historical precedent.** The 2018–2020 Nord-Kivu outbreak reached a comparable final size
on the same border and exported only **4 confirmed cases to Uganda** in ~23 months (≈0.02
introduction events/week) and **zero** to Rwanda, Burundi, South Sudan or Tanzania. That argues
strongly for keeping the non-Uganda neighbours low, and this forecast does. But the 2026 outbreak
has already exported **15 detected cases to Uganda in ~5 weeks** plus two intercontinental exports
(France, Germany), so Uganda's 0.40 is not in tension with history; the rest of the set is anchored
by it.

**Against the continental ranking.** #39 finds neighbours account for **85%** of estimated
continental importation risk, with high-risk destinations South Sudan, Rwanda, Kenya, Tanzania,
Zambia, Ethiopia, Burundi, Angola and CAR, and readiness gaps largest in South Sudan, Burundi and
CAR. The ordering here — South Sudan ≫ Rwanda ≈ Kenya > Republic of the Congo ≈ Tanzania >
Burundi ≈ Zambia ≈ Angola ≈ CAR — is consistent with it.

**Against WHO's own statement.** WHO SitRep 12 records that **"no new international spread was
detected during the reporting period"** — the direct observational counterpart of the low
probabilities published for eight of the ten neighbours.

**Parameter sensitivity (+4 `imported_case`, sweeping `tau` ∈ {300, 450, 600, 900} min and
`phi` ∈ {0.3, 0.5, 0.7}).** Uganda 0.403–0.403 (the calibration target, so insensitive by
construction); South Sudan 0.124–0.146; Kenya 0.046–0.075; Rwanda 0.051–0.072; Republic of the
Congo 0.013–0.034; Tanzania 0.012–0.027; Zambia 0.007–0.018; Angola 0.006–0.015; Burundi
0.010–0.014; CAR 0.003–0.010. **Every published value stays within ±0.02 of its published cell
across the whole 12-point grid, and the ordering of the top two is unchanged at every grid point**
(South Sudan's minimum, 0.124, exceeds Kenya's and Rwanda's maxima, 0.075 and 0.072). The only
rank exchanges anywhere in the grid are between the Republic of the Congo and Tanzania, and
between Zambia and Angola — pairs that share a published cell (0.02 and 0.01 respectively).

**Coherence (verified twice — inside the model and by an independent re-read of the written CSV).**
88 rows; header exact; all probabilities in [0, 1] at 2 dp; non-decreasing +1→+4 for every
neighbour and event; `local_transmission ≤ imported_case` at every neighbour/horizon; no 0.00 and
no 1.00; DRC absent from `neighbour_country`. `ANY_NEIGHBOUR` bounds:

| event | horizon | max_i p_i | ANY | Σ_i p_i |
|---|---|---|---|---|
| imported_case | +1 | 0.12 | **0.19** | 0.26 |
| imported_case | +2 | 0.23 | **0.35** | 0.42 |
| imported_case | +3 | 0.32 | **0.48** | 0.58 |
| imported_case | +4 | 0.40 | **0.58** | 0.73 |
| local_transmission | +1 | 0.01 | **0.01** | 0.10 |
| local_transmission | +2 | 0.01 | **0.02** | 0.10 |
| local_transmission | +3 | 0.03 | **0.07** | 0.13 |
| local_transmission | +4 | 0.06 | **0.12** | 0.17 |

---

## 7. Leading indicators to watch

1. **Confirmation of the Kinshasa vessel alert.** IOM is expanding surveillance in Kinshasa after
   an alert involving a vessel with ~200 passengers and a *probable* case. A confirmed case in
   Kinshasa would put active transmission directly across the river from Brazzaville and would
   move the Republic of the Congo from ~0.02 into the 0.05–0.10 range — the largest single
   discrete jump available in this forecast.
2. **Any confirmed case in Uganda's West Nile districts (Arua, Zombo, Yumbe, Nebbi, Madi-Okollo)
   or Ntoroko/Kasese.** A Ugandan re-introduction would arrive there rather than in Kampala,
   because the Ariwara–Aru–Mahagi and Tchomia/Lake Albert corridors feed West Nile and Ntoroko
   directly. Watch positivity at the **Bwera and Arua** mobile laboratories and whether Uganda's
   PoE throughput or post-declaration surveillance intensity falls once WHO's 42-day monitoring
   ends (~8 September).
3. **Haut-Uélé's northern axis: Gombari, Isiro, Wamba, Pawa, Boma Mangbetu — and the first
   confirmed case in a DRC health zone that physically touches South Sudan (Aba, Faradje, Doruma,
   Dungu).** Haut-Uélé's 21-day weight rose ~45% this week, its point-of-entry network covers
   26.3% of planned sites, and its 7 August alerts went unreferred. A confirmed case in a frontier
   zone would collapse South Sudan's `T_min` contribution and roughly double the corresponding
   land coupling. Watch also whether the **Niania–Wamba movement closure and 21-day quarantine
   centre** are actually implemented, and whether Haut-Uélé contact follow-up recovers from ~50%.
4. **The Bas-Uélé samples.** Twelve suspected-case samples from Bas-Uélé reached the Tshopo
   laboratory on 3 August with more on 6 August, and Bas-Uélé has no laboratory of its own. A
   first confirmed case in Bas-Uélé — especially in **Bondo, Monga, Bili or Ango** — is the
   trigger for CAR.
5. **Case counts in Mahagi, Ariwara, Aru, Adja, Aungba, Logo and Tchomia.** These seven zones are
   the exportation engine for both Uganda and South Sudan. Aru's 5 August case and Logo's 3 August
   case (its first since 24 July) show the belt is still live; sustained growth there is the
   fastest route to a materially higher Uganda and South Sudan hazard.
6. **Whether intercepted bodies are swabbed.** The 4 August cross-border body transfer went
   unswabbed, and the national proportion of intercepted bodies swabbed has oscillated between 0%
   and 100% week to week. This single operational indicator is the best available proxy for how
   much undetected exportation the border is passing.
7. **The Lubero–Rutshuru–Goma axis.** Lubero's first case (2 Aug) is the closest active
   transmission has come to Rwanda. Confirmed cases in Lubero, Kayna, Rutshuru, Kirotshe or Goma
   would move Rwanda from ~0.06 into the 0.15–0.25 range.
8. **The IHR Emergency Committee meeting of 18 August 2026** and its updated Rapid Risk Assessment
   — a defined decision point for the PHEIC and temporary recommendations, falling inside horizon
   +1/+2. Also watch whether WHO's regional risk level, Africa CDC's HIGH risk level or the
   Priority 1+2 average readiness score (stuck at 58%) move.
9. **Whether Uganda reopens its DRC border.** Reopening would cut informal crossing but sharply
   raise measured formal flow; either way the composition of the Uganda hazard changes and the
   calibration should be revisited. The border-closure status has not been re-confirmed in-repo
   since 19 July.

---

## 8. Change from the prior run (2026-08-04)

The prior forecast is a **prior only**; nothing was copied.

| | 2026-08-04 | 2026-08-11 |
|---|---|---|
| Anchor | 2026-08-02 (3,802 confirmed) | **2026-08-07** (4,209 confirmed) |
| Anchor 21-day national incidence | 1,570 (est.) | **1,942** |
| Affected health zones | 51 | **53** (Gombari, Bafwasende) |
| Uganda zero-importation window | 6.0 weeks | **6.714 weeks** (`kappa` −11%) |
| Anchor/calibration incidence ratio | 1.14 | **1.38** |
| Haut-Uélé 21-day weight | 41 cases | **70** (+45% vs WHO's table to 2 Aug) |
| New model element | – | **`chi_prov` exit-control multiplier** (Haut-Uélé 1.25, Tshopo 1.15) |
| Priors changed | – | `HUB[RoC]` 0.10 → **0.14**; `alpha` Rwanda/Kenya 1.10 → **1.12**, Zambia 1.00 → **1.05** |
| Uganda +4 imported | 0.38 | **0.40** |
| South Sudan +4 imported | 0.13 | **0.13** (level flat, composition shifted to Haut-Uélé) |
| Rwanda / Kenya +4 | 0.06 / 0.06 | **0.06 / 0.06** |
| Republic of the Congo h/wk | 0.0038 | **0.0057** (+50%; published cell still 0.02) |
| `ANY_NEIGHBOUR` +4 imported | 0.55 | **0.58** |
| `ANY_NEIGHBOUR` +4 local | 0.11 | **0.12** |

The aggregate rose because DRC incidence kept rising (anchor/calibration ratio 1.14 → 1.38) and
because Haut-Uélé's poorly filtered northern axis gained weight; it did not rise more because
Uganda logged a seventh consecutive week without a detected importation, which pulled the single
calibration constant down. `source_countries` and the neighbour set are unchanged from the
2026-08-04 run.

---

## 9. Key uncertainties, and what is prior rather than evidence

**Explicitly labelled structural priors** (not derived from in-repo evidence):

- All **non-Uganda gateway throughput values `s_g`**. Only the seven DRC→Uganda PoE volumes are
  observed. Everything for South Sudan, Rwanda, Burundi, Tanzania, Zambia, CAR, Republic of the
  Congo and Angola is a prior on the same passengers/day scale, and Tchomia's Lake Albert boat
  volume is a prior too. This is the largest single source of uncertainty in the relative ordering
  below Uganda, and it is why the Lancet blend matters.
- The **hub-connectivity vector `H_j`** and the hub share `phi` = 0.50 — including the Republic of
  the Congo increase to 0.14, whose *direction* is evidenced (Kinshasa vessel alert, river-operator
  training, Flowminder river-port flag) but whose *magnitude* is judgement.
- The **`chi_prov` exit-control multiplier** (Haut-Uélé 1.25, Tshopo 1.15). Direction evidenced by
  the point-of-entry activation gap and the unreferred Haut-Uélé alerts; magnitude is a prior,
  kept deliberately modest because PoE screening detects almost nothing anywhere.
- The **Kenya transit attenuation** (0.06) and, more fundamentally, **Kenya's inclusion in the
  neighbour set at all** — it has no DRC land border.
- The **ascertainment vector `alpha_j`** and the **onward-transmission vector `q_j`** (the latter
  bounded by the CDC EID branching-process interval, but placed within it by judgement).
- The **exponential travel-time kernel** with `tau`, and the identification of which DRC health
  zone serves as each neighbour's border gateway (static border geography, used as reference only).
- The **13–17 July provincial split** used to roll WHO's 21-day window forward (national 304 split
  on WHO's own provincial shares), the **5 August provincial split** (national 80 allocated on the
  mean mix of the four surrounding days), and the **calibration-window zone reconstruction** for
  15 July 2026. All three are stated approximations; no zone-level 21-day table exists in-repo for
  those dates.
- The **log-space blend weights** (0.80 for Uganda, 0.50 for the others).

**Substantive uncertainties:**

1. **The 6.7-week Uganda zero is the load-bearing observation and may be a detection artefact.**
   Uganda's outbreak was declared over 14 days before `forecast_date`, and its screened traveller
   volumes are already ~4× below the May peak. If surveillance intensity has fallen, the true
   importation hazard exceeds the observed zero and Uganda's 0.40 is too low. Conversely, if the
   closure and PoE regime genuinely works, it is too high. WHO's 42-day post-declaration
   monitoring, running through ~8 September, partly offsets the first risk, and `alpha` = 1.15
   encodes that.
2. **Ascertainment cuts both ways for the readiness-gap countries.** The forecast event is a
   *detected, laboratory-confirmed* case. South Sudan, Burundi and CAR have the highest porosity
   *and* the weakest detection; an importation there could remain invisible for the whole four
   weeks. Their `imported_case` probabilities are therefore biased **downward relative to true
   introduction risk**, while their `local_transmission` probabilities are the more informative
   number.
3. **OSRM travel times are optimistic and static** (`retrieved_on 2026-03-17`, car profile on
   OpenStreetMap). The Butembo–Beni–Goma road runs through conflict-affected territory with
   armed-group checkpoints, so the 206-minute time to Goma understates real travel. This inflated
   Rwanda in the raw model; the Lancet blend is the correction, but the residual Rwanda value
   remains the least well-determined number here.
4. **No 2026 cross-border OD matrix exists in the mirror.** The IDP layer ends 2025-12-22, the
   Flowminder short-trip layers are cohort aggregates rather than OD matrices, the March Flowminder
   inflow/outflow pair is byte-identical, and the April 2026 matrix is DRC-internal. The PoE file's
   observation window is undocumented and its means are unweighted across 1–4 sitreps per post.
   Cross-border coupling for nine of the ten neighbours therefore rests on priors, not measurement.
5. **The DRC epidemic's growth is partly a data artefact.** INSP flagged the 22 July jump (+369 in
   one day) as mainly the integration of harmonised Ituri and North Kivu provincial databases, and
   WHO attributed 272 of the 839 cases added in the week to 26 July to retrospective
   reconciliation; on 4 August the national death cumulative advanced by only 50 against 52 deaths
   reported that day because a two-unit North Kivu over-count carried from the previous edition was
   corrected. The hazard scales linearly with `A_tot`, so any further
   reconciliation step will move these probabilities without any real change in exportation
   pressure.
6. **WHO's own SitRep 12 health-zone table is internally inconsistent.** Its zone 21-day counts sum
   to ~1,807 against a narrative total of 1,867, its provincial percentages do not match its zone
   sums, and its "ten health zones with the largest increases" figures differ from its 21-day
   column (Nizi 271 vs 285, Mongbwalu 216 vs 207). It also names Rungu and Vuhovi among nine zones
   with no case in three weeks while its own table gives each one case in the previous 21 days, and
   dates Kambala's last case to 30 May against 30 June elsewhere. The table values are used; the
   discrepancies are ~3% and affect composition, not ordering.
7. **Independence in `ANY_NEIGHBOUR` is wrong in the conservative direction.** A regional surge
   correlates the risks, and one index case travelling Ituri → Uganda → Kenya would produce two
   correlated events. The published aggregate (0.58 at +4 for `imported_case`) should be read as an
   upper-leaning estimate within its `[0.40, 0.73]` bounds.
8. **BDBV-specific gaps.** There is still **no BDBV-specific evidence on viral persistence in
   survivors or on duration of infectiousness** (#22, final version 6 Aug 2026), which matters for
   flare-up risk and for how much reassurance Uganda's end-of-outbreak declaration carries; no
   documented human pre-symptomatic BDBV transmission has been reported, but the small number of
   outbreaks cannot exclude it. The molecular-clock anomaly and detection-ceiling questions (#20,
   #11) mean the true infectious prevalence driving `A_z` may be understated.
9. **Four neighbours are published at the 0.01 floor** (Burundi, CAR, Zambia, Angola). Their true
   model values are 0.011, 0.005, 0.012 and 0.010 — differentiated in §5's table but not at 2-dp
   resolution. They should be compared there, not in the CSV.
10. **Uganda's own last-case date differs by one day between sources** (Uganda MoH dashboard
    2026-06-21; Africa CDC "no new confirmed case since 22 June"). The dashboard is used; the
    difference changes no published probability.
