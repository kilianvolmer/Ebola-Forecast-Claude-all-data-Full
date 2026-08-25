# 2026 Bundibugyo virus disease — combined five-deliverable forecast, 2026-08-25

One pass, one shared frame, one Monte Carlo. All five CSVs are drawn from the same
simulated paths and the same reporting-rate draws, so the Step-4 coherence relations
hold structurally rather than by hand-adjustment.

| deliverable | file |
|---|---|
| numbers | `forecasts/all/numbers/2026-08-25_full.csv` |
| turning points | `forecasts/all/turning_points/2026-08-25_full.csv` |
| spillover | `forecasts/all/spread/2026-08-25_full.csv` |
| underreporting (nowcast) | `forecasts/all/underreporting/2026-08-25_full.csv` |
| late reporting (backfill) | `forecasts/all/future_underreporting/2026-08-25_full.csv` |

Scripts (all re-runnable, seed `20260825`):

* `reasoning/2026-08-25_all-forecast-full_fit.py` — series repair, day-of-week factors,
  NB trend fits, growth→R conversion. Writes `…_fit.json`.
* `reasoning/2026-08-25_all-forecast-full_model.py` — the shared 300,000-path Monte Carlo
  producing all five deliverables. Writes `…_frame.json`.
* `reasoning/2026-08-25_all-forecast-full_write_csv.py` — CSV writer.
* `reasoning/2026-08-25_all-forecast-full_validate.py` — 315 automated self-checks
  (all pass).

---

## 1. Sources

### 1.1 Outbreak data — in-repo only

| file | what was taken |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | INSP SitRep daily national cumulative confirmed cases / deaths / recoveries, 2026-05-14 → 2026-08-22 |
| `data/processed/DRC_numerical_data_daily_metadata.json` | provenance: authoritative GitHub CSVs `INRB-UMIE/BDBV2026-Data` run to 2026-08-20 (cases 5,375 / deaths 2,557 / recovered 1,167); later days come from an INSP "grid" fallback scrape with per-day `post_url`/`pdf_url` |
| `data/spread-summaries/spread_summary.json` | INSP SitRep narrative (DRC country entry, 141 reports, latest report date 2026-08-23 for reporting day 2026-08-22): daily new confirmed, community vs treatment-centre deaths, provincial split, affected health zones, national cumulative totals |
| `data/context-summaries/context_summary.json` | `surveillance_data_quality` entries: alert management, contact follow-up, retrospective reconciliation, ring-opening rates |
| `data/npi-summaries/npi_summary.json` | points of entry/control volumes and functionality, contact follow-up by province, safe-and-dignified-burial and death-alert operations, laboratory positivity |
| `data/pharma-summaries/pharma_summary.json` | Ervebo consignment (16,520 doses, N'djili 2026-08-21); CTE capacity and saturation |
| `data/web_research/{effectiveness,acceptance,other_findings}_summary.json` | detection-rate estimates, contact-tracing coverage discrepancies, Uganda end-of-outbreak declaration, Ervebo licensing status, batch-reconciliation caveat |
| `data/raw/bdbv2026_mobility_data/README_bdbv2026_mobility_data.md` + `data/cross-border-movements/processed/cross_border__poe_passengers__static.csv` | Uganda-bound point-of-entry passenger volumes by DRC health zone (Imperial MRC GIDA, report 2026-05-18) |
| `data/processed/uganda/numerical_data_uganda_cases.csv`, `…_numerical_values.csv`, `…_metadata.json` | Uganda MoH dashboard, series 2026-05-15 → 2026-07-28 (as-of 2026-07-28, "updated 28 days ago") |

### 1.2 Methods and parameters — web (cited; **no** outbreak figure taken from the web)

| source | used for |
|---|---|
| WHO Ebola Response Team, *NEJM* 2014 — <https://www.nejm.org/doi/full/10.1056/NEJMoa1411100> | generation interval, gamma mean 15.3 d, sd 9.3 d |
| Wallinga & Lipsitch 2007 | `R = (1 + r·Tg/κ)^κ`, `κ = (Tg/sd)² = 2.707` |
| Althaus, *Lancet Infect Dis* 2015 — <https://www.thelancet.com/journals/laninf/article/PIIS1473-3099(15)70135-0/fulltext> | EVD offspring negative-binomial dispersion **k = 0.18** (95% CI 0.10–0.26); 72% of cases infect nobody |
| CDC, *Emerg Infect Dis* 21(8) 2015 — <https://wwwnc.cdc.gov/eid/article/21/8/15-0170_article> | branching-process outbreak risk after an EVD introduction; controlled Rc 0.1–0.3 |
| Höhle & an der Heiden, *Biometrics* 2014 — <https://staff.math.su.se/hoehle/pubs/hoehle_anderheiden2014-preprint.pdf>; Lawless 1994 | nowcasting the reporting triangle under right truncation (the 3.5 structure) |
| CDC MMWR Suppl 63(3) 2014 — <https://www.cdc.gov/mmwr/preview/mmwrhtml/su6303a1.htm> | 2.5× underreporting correction factor used in West Africa 2014 (external prior for 3.4) |
| Dalziel et al., *PLOS NTD* 2018 — <https://journals.plos.org/plosntds/article?id=10.1371/journal.pntd.0006161> | EVD reporting rates vary strongly in space and time → wide intervals in 3.4 |
| Chamla et al., *Lancet Infect Dis* 2026 — <https://www.thelancet.com/journals/laninf/article/PIIS1473-3099(26)00320-8/fulltext> | **method only**: daily Poisson importation hazard = infectious prevalence × cross-border mobility × PoE detection sensitivity × travel-while-infectious. None of that study's numeric outputs is used. |
| CDC Ebola/Bundibugyo FAQ — <https://www.cdc.gov/ebola/faq/index.html>; CEPI — <https://cepi.net/bundibugyo-virus-what-it-and-what-it-not> | historical BDBV CFR: Uganda 2007 ≈ 25%; DRC (Isiro) 2012 ≈ 36–58% |

---

## 2. Series repair (why the anchor is not what the raw CSV shows)

`data/processed/DRC_numerical_data_daily.csv` is authoritative through **2026-08-20**
(the GitHub INSP CSVs). After that it is filled by a grid scraper that mis-assigned
indicator labels. Cross-checking against the INSP SitRep narrative in
`spread_summary.json` (same PDFs, read as prose) resolves every one:

| date | raw CSV row (cases, deaths, recovered) | narrative / repair |
|---|---|---|
| 2026-08-06 | 5, 53, 3 | SitRep n°084 grid garbage — dropped entirely |
| 2026-08-12 | 4665, **634**, 2184 | deaths = **2184** (634 is a different tile) |
| 2026-08-13 | 4727, **749**, 2214 | deaths = **2214** |
| 2026-08-14 | 4843, **777**, 2272 | deaths = **2272** |
| 2026-08-16 | 5021, —, 1061 | deaths = **2378** (narrative n°094) |
| 2026-08-18 | 5208, —, 2476 | deaths = **2476** |
| 2026-08-21 | **2606**, —, **5458** | cases = **5458**, deaths = **2606** (labels swapped) |
| 2026-08-22 | **2642**, —, 1200 | deaths = **2642**; cases missing from the grid |

The 2026-08-22 case total is recovered verbatim from SitRep **n°0100**:
"…55 new confirmed cases … One additional confirmed case was added to the Haut-Uélé
cumulative following data correction … the national cumulative total reaches
**5,514** confirmed cases and **2,642** confirmed deaths (case fatality **47.9%**)."
5,458 + 55 + 1 = 5,514 ✓; 2,606 + 36 = 2,642 ✓. Both repaired series are monotone.

---

## 3. Shared frame (Step 2) — identical in every CSV

* `forecast_date` = **2026-08-25** (Tuesday, from the run context).
* Reporting week ends **Sunday** (verified: WHO/INSP epidemiological weeks; 2026-08-23,
  08-30, 09-06, 09-13, 09-20 are all Sundays).
* `anchor_date` = **2026-08-22** — the latest reporting day for which *both* metrics are
  reliable for DRC (INSP SitRep n°0100).
* Anchors: **DRC 5,514 confirmed cases / 2,642 confirmed deaths** (CFR 47.91%);
  **Uganda 20 confirmed cases / 2 deaths** (MoH dashboard, series to 2026-07-28).
* Horizons: `+1` 2026-08-30 (**8** days), `+2` 2026-09-06 (**15**), `+3` 2026-09-13
  (**22**), `+4` 2026-09-20 (**29**). `+0` = anchor_date.
* `current_week_ending` = **2026-08-23**.
* Affected set = **DRC; Uganda**. Neighbour set = **Republic of the Congo, Central
  African Republic, South Sudan, Rwanda, Burundi, Tanzania, Zambia, Angola, Kenya**.

### Why Uganda stays in the affected set

In-repo evidence (`data/web_research/effectiveness_summary.json`,
`other_findings_summary.json`) records that **Uganda declared the outbreak over on
2026-07-28**; last confirmed case 2026-06-21; MoH snapshot: 0 active contacts,
821 of 831 contacts completed 21-day follow-up, 20 cases / 18 recoveries / 2 deaths.
So Uganda has *no* ongoing transmission — strictly it is closed, not merely contained.
It is retained because (a) the task frame fixes the affected set and the neighbour set
excludes Uganda, and (b) Uganda is inside WHO's 90-day enhanced-surveillance window
after an end-of-outbreak declaration (ends ≈ 2026-10-26), during which resurgence and
re-importation remain live risks. **Consequence:** Uganda's DRC→Uganda re-importation
hazard does *not* appear in `spread/`; it is carried instead by Uganda's numbers upside
and by its `reacceleration` probabilities. The shadow value, so it can be compared with
the neighbour probabilities, is **P(≥1 re-imported confirmed case in Uganda by +4)
= 0.24** (see §7). Combined cross-border risk over the four weeks, Uganda plus the nine
neighbours: 1 − (1−0.2722)(1−0.2412) = **0.448**.

---

## 4. Current state and regime (the read that drives everything)

### 4.1 Weekly reported confirmed cases, Sunday-ending (repaired series)

| week ending | 07-05 | 07-12 | 07-19 | 07-26 | 08-02 | 08-09 | 08-16 | 08-23 |
|---|---|---|---|---|---|---|---|---|
| new cases | 321 | 339 | 460 | **839** | 540 | 579 | 640 | 493 (6 of 7 days) |
| new deaths | 142 | 198 | 248 | **470** | 270 | 304 | 367 | 264 (6 of 7 days) |
| death:case | 0.44 | 0.58 | 0.54 | 0.56 | 0.50 | 0.53 | 0.57 | 0.54 |

The week to 07-26 is inflated by a single-day jump of +369 on 2026-07-22. WHO quantified
that episode: of the 839 cases and 470 deaths added in that week, **272 cases (32.4%)
and 174 deaths (37.0%) came from retrospective data reconciliation** rather than new
infections (in-repo, `context_summary.json` surveillance narrative). That interval is
excluded from the long fit window and is the calibration for the batch-reconciliation
term in the simulation.

Rolling 7-day sums of daily reported cases, last fortnight: 640, 656, 642, 625, 648,
615, **569**. Only the final window (08-16→08-22) is below 600, and it is driven by a
single low day (08-22 = 56 confirmations, Ituri 35). The level read is therefore
**≈ 600–630 per week**, not 569.

### 4.2 Trend fit

`…_fit.py` fits a negative-binomial log-linear trend to interval increments with a
shrunk day-of-week offset (empirical-Bayes shrinkage 0.5 toward 1, because each weekday
has only 5–7 observations), merging each reporting-gap interval with its catch-up day
so the 2026-08-09 +172 rebound after the 08-05→08-08 gap is not read as growth.

| window | n | level at anchor | growth | Rt (Tg 15.3 d, sd 9.3 d) |
|---|---|---|---|---|
| from 07-13, 07-22 batch excluded | 30 | 90.7/day | +4.5%/wk | 1.100 |
| from 07-27 | 19 | 88.5/day | +4.0%/wk | 1.088 |
| from 07-31 | 18 | 88.6/day | +4.1%/wk | 1.091 |
| from 08-04 | 14 | 82.0/day | −5.5%/wk | 0.882 |
| local level, trailing 7 d | — | 81.3/day | 0 | ≈1.00 |

Bayesian model averaging (weights 0.12 / 0.23 / 0.23 / 0.19 / 0.23) →
**85.9 cases/day (601/week), +1.30%/week, Rt ≈ 1.04**, with the between-window spread
(from −5.5% to +4.5% per week) carried as the dominant uncertainty. The honest read is
**a high plateau with marginal growth, growth rate not distinguishable from zero.**

### 4.3 Qualitative drivers weighed (all in-repo)

Pushing up: two newly affected health zones in the last week (Viadana, Bas-Uélé,
2026-08-18; **Mutwanga**, North Kivu, 2026-08-21 — the Mpondwe corridor zone); North
Kivu's share of new confirmations rising to 21.8% (107 of 491 in the 6 days to 08-22)
from ~12–15%; contact tracing reaching only 10–16% of *expected* contacts and <10% of
cases arising from known contacts; only 21–23 of 115–171 rings opened in Ituri;
Bas-Uélé contact follow-up 51–53%, Haut-Uélé 65–78%; five Haut-Uélé points of control
on strike for non-payment; attacks on responders 17–19 August; CTEs saturated at Bambu,
Nizi, Wamba (140%) and Isiro (120%); 25 Ituri patients receiving no food support.

Pushing down: laboratory decentralisation (Ituri positivity down from 38–63% in
mid-July to 16–27% on 18–22 August); bed capacity expanding (national target 3,000 beds
in 12 weeks); >21,000 community health workers trained; Aru health zone with no new case
for ~two weeks to 07 August; several health zones now "silent"/"ended".

**No pharmaceutical effect is assumed.** The first 16,520 Ervebo doses arrived at
N'djili on 2026-08-21 (of 70,000 released by the ICG; 20,000 earmarked for a phase 3
trial). Ervebo is licensed against *Zaire* ebolavirus only; WHO states it is not known
whether it protects against Bundibugyo in humans; no dose had been administered as of
the 2026-08-22 reporting day. Zero in-window efficacy.

---

## 5. Deliverable 3.1 — Numbers

Simulation: 300,000 paths of daily reported new confirmed cases,
`log μ(t) = α + β·τ(t) + step(t) + RW(t) + δ_asc·t`, where

* `(α, β, φ)` are drawn from the five-window mixture above (window drawn with its
  weight, then a normal draw from that window's asymptotic posterior);
* `τ(t) = 40·(1 − e^{−t/40})` damps the fitted exponential (a 4-week exponential
  extrapolation overshoots in either direction as capacity and network depletion
  respond);
* `RW` is a latent random walk, σ = 0.020/day — real week-to-week movement in
  transmission and detection effort;
* `step` is a regime break: probability 0.14 of a growth-rate step of N(0, 0.026)/day
  at a uniformly chosen day 7–25 (control gains or a new-focus flare — both have
  happened in this outbreak);
* `δ_asc ~ N(0, 0.004)/day` is **ascertainment drift** — a change in detection moves
  reported counts without moving transmission. It is in the reported path but **not**
  in the regime path used for 3.2.
* Observation layer: negative binomial with the window's φ, a shrunk day-of-week
  factor, a 12%/week chance of a positive batch reconciliation (lognormal, median 22%
  of that week's baseline — calibrated on WHO's 272/839 figure) and a 6%/week chance of
  a downward harmonisation (~7%; INSP has removed cases and deaths on reconciliation —
  North Kivu 44→40 on 11 June, two Katwa deaths removed on 26 July).

Deaths: `new_deaths(t) = NB(cfr_inc(t) · new_cases(t−3))`, with `cfr_inc ~ N(0.545,
0.045)` truncated to [0.42, 0.66] plus a slow log random walk (σ 0.005/day). The lag is
only 3 days because ~58% of confirmed deaths *are* the detection event (community
deaths confirmed by post-mortem swab). 0.545 is the recent incident death:case ratio
(weekly 0.50 / 0.53 / 0.57, last 7 observed days 317/569 = 0.557).

**Result (medians; full intervals in the CSV).** Weekly-new medians are set as the
differences of the cumulative medians so `cumulative = anchor + Σ weekly-new` holds
exactly; interval bounds are the simulation quantiles of the increments.

| | +1 (8 d) | +2 | +3 | +4 |
|---|---|---|---|---|
| DRC new cases | 704 | 638 | 648 | 656 |
| DRC cumulative cases | 6,218 [6,056–6,438] | 6,856 [6,523–7,255] | 7,504 [6,954–8,140] | 8,160 [7,352–9,106] |
| DRC new deaths | 380 | 342 | 349 | 354 |
| DRC cumulative deaths | 3,022 [2,927–3,147] | 3,364 [3,179–3,597] | 3,713 [3,418–4,077] | 4,067 [3,641–4,595] |

7-day-equivalent weekly cases: 616 → 638 → 648 → 656 (+2.1%/week including the batch
term). Implied incident CFR at each horizon 0.540 / 0.536 / 0.539 / 0.540 — inside the
[0.42, 0.66] band. Cumulative CFR drifts 0.4791 → **0.4984** at +4 (90% 0.472–0.527),
i.e. the reported CFR keeps rising, which is exactly what a widening case-versus-death
ascertainment gap produces (§8).

**Uganda:** medians 0 new cases and 0 new deaths at every horizon, cumulative held at
20 / 2. Upper bounds are deliberately **not** collapsed to zero: hi90 on cumulative
cases 21 / 21 / 22 / **23** and on cumulative deaths 3 throughout, which is the
re-importation hazard of §7 expressed in the numbers file.

---

## 6. Deliverable 3.2 — Turning points

Regimes are classified on the **latent transmission path** (day-of-week factors, NB
observation noise, batch reconciliation and ascertainment drift all removed), because
the deliverable explicitly asks to separate reporting artifacts from real turns. Let
`W_k` be the 7-day-equivalent latent weekly incidence ending at horizon k,
`W_now = 7·e^{α+ε}` with `ε ~ N(0, 0.045)` (the current level is itself only estimated
to ±4.5%: 569 last observed week, 601 model-averaged, 628 fortnight rolling mean),
`x_k = ln(W_k/W_now)`, `μ_k = 0.0129·(d_k/7)` the current-regime log change, and
`δ = ln 1.15`.

| regime | rule |
|---|---|
| `reacceleration` | `x_k ≥ μ_k + δ` — net ≥15% above what the current regime delivers |
| `peak_decline` | `x_k ≤ min(μ_k − δ, −ln 1.12)` — net ≥12% below the current level |
| `plateau` | neither, `|x_k| ≤ ln 1.10`, and the path moved ≥10% away from its endpoint inside the window (the spec's "up-then-down → plateau") |
| `continued_trend` | otherwise — the current regime simply persists |

**Because DRC's current regime is already a high plateau (Rt ≈ 1.04), "the plateau
continues" scores as `continued_trend`, not as `plateau`.** `plateau` here means a
*distinguishable turn that nets out flat*, and is correspondingly small. This is the
main change from the 2026-08-18 round, when the regime was clear growth (+8%/week) and
`plateau` carried 0.23–0.31. Read as "flat or falling at +4", DRC cases give
0.45 + 0.23 + 0.07 = **0.75**, against `reacceleration` 0.25.

| DRC cases | +1 | +2 | +3 | +4 | | DRC deaths | +1 | +2 | +3 | +4 |
|---|---|---|---|---|---|---|---|---|---|---|
| continued_trend | 0.93 | 0.71 | 0.55 | 0.45 | | continued_trend | 0.97 | 0.78 | 0.59 | 0.48 |
| any_substantial_change | 0.07 | 0.29 | 0.45 | 0.55 | | any_substantial_change | 0.03 | 0.22 | 0.41 | 0.52 |
| plateau | 0.01 | 0.02 | 0.05 | 0.07 | | plateau | 0.01 | 0.03 | 0.07 | 0.08 |
| peak_decline | 0.04 | 0.15 | 0.20 | 0.23 | | peak_decline | 0.01 | 0.12 | 0.18 | 0.22 |
| reacceleration | 0.02 | 0.12 | 0.20 | 0.25 | | reacceleration | 0.01 | 0.07 | 0.16 | 0.22 |

The low `any_substantial_change` at +1 (0.07) reflects the generation time: with
Tg = 15.3 days, less than one generation elapses in 8 days, so the latent regime can
barely move. Deaths are ≤ cases at every horizon by construction (deaths are the case
trend lagged 3 days plus a slow CFR drift, so |x| is smaller), and the relation is
re-checked after rounding.

**Uganda** has zero current incidence, so `reacceleration` = P(≥1 case in the 7-day
window ending at +k), `plateau` = P(a cluster appeared and had ended by +k), and
`peak_decline` is definitionally unreachable from zero and is set to the 0.01 interior
floor (it would correspond to a formal closure of the 90-day enhanced-surveillance
window). Uganda cases: continued_trend 0.94 / 0.89 / 0.83 / 0.75.

---

## 7. Deliverable 3.3 — Spillover

Method after Chamla et al. 2026: a daily Poisson importation hazard proportional to
DRC infectious prevalence, weighted per neighbour by proximity of active transmission ×
movement corridor × control/preparedness. Prevalence is taken **from the same simulated
paths** as §5 (true incidence = reported/`r_C`, 10-day trailing window, normalised to
1.0 at the anchor), so rising numbers automatically lift importation probabilities.

**Total calibration.** Zero land-border exportations to any of the nine in the whole
outbreak (the only realized land-border spillover was to Uganda, May–June, and the two
other exportations were a medevac to Germany and an air traveller to France). Expressed
in current-week-equivalent exposure the outbreak has run 5,514/569 = 9.7 current-weeks,
so a Jeffreys Gamma(0.5, 9.7) posterior on the combined weekly hazard gives mean
0.052/week and a 29-day P(any) ≈ 0.16. That historical zero, however, predates the
outbreak reaching the northern frontier — Haut-Uélé from late June (Wamba, Isiro, Pawa,
Boma Mangbetu, Gombari), Bas-Uélé from 1 August (Buta, Viadana). The combined 29-day
hazard is therefore uplifted to **0.288**, giving `ANY_NEIGHBOUR` imported = **0.2722**
at +4.

**Weights (w) and controlled Rc.** South Sudan 1.00 / 0.90 — borders both Ituri
(Aru, Ariwara, Adja all affected; a body was intercepted and swabbed at the Sans
Plainte point of control, Ariwara, on 21 August) and Haut-Uélé; weakest neighbouring
health system. Rwanda 0.45 / 0.30 — borders North Kivu, whose share of national
incidence is rising, but the affected North Kivu zones are the Beni–Butembo–Lubero axis
200–350 km north of Goma, AFC/M23 imposed further movement controls on the
Goma–Kirumba road and Lake Edward on 20–22 August, and Rwandan preparedness is strong.
CAR 0.32 / 0.90 — borders Bas-Uélé, where transmission is tiny (1–2 cases) but
detection is very weak. Republic of the Congo 0.30 / 0.50 — Congo-River barge traffic
from Kisangani (Tshopo, affected) and the Kinshasa–Brazzaville crossing. Burundi 0.16 /
0.60 and Tanzania 0.12 / 0.50 — border South Kivu, which has 1 cumulative confirmed
case (May, ended). Kenya 0.15 / 0.30 — no DRC land border; risk is the Northern
Corridor trucking route through Uganda (Uganda's last case was a truck driver on the
DRC–Uganda route) and Entebbe/Nairobi transit. Zambia 0.07 / 0.40 and Angola 0.07 /
0.50 — no affected province adjacent.

**Local transmission.** P(≥1 onward case | importation) = `1 − (1 + Rc/k)^{−k}` with
k = 0.18 (Althaus 2015): 0.276 at Rc 0.90, 0.213 at 0.50, 0.162 at 0.30. This is then
delayed by the generation interval — an importation must occur early enough for a
secondary case to be confirmed within the horizon — using the distribution of the
*first* of `Rc/P(≥1)` offspring infection times, `1 − (1 − F(t))^m` with F the gamma
CDF (mean 15.3, sd 9.3).

| | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| South Sudan imported | 0.0310 | 0.0588 | 0.0864 | **0.1137** |
| South Sudan local | 0.0015 | 0.0074 | 0.0150 | 0.0230 |
| Rwanda imported | 0.0141 | 0.0269 | 0.0399 | 0.0529 |
| CAR imported | 0.0100 | 0.0192 | 0.0285 | 0.0379 |
| Rep. of the Congo imported | 0.0094 | 0.0180 | 0.0268 | 0.0356 |
| Burundi / Kenya / Tanzania imported | 0.0050 / 0.0047 / 0.0038 | | | 0.0191 / 0.0180 / 0.0144 |
| Zambia / Angola imported | 0.0022 / 0.0022 | | | 0.0084 / 0.0084 |
| **ANY_NEIGHBOUR imported** | 0.0797 | 0.1478 | 0.2120 | **0.2722** |
| **ANY_NEIGHBOUR local** | 0.0030 | 0.0150 | 0.0314 | **0.0487** |

Bounds at +4: max 0.1137 ≤ ANY 0.2722 ≤ Σ 0.3084 ✓ and ANY = 1 − Π(1−pᵢ) to 4 dp ✓.

**Uganda (outside the neighbour set, see §3).** 0 re-importations in the 9 weeks since
2026-06-21 under the closed-border / 31-screened-entry-point regime → Jeffreys
Gamma(0.5, 9) per week, uplifted ×1.6 because DRC true prevalence is ~2.5× its
late-June level and because Mutwanga — the Mpondwe corridor zone carrying 1,047 daily
passengers into Uganda in the in-repo cross-border file — became affected on
2026-08-21. λ ~ Gamma(0.5, scale 0.178)/week ⇒
P(≥1 by +4) = 1 − (1 + 4.143·0.178)^{−0.5} = **0.241**
(by horizon: 0.039 / 0.101 / 0.163 / 0.241). Cluster size on importation uses the same
branching process with Rc ~ N(0.55, 0.18) and k = 0.18.

---

## 8. Deliverable 3.4 — Underreporting (nowcast at 2026-08-22)

### DRC deaths — community-death arithmetic

Let `s` be the share of confirmed deaths that are community deaths confirmed by
post-mortem swab, `D_f` facility deaths (fully ascertained) and `a_c` the ascertainment
of community deaths. Then reported community deaths = `s/(1−s)·D_f` regardless of
`a_c`, true deaths = `D_f·(1 + s/((1−s)a_c))`, so

**`r_D = a_c / (a_c(1−s) + s)`.**

From INSP daily, 2026-08-16 → 08-22: community/confirmed deaths of the day =
30/53, 29/42, 35/56, 23/40, 18/41, 27/49, 23/36 ⇒ **s = 185/317 = 0.5836**.
Ituri death-alert operations 18–21 August: bodies swabbed / death alerts = 56/103,
62/82, 45/82, 60/93 ⇒ swab yield mean **0.624**, with 6–16 swab failures a day and
documented burial refusals at Bambu, Mambasa, Nia-Nia, Fataki, Mandima, Aru, Kilo,
Nyakunde and Rwampara. Not every EVD community death raises an alert: alert capture
~ Beta(11, 4) (mean 0.733). So `a_c = capture × yield` (mean 0.46) and
`r_D = 0.46/(0.46·0.416 + 0.584) = 0.59`.

### DRC cases — direct detection estimate, reweighted by CFR coherence

Africa CDC (Yap Boum), 2026-08-21, in-repo `other_findings_summary.json`: **only
30–40% of cases have been detected**, i.e. the outbreak could be three times its known
size. Earlier WHO statements: true burden 2–4× reported. External analogue: CDC's 2.5×
correction factor for West Africa 2014. Contact-tracing evidence pushes lower (10–16%
of expected contacts ever listed; <10% of cases arising from known contacts against a
90–95% control benchmark; 21–23 of 115–171 rings opened in Ituri). Falling test
positivity pushes higher (Ituri 38–63% mid-July → 16–27% on 18–22 August). Prior:
`r_C ~ logNormal(ln 0.365, 0.30)`.

The two are then jointly reweighted by the requirement that the **implied true CFR**
`= 0.4791 · r_C/r_D` be plausible for BDBV: prior logNormal(median 0.32, σ 0.35),
spanning Uganda 2007 (~25%) and DRC/Isiro 2012 (~36–58%) with an uplift for very poor
care access.

| country | metric | reporting_rate | underreporting_rate | factor |
|---|---|---|---|---|
| DRC | cases | **0.374** [0.318–0.438] (90% 0.253–0.550) | 0.626 | **2.67** [2.28–3.14] |
| DRC | deaths | **0.586** [0.525–0.646] (90% 0.437–0.727) | 0.414 | **1.71** [1.55–1.90] |
| Uganda | cases | **0.910** [0.846–0.956] | 0.090 | 1.10 |
| Uganda | deaths | **0.783** [0.651–0.888] | 0.217 | 1.28 |

Implied true DRC burden at the anchor: **≈ 14,700 cases** (50% CI 12,600–17,300) and
**≈ 4,500 deaths** (50% CI 4,100–5,000), true CFR **0.306** (50% CI 0.290–0.325) —
between the two historical BDBV outbreaks, as required.

**Uganda** is modelled as a hidden-chain problem: 20 confirmed cases with >40 contacts
listed per patient (vs ~10 in DRC), all patients treated with remdesivir, 3,525 persons
tested, 821/831 contacts completing follow-up. Hidden cases `H ~ Gamma(1.25, 2.1)`
(mean 2.6) ⇒ `r_C = 20/(20+H)`; hidden deaths `= H·CFR_true` with
`CFR_true ~ N(0.30, 0.09)` ⇒ `r_D = 2/(2 + H·CFR_true)`. Deaths score *worse* than cases
in Uganda purely because the denominator is 2: any hidden chain moves the death ratio
much more than the case ratio. `reporting_rate` never reaches 1.0 (hi90 0.989 for
Uganda cases). Uganda underreporting ≤ DRC underreporting for both metrics ✓.

---

## 9. Deliverable 3.5 — Late reporting (cohort week ending 2026-08-23)

Structure follows Höhle & an der Heiden / Lawless: `ρ_k` = share of the cohort's
*eventual* reports already in the published national stream by the end of horizon k, so

`unreported_this_week = 1 − ρ₀·r`,  `still_unreported_+k = 1 − ρ_k·r`,
`late_report_+k = (ρ_k − ρ_{k−1})·r`,

with `r` the **same reporting-rate draw as §8** — which is why 3.4 and 3.5 cannot
double-count and why `still_unreported_+4 → underreporting_rate` by construction.

`ρ₀` for DRC ~ N(0.700, 0.085): the 7th day of the week is not yet published (the last
in-repo SitRep is reporting day 2026-08-22, published 08-23); Ituri turns samples around
in a day but Bas-Uélé, Tshopo and Haut-Uélé take several (Haut-Uélé's laboratory analysed
19 samples "including backlog" against 9 received; five Haut-Uélé points of control on
strike; eight Ituri health zones failed to transmit on 22 August, cutting the province's
contacts-to-follow denominator from 13,629 to 6,940); and retrospective batch
reconciliation adds a third of a week's increment when it happens. Deaths get
`ρ₀ ~ N(0.690, 0.095)` — a slightly *larger* recoverable delay, matching WHO's
174/470 = 37% retrospective share for deaths against 272/839 = 32% for cases. A residual
`~ Beta(2, 60)` never closes. Uganda gets `ρ₀` 0.865 (cases) / 0.845 (deaths): the
dashboard is dormant since the end-of-outbreak declaration, but a new case would be
announced immediately, as every case in May–June was.

| | DRC cases | DRC deaths | Uganda cases | Uganda deaths |
|---|---|---|---|---|
| unreported_this_week | **0.740** [0.599–0.833] | **0.600** [0.454–0.726] | 0.224 | 0.349 |
| late_report +1 / +2 / +3 / +4 | 0.051 / 0.030 / 0.018 / 0.011 | 0.090 / 0.049 / 0.027 / 0.015 | 0.052 / 0.037 / 0.025 / 0.017 | 0.056 / 0.035 / 0.022 / 0.014 |
| still_unreported +4 | **0.630** | **0.419** | 0.094 | 0.221 |

Arithmetic check, DRC cases: 0.051 + 0.030 + 0.018 + 0.011 + 0.630 = 0.740 ✓. The
recoverable part is 0.740 − 0.630 = **0.110 of the week's true cases**, which is
0.110/0.374 = **29% of that cohort's eventual reports arriving after the week closed** —
directly consistent with WHO's 32% retrospective share for the week to 26 July. For
deaths: 0.600 − 0.419 = 0.181, i.e. 0.181/0.586 = **31% of eventual reports** arriving
late, against WHO's 37%.

---

## 10. Cross-deliverable coherence (Step 4)

1. **Numbers ↔ turning points.** The weekly-new median rises 616 → 638 → 648 → 656
   (+2.1%/week), so `continued_trend` dominates at short horizons (0.93 at +1) and
   `reacceleration` (0.25) edges out `peak_decline` (0.23) at +4 — the ordering the
   growing median requires. The median is only *mildly* growing, so `continued_trend`
   also falls to 0.45 by +4 rather than staying high, and `peak_decline` is far from
   negligible. Both the median path and the regime probabilities come from the same
   simulated paths, so no turning point is imposed that the paths do not produce.
2. **Numbers ↔ underreporting.** The reporting rate is wide (DRC cases 90% CI
   0.253–0.550, a 2.2-fold span), and that width is reflected in wide numbers intervals:
   the +4 cumulative increment 90% interval is [1,838, 3,592] around a median of 2,646,
   i.e. [0.69×, 1.36×]. The ascertainment-drift term (σ 0.004/day, ±12% over four weeks)
   is the explicit channel by which detection uncertainty widens the reported-count
   intervals. The CFR path matches the case-vs-death ascertainment gap: `r_D`/`r_C` =
   0.586/0.374 = 1.57, deaths are far better ascertained than cases, so the *reported*
   CFR must exceed the true CFR and must keep drifting up as the gap holds — the
   forecast has it going 0.4791 → 0.4984 while the implied true CFR stays at 0.306.
3. **Late reporting ↔ underreporting.** `still_unreported_+4` (DRC cases 0.630, deaths
   0.419; Uganda 0.094, 0.221) is ≥ and within 1% of `underreporting_rate` (0.626,
   0.414, 0.090, 0.217) in every case, because both are computed from the same `r` draw
   with `still_+4 = 1 − ρ₄·r` and `ρ₄` just short of 1. No backfill is counted as
   permanent undercount and no permanent undercount is counted as backfill.
4. **Late reporting ↔ numbers.** `unreported_this_week` is large (DRC cases 0.740), and
   ~29% of the cohort's eventual reports are still to arrive. That is the explicit
   reason the central path is anchored at 86/day (601/week) rather than at the last
   observed week's 569 (81/day): the 08-22 dip is read cautiously, not extrapolated.
   It is also why the near-term intervals stay wide — the +1 90% interval on the
   increment is [542, 924] around 704, ±30% at one week out.
5. **Spillover ↔ the rest.** Same affected set, same anchors, same hotspot read. The
   importation hazard is driven path-by-path by the *simulated* true prevalence from
   §5, so any path that reaccelerates raises its own spillover probabilities. The
   hotspot reads line up: Mutwanga's appearance on the Mpondwe corridor lifts the
   Uganda re-importation hazard (the ×1.6 uplift) and the Haut-Uélé/Bas-Uélé expansion
   is what lifts the South Sudan and CAR weights above their historical zero. The
   prevalence denominator uses the same `r_C` draws as §8, so a lower reporting rate
   means a larger true prevalence and a proportionally larger hazard.
6. **Calibration feedback from the 2026-08-18 round.** That round put the +1
   (2026-08-23) cumulative case median at 5,745 with lo50 5,668; the realized value is
   ≈5,598 (5,514 at 08-22 plus a Sunday-typical ~84), just below lo50 and above lo90.
   Deaths: median 2,749, lo50 2,698, realized ≈2,687. Both were mildly high, which is
   why this round carries a materially lower growth rate (+1.3%/week versus the +8%/week
   regime read a week ago) and gives real weight to a local-level (zero-growth)
   estimator in the model average.

## 11. Self-check

`reasoning/2026-08-25_all-forecast-full_validate.py` runs **315 checks — all pass**:
row counts (16/40/8+8/6/18 per country or neighbour), header strings, interval ordering
`lo90 ≤ lo50 ≤ median ≤ hi50 ≤ hi90` on every row, `cumulative = anchor + Σ weekly-new`
exactly, `cumulative lo90 ≥ anchor`, cumulative and incident CFR in band, regimes summing
to 1 with `continued_trend + any_substantial_change = 1` and death ≤ case at every
horizon, all probabilities strictly interior, spillover non-decreasing with
`local ≤ imported` and `max ≤ ANY ≤ Σ` with `ANY = 1 − Π(1−pᵢ)`, underreporting
transform coherence quantile by quantile with Uganda ≤ DRC, late-reporting identities
and monotone `still_unreported`, and `forecast_date` / `anchor_date` /
`days_from_anchor` / `horizon_date` identical across all five files.
