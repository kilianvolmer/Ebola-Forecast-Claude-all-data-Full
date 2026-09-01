# 2026 Bundibugyo virus disease — combined five-deliverable forecast, 2026-09-01

One pass, one shared frame, one Monte Carlo. All five CSVs are drawn from the same
200,000 simulated paths and the same reporting-rate draws, so the Step-4 coherence
relations hold structurally rather than by hand-adjustment.

| deliverable | file |
|---|---|
| numbers | `forecasts/all/numbers/2026-09-01_full.csv` |
| turning points | `forecasts/all/turning_points/2026-09-01_full.csv` |
| spillover | `forecasts/all/spread/2026-09-01_full.csv` |
| underreporting (nowcast) | `forecasts/all/underreporting/2026-09-01_full.csv` |
| late reporting (backfill) | `forecasts/all/future_underreporting/2026-09-01_full.csv` |

Scripts (re-runnable, seed `20260901`):

* `reasoning/2026-09-01_all-forecast-full_fit.py` — series repair, weekly aggregation,
  day-of-week factors, NB trend fits, growth→R conversion. Writes `…_fit.json`.
* `reasoning/2026-09-01_all-forecast-full_model.py` — the shared 200,000-path Monte Carlo
  producing all five deliverables. Writes `…_draws.json` and `…_frame.json`.
* `reasoning/2026-09-01_all-forecast-full_write_csv.py` — CSV writer with the coherence
  enforcement (identities, orderings, interior floors).
* `reasoning/2026-09-01_all-forecast-full_validate.py` — **1,541 automated checks, all pass**.

---

## 1. Sources

### 1.1 Outbreak data — in-repo only (no outbreak figure taken from the web)

| file | what was taken |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | INSP SitRep daily national cumulative confirmed cases / deaths / recoveries, 2026-05-14 → 2026-08-30 |
| `data/processed/DRC_numerical_data_daily_metadata.json` | provenance: authoritative per-indicator GitHub CSVs `INRB-UMIE/BDBV2026-Data` run to 2026-08-28 (cases 5,945 / deaths 2,862 / recovered 1,327); 2026-08-30 comes from an INSP "grid" fallback scrape of SitRep n°108 (`https://insp.cd/sitrep-n108-mvebdb-30-08-2026/`) which recovered only two of seven indicators and mis-labelled them |
| `data/spread-summaries/spread_summary.json` | INSP SitRep narrative (DRC country entry, 149 reports, latest reporting day **2026-08-30**, SitRep n°108): daily new confirmed, community vs treatment-centre deaths, provincial split, newly affected health zones, national cumulative totals. Also the Uganda country entry (status **ended**, last confirmed case 2026-06-21) |
| `data/context-summaries/context_summary.json` | `surveillance_data_quality`: contact-follow-up rates 23–30 Aug, alert volumes and verification, point-of-entry completeness, laboratory positivity by province, internal SitRep inconsistencies, unallocated Ituri CTE deaths |
| `data/npi-summaries/npi_summary.json` | alert/suspect/investigation pipeline 26–29 Aug, contact-follow-up by province, points of control on strike, cross-border coordination |
| `data/pharma-summaries/pharma_summary.json` | Ervebo consignment (16,520 of 50,120 Gavi-financed doses, N'djili 2026-08-21); **start of compassionate frontline vaccination** — 20 workers at Buta (Bas-Uélé) 26 Aug, 122 at Makiso-Kisangani (Tshopo) 27 Aug; MEURI trial start Bas-Uélé 17 Aug; CTE capacity/saturation |
| `data/web_research/flexible_summary.json` | **WHO 2nd IHR Emergency Committee meeting report (meeting 18 Aug 2026, report 28 Aug 2026)**: under-ascertainment multiplier, mortality- vs case-based Rt, contact-tracing performance, neighbour readiness scores, response-capacity gap, modelled international-spread ranking; Chamla et al. *Lancet ID* 2026 spillover-model structure; BDBV CFR benchmarks; sub-national Rt preprint; school-reopening introduction-pressure preprint |
| `data/web_research/{effectiveness,other_findings,acceptance}_summary.json` | detection-rate estimates (Africa CDC 30–40%), contact-tracing denominator dispute, community-death share, WHO's formal end-of-outbreak declaration for Uganda (25 Aug 2026), Ervebo licensing caveat |
| `data/raw/bdbv2026_mobility_data/README_bdbv2026_mobility_data.md` + `data/cross-border-movements/processed/cross_border__poe_passengers__static.csv` | Uganda-bound point-of-entry passenger volumes by DRC health zone (Imperial College MRC GIDA, report 2026-05-18): Kamango/Busunga 1,308 daily, **Mutwanga/Mpondwe 1,047**, Mahagi/Goli 593, Aru/Vurra 566, Ariwara/Odramacaku 448, Boga/Ntoroko 264, Binza/Busanza 131 |
| `data/processed/uganda/numerical_data_uganda_cases.csv`, `…_numerical_values.csv`, `…_metadata.json` | Uganda MoH dashboard, series 2026-05-15 → 2026-07-28 (as-of 2026-07-28, "updated 35 days ago"): 20 confirmed cases, 2 deaths, 18 recoveries, 0 active contacts, 821/831 contacts completed 21-day follow-up, 3,525 persons tested |

### 1.2 Methods and parameters — web (cited; **method/parameter only**)

| source | used for |
|---|---|
| WHO Ebola Response Team, *NEJM* 371:1481 (2014) — <https://www.nejm.org/doi/full/10.1056/NEJMoa1411100> | generation interval = serial interval, mean **15.3 d, sd 9.3 d** |
| Wallinga & Lipsitch, *Proc R Soc B* 274:599 (2007) — <https://royalsocietypublishing.org/doi/10.1098/rspb.2006.3754> | `R = (1 + r·Tg/κ)^κ` with `κ = (Tg/sd)² = 2.707` |
| Althaus, *Lancet Infect Dis* 15:507 (2015) — <https://www.thelancet.com/journals/laninf/article/PIIS1473-3099(15)70135-0/fulltext> | EVD offspring negative-binomial dispersion **k = 0.18** (95% CI 0.10–0.26) |
| CDC, *Emerg Infect Dis* 21(8) 2015 — <https://wwwnc.cdc.gov/eid/article/21/8/15-0170_article> | branching-process outbreak risk after an EVD introduction; controlled Rc range |
| Höhle & an der Heiden, *Biometrics* 70:993 (2014) — <https://pubmed.ncbi.nlm.nih.gov/24930473/> | nowcasting the reporting triangle under right truncation; the `ρ_k` structure used in 3.5 |
| Nash et al., *Lancet Infect Dis* (7 Aug 2024) systematic review (cited in-repo, `flexible_summary.json`) | pooled serial interval 15.4 d, incubation 8.5 d, **symptom-onset-to-death 9.3 d** (used for Uganda death timing) |
| Chamla et al., *Lancet Infect Dis* 2026 (in-repo record) | **structure only** for 3.3: daily Poisson importation hazard = infectious prevalence × cross-border mobility × control. Its 12-week probabilities (Uganda 94.2%, South Sudan 69.3%, Rwanda 8.6%, Burundi 2.0%) are used only as a *relative ranking* prior, not as levels — they were calibrated at 598 cumulative cases (8 June) and the realised land-border outcome since is zero |

---

## 2. Series repair (why the anchor is not what the raw CSV shows)

`data/processed/DRC_numerical_data_daily.csv` is authoritative through **2026-08-28** (the
per-indicator GitHub CSVs). Rows after 2026-08-11 are partly filled by a grid scraper that
mis-assigned indicator labels; every one is resolved against the INSP SitRep narrative in
`spread_summary.json` (the same PDFs read as prose), which for every day gives the SitRep
number, the day's new confirmations, the community/CTE death split and the national
cumulative pair. Each repaired day satisfies `cum(t) − cum(t−1) = new(t)` exactly.

| date | raw CSV row (cases, deaths, recovered) | repair (SitRep) |
|---|---|---|
| 2026-08-06 | 5, 53, 3 | grid garbage — row dropped entirely |
| 2026-08-12 | 4665, **634**, 2184 | deaths = **2184** (n°090) |
| 2026-08-13 | 4727, **749**, 2214 | deaths = **2214** (n°091) |
| 2026-08-14 | 4843, **777**, 2272 | deaths = **2272** (n°092) |
| 2026-08-16 | 5021, —, 1061 | deaths = **2378** (n°094) |
| 2026-08-18 | 5208, —, 2476 | deaths = **2476** (n°096) |
| 2026-08-21 | **2606**, —, **5458** | labels swapped: cases 5458, deaths 2606 (n°099) |
| 2026-08-23 | 2680, —, 1215 | cases = **5584**, deaths = 2680 (n°101) |
| 2026-08-25 | 5713, **2755**, 1269 | deaths = **2744** (n°103). SitRep n°103 is internally inconsistent (its key-messages box repeats the previous day's 5,656 / 2,715); 2,744 is the value that reconciles with both neighbours: 2,715 + 29 = 2,744 and 2,786 − 42 = 2,744, and matches the printed CFR 48.0% |
| 2026-08-27 | 2824, —, 1318 | cases = **5863**, deaths = 2824 (n°105) |
| 2026-08-29 | 2911, —, 1366 | cases = **6041**, deaths = 2911 (n°107) |
| 2026-08-30 | **39**, —, **6100** | cases = **6100**, deaths = **2950** (n°108); "39" is the day's death count, not a cumulative |

SitRep n°108, reporting day 30 August 2026: *"59 new confirmed cases (19 community deaths
confirmed by swab and 20 intra-CTE deaths), in Ituri (44), North Kivu (8), Haut-Uélé (6) and
Bas-Uélé (1) … the national cumulative reaches 6,100 confirmed cases and 2,950 confirmed
deaths (case fatality 48.4%)."* 6,041 + 59 = 6,100 ✓; 2,911 + 39 = 2,950 ✓.

---

## 3. Shared frame (Step 2) — identical in every CSV

* `forecast_date` = **2026-09-01** (Tuesday, from the run context).
* Reporting week ends **Sunday** (verified in code: 2026-08-30, 09-06, 09-13, 09-20, 09-27
  are all Sundays; the INSP/WHO epidemiological week convention).
* `anchor_date` = **2026-08-30** — the latest reporting day with both metrics reliable, and
  itself a Sunday, so the anchor week is complete and horizons are exactly 7/14/21/28 days.
* Anchors: **DRC 6,100 confirmed cases / 2,950 confirmed deaths** (cumulative CFR 48.36%);
  **Uganda 20 confirmed cases / 2 confirmed deaths**.
* Horizons: `+1` 2026-09-06 (**7** d), `+2` 2026-09-13 (**14**), `+3` 2026-09-20 (**21**),
  `+4` 2026-09-27 (**28**). `+0` = `anchor_date`.
* `current_week_ending` = **2026-08-30**.
* Affected set = **DRC; Uganda**. Neighbour set = **Republic of the Congo, Central African
  Republic, South Sudan, Rwanda, Burundi, Tanzania, Zambia, Angola, Kenya**.

### Why Uganda stays in the affected set

Uganda's chain is closed, not merely contained: last confirmed case 2026-06-21, last patient
discharged 2026-07-16, MoH declaration 2026-07-28 and — new this round — **WHO's own formal
end-of-outbreak declaration on 2026-08-25** after the full 42 days (ECDC CDTR week 35,
in-repo). It is retained because the task frame fixes the affected set and the neighbour set
excludes Uganda, and because re-importation from an active DRC outbreak next door is a live
risk (WHO: Uganda "remains at high risk of reintroduction"). **Consequence:** the DRC→Uganda
re-importation hazard does *not* appear in `spread/`; it is carried by Uganda's numbers
upside and by its `reacceleration` probabilities. The shadow value, comparable with the
neighbour probabilities, is **P(≥1 re-imported confirmed case in Uganda by +4) = 0.189**
(by horizon 0.059 / 0.109 / 0.152 / 0.189; §7). Combined cross-border risk over the four
weeks, Uganda plus the nine neighbours: 1 − (1 − 0.2405)(1 − 0.189) = **0.384**.

---

## 4. Current state and regime — the read that drives everything

### 4.1 Weekly reported confirmed cases and deaths, Sunday-ending (repaired series)

| week ending | 07-05 | 07-12 | 07-19 | 07-26 | 08-02 | 08-09 | 08-16 | 08-23 | **08-30** |
|---|---|---|---|---|---|---|---|---|---|
| new cases | 576 | 339 | 460 | **839** | 540 | 579 | **640** | 563 | **516** |
| new deaths | 254 | 198 | 248 | **470** | 270 | 304 | 367 | 302 | **270** |
| death:case | 0.44 | 0.58 | 0.54 | 0.56 | 0.50 | 0.53 | 0.57 | 0.54 | **0.52** |

The week to 07-26 is inflated by a documented retrospective batch: WHO quantified that of
its 839 cases and 470 deaths, **272 cases (32.4%) and 174 deaths (37.0%)** came from data
reconciliation rather than new infections. That interval (the +369 single day of 2026-07-22)
is excluded from every trend fit and is the calibration for the batch term in §5.

**The epidemic has turned over.** Cases have fallen for two consecutive weeks from a peak at
the week ending 2026-08-16: 640 → 563 → 516, i.e. −12.0% then −8.3%, −19.4% over two weeks
(≈ −10.2%/week). Deaths corroborate independently: 367 → 302 → 270 (−17.7%, ≈ −9.3%/week).
The decline is broad-based across the two provinces that carry ~90% of incidence: Ituri
398 → 361 (−9.3%), North Kivu 121 → 108 (−10.7%); Haut-Uélé is flat at 41 → 41.
Trailing 7-day sums bottomed at 487 (window to 08-28) and closed at 516.

Three independent signals say this is real transmission decline, not lost ascertainment:

1. **Deaths fall in step with cases** — deaths are far better ascertained (§8) and about 60%
   of them *are* the detection event (post-mortem swab), so they are much less sensitive to
   case-finding effort.
2. **Laboratory positivity has collapsed**: on 25 August, Ituri 34/231 = 14.7%, North Kivu
   18/178 = 10.1%, Haut-Uélé 5/18 = 27.8%, Bas-Uélé 0/3, national ≈13.3% — against 38–63% in
   Ituri in mid-July and 18.8% nationally on 16 August. Falling positivity *with* falling
   counts is a decline signal; the opposite pattern would indicate lost testing.
3. **Surveillance effort is rising, not collapsing**: national alerts ran 1,539 / 1,800 /
   2,371 / 2,026 / 2,033 / 2,025 / 1,830 / 1,628 on 23–30 August, roughly double the
   1,156–1,265 per day of mid-July, with 77–95% verified; 21 laboratories now have BDBV
   testing capacity.

### 4.2 Trend fit (`…_fit.py`)

Negative-binomial log-linear fits to interval increments (exposure = interval length, so
reporting gaps are merged with their catch-up day and the post-gap rebound is not read as
growth), `t = 0` at the anchor, the 2026-07-22 batch interval excluded.

| window | n | level at anchor (/day) | growth/week | Rt (Tg 15.3 d, sd 9.3 d) |
|---|---|---|---|---|
| from 07-13 | 41 | 84.97 | **+1.62%** | 1.036 |
| from 07-27 | 29 | 78.17 | −2.41% | 0.948 |
| from 08-03 | 24 | 68.89 | **−10.71%** | 0.771 |
| from 08-09 | 21 | 69.07 | −10.01% | 0.786 |
| from 08-16 | 14 | 69.08 | −9.57% | 0.795 |
| *deaths, from 08-03/08-09/08-16* | | 36.8 / 35.7 / 37.4 | −11.3% / −13.0% / −7.7% | 0.758 / 0.724 / 0.833 |

Local level for cross-check: trailing 7 d = 73.7/day (516/week), 14 d = 77.1, 21 d = 81.9.

**Bayesian model averaging** with weights 0.14 / 0.20 / 0.22 / 0.22 / 0.22 (the three short
windows agree with each other, with the death series and with the positivity read; the long
window is retained at 0.14 as insurance against reading a truncation artefact as a turn)
gives level **73.1/day = 512/week**, growth **−6.92%/week**.

**Right-truncation slope correction.** The last ~3 reporting days of any window are less
complete than the older days. Regressing log-rate on `t` over a 21-day window with the final
three days depressed 5% biases the slope by `Σ(t−t̄)δ/Σ(t−t̄)² = (8+9+10)(−0.051)/770 =
−0.00179/day = −1.24%/week`. Roughly three-quarters of that is corrected:
`trunc_corr ~ N(+0.0015, 0.0010)/day`. Final central regime:

> **ĝ = −0.00891/day = −6.05%/week, Rt ≈ 0.869, halving time 78 days.**

### 4.3 Qualitative drivers weighed (all in-repo)

*Pushing up / against a sustained decline.* Geographic expansion has not stopped: Ganga
(Bas-Uélé) 24 Aug, **Biena and Manguredjipa (North Kivu) 26 Aug** — 60 of 151 health zones in
six provinces, up from 55 on 16 August. Sub-national Rt is heterogeneous and the growing
provinces are the smaller ones (medRxiv, week of 6 Aug: Ituri 0.91, North Kivu 1.23,
Haut-Uélé 1.79), so as Ituri's 84% share shrinks the national rate is pulled up — this is the
main reason the fitted exponential is damped rather than extrapolated. Contact tracing
remains structurally broken: WHO's IHR EC report puts follow-up of *listed* contacts at ~80%
but only **13 listed contacts per case**, so only ~20% of cases are found through listed
contacts and only ~40% are ever linked to a chain. Bas-Uélé follow-up 48–63% and Haut-Uélé
57–78% all week; five to six Haut-Uélé points of control shut by a strike of unpaid
providers; only 1 of Ituri's 11 strategic crossings functioning without interruption; a
burial team attacked at Mambasa on 29 Aug. The **school rentrée on 2026-09-01** falls inside
the window (in-repo preprint: national "introduction pressure" ≈ 11 infected school-age
children, 2.5–97.5% range 5.6–21.0, highest in Bunia, Rwampara, Nizi, Katwa, Nia-Nia).

*Pushing down.* Laboratory decentralisation and 21 testing sites; beds ~1,000 against a
3,000 target but expanding; 94 partners engaged, 274 WHO staff deployed; a documented
late-August surge in training, community engagement and armed escort (MONUSCO mobile base at
Nia-Nia 28 Aug; 175 providers trained in Bunia 29 Aug); reported fall in community deaths at
Nia-Nia; the updated IHR Temporary Recommendations of 24 Aug adding social measures,
mass-gathering restrictions and 24/7 roadside checkpoints.

**No pharmaceutical effect is assumed.** Compassionate Ervebo vaccination *began* in the
window — 20 frontline workers at Buta (Bas-Uélé) on 26 Aug and 122 at Makiso-Kisangani
(Tshopo) on 27 Aug, from 2,000 doses deployed. Ervebo is licensed against *Zaire*
ebolavirus; WHO states it is not known whether it protects against Bundibugyo; the ~142
people vaccinated are frontline workers in the two provinces with the *fewest* cases (Tshopo
15 cumulative, Bas-Uélé 3 zones), not in the Ituri/North Kivu epicentre. Zero in-window
efficacy is assumed, as the brief requires and as the evidence supports.

---

## 5. Deliverable 3.1 — Numbers

Simulation: 200,000 paths of daily reported new confirmed cases,
`log μ(t) = α + β·τ(t) + step(t) + RW(t) + δ_asc·t`, where

* `(α, β, φ)` are drawn from the five-window mixture (window drawn with its weight, then a
  normal draw from that window's asymptotic posterior), plus `ε_level ~ N(0, 0.040)` on `α`
  and the truncation correction on `β`;
* `τ(t) = 42(1 − e^{−t/42})` damps the fitted exponential — a four-week straight
  extrapolation of a three-week window overshoots, and here the specific mechanism is the
  provincial mixture effect of §4.3 (τ(28)/28 = 0.73);
* `RW` is a latent random walk, σ = 0.020/day;
* `step` is a regime break: probability 0.16 of a growth-rate step of N(0, 0.030)/day at a
  uniformly chosen day 5–25 (control gain, new-focus flare, or the rentrée);
* `δ_asc ~ N(+0.0005, 0.0045)/day` is **ascertainment drift** — in the reported path but
  **not** in the latent regime path used for 3.2. The small positive mean encodes the
  falling positivity / rising alert volume of §4.1.
* Observation layer: negative binomial with the window's φ, a shrunk day-of-week factor
  (empirical-Bayes shrinkage 0.5 toward 1: Mon 0.94, Tue 1.06, Wed 1.02, Thu 0.93, Fri 1.03,
  Sat 0.99, Sun 1.02), a 15%/week chance of a positive batch reconciliation (lognormal,
  median 13% of that week's baseline) and a 6%/week chance of a downward harmonisation
  (~5.5%; INSP has removed cases and deaths on reconciliation before).

Deaths: `new_deaths(t) ~ NB(cfr_inc(t) · cases(t−3))`, `cfr_inc ~ N(0.510, 0.045)` truncated
to [0.40, 0.66] plus a slow log random walk (σ 0.005/day). The lag is only 3 days because
**171 of the 270 confirmed deaths in the anchor week (63.3%) were community deaths confirmed
by post-mortem swab** — for those, the death *is* the detection event. 0.510 is the recent
incident ratio deconvolved for the lag: the observed same-week ratio 0.523 equals
`cfr_inc · e^{|ĝ|·3}` = 0.510 × 1.027 in a declining epidemic.

**Result (medians; full intervals in the CSV).** Weekly-new medians are the differences of
the cumulative medians, so `cumulative = anchor + Σ weekly-new` holds exactly.

| | +1 (7 d) | +2 (14 d) | +3 (21 d) | +4 (28 d) |
|---|---|---|---|---|
| DRC new cases | **497** | 479 | 460 | 446 |
| DRC cumulative cases | 6,597 [6,465–6,800] | 7,076 [6,798–7,501] | 7,536 [7,088–8,243] | **7,982 [7,341–9,035]** |
| DRC new deaths | **268** | 249 | 238 | 230 |
| DRC cumulative deaths | 3,218 [3,156–3,302] | 3,467 [3,335–3,656] | 3,705 [3,489–4,031] | **3,935 [3,624–4,429]** |

(Square brackets are 90% intervals; 50% intervals are in the CSV.) Reported weekly cases
fall 516 → 497 → 479 → 460 → 446, about −3.6%/week — shallower than the latent −6.05%/week
because the damping, the batch-reconciliation term and the positive ascertainment drift all
push the *reported* path above the latent one. Implied incident death:case ratio at each
horizon 0.539 / 0.520 / 0.516 / 0.516 — inside the [0.42, 0.66] band, and above `cfr_inc`
exactly because deaths lag cases in a decline. Cumulative CFR drifts
0.4836 → 0.4878 → 0.4900 → 0.4916 → **0.4930**, i.e. the reported CFR keeps rising, which is
what a persistent case-versus-death ascertainment gap produces in a declining epidemic (§8).

**Uganda:** medians 0 new cases and 0 new deaths at every horizon, cumulative held at 20 / 2.
Upper bounds are deliberately not collapsed: hi90 on cumulative cases 21 / 21 / 21 / **22**
and on cumulative deaths **3** throughout, which is the re-importation hazard of §7 expressed
in the numbers file. Simulated exceedance probabilities: P(≥1 new case by +k) =
0.035 / 0.089 / 0.136 / 0.176; P(≥1 new death by +k) = 0.001 / 0.010 / 0.024 / 0.038. The
death series carries an explicit **non-collapse floor** (hi90 = anchor + 1 at every horizon,
weekly-new hi90 = 1) because the strict 95th percentile of a 3.8% event is the anchor itself,
and a degenerate interval would overstate confidence: the model draws importation times
uniformly over the window, whereas a traveller already several days into infection at
crossing could die well inside +1.

---

## 6. Deliverable 3.2 — Turning points

Regimes are classified on the **latent transmission path** (day-of-week factors, NB
observation noise, batch reconciliation and ascertainment drift all removed), because the
deliverable asks to separate reporting artefacts from real turns. Let `W_k` be the 7-day
latent incidence ending at horizon k, `W_now = 7·e^{α+ε}` with `ε ~ N(0, 0.040)` (the current
level is itself only estimated to ±4%: 516 last observed week, 512 model-averaged, 540
fortnight-equivalent), `x_k = ln(W_k/W_now)`, and `μ_k = ĝ·τ(d_k)` the log change the
*current regime* delivers: **μ = −0.0574 / −0.1061 / −0.1472 / −0.1820** (ratios
0.944 / 0.899 / 0.863 / 0.834). With `δ = ln 1.15` and `UP = ln 1.05`:

| regime | rule | reading at +4 (latent weekly incidence relative to now) |
|---|---|---|
| `continued_trend` | `\|x_k − μ_k\| ≤ δ` | ends at **0.725–0.959** of now — the decline simply persists |
| `reacceleration` | not continued_trend and `x_k ≥ UP` | ends **≥ 1.05** — a genuine rebound above today's level |
| `peak_decline` | not continued_trend, not reacceleration, `x_k ≤ μ_k − δ` | ends **≤ 0.725** — the fall gets decisively steeper |
| `plateau` | otherwise | ends **0.959–1.05** — the decline stalls flat |

The partition is exhaustive and mutually exclusive by construction. **Because DRC's current
regime is already a post-peak decline, "the decline continues at its present pace" scores as
`continued_trend`, not as `peak_decline`;** `peak_decline` here means a *decisively faster*
fall than the current regime, and `plateau` means the decline stalls — which from a declining
regime is itself a substantial change. This is the mirror image of the 2026-08-25 round,
where the regime was a high plateau and `plateau` was therefore small. A floor of 0.01 is
applied to every regime and the remainder renormalised, so no regime is ruled out.

| DRC cases | +1 | +2 | +3 | +4 | | DRC deaths | +1 | +2 | +3 | +4 |
|---|---|---|---|---|---|---|---|---|---|---|
| continued_trend | 0.94 | 0.72 | 0.54 | 0.43 | | continued_trend | 0.95 | 0.79 | 0.60 | 0.47 |
| any_substantial_change | 0.06 | 0.28 | 0.46 | 0.57 | | any_substantial_change | 0.05 | 0.21 | 0.40 | 0.53 |
| plateau | 0.01 | 0.03 | 0.09 | 0.12 | | plateau | 0.01 | 0.04 | 0.10 | 0.13 |
| peak_decline | 0.01 | 0.10 | 0.20 | 0.26 | | peak_decline | 0.01 | 0.04 | 0.14 | 0.22 |
| reacceleration | 0.04 | 0.15 | 0.17 | 0.19 | | reacceleration | 0.03 | 0.13 | 0.16 | 0.18 |

Read plainly at +4: **P(still falling) = 0.43 + 0.26 = 0.69**, P(stalled flat) = 0.12,
P(rebounded above today's level) = 0.19. The low `any_substantial_change` at +1 (0.06)
reflects the generation time: with Tg = 15.3 days, less than half a generation elapses in a
week, so the latent regime can barely move. Deaths are ≤ cases at every horizon (the death
path is the case path lagged 3 days plus a slow CFR drift, so |x| is smaller), re-checked
after rounding.

**Uganda** has zero current incidence, so `reacceleration` = P(a confirmed case falls inside
the 14 days — one generation interval — ending at +k), `plateau` = P(a cluster appeared and
had ended by +k, the spec's up-then-down rule), and `peak_decline` is definitionally
unreachable from zero and sits at the 0.01 interior floor. Uganda cases: continued_trend
0.94 / 0.89 / 0.86 / 0.82, reacceleration 0.04 / 0.09 / 0.11 / 0.12. Uganda deaths carry
lower change probability than cases at every horizon, as required.

---

## 7. Deliverable 3.3 — Spillover

Method after Chamla et al. 2026 (structure only): a daily Poisson importation hazard
proportional to DRC infectious prevalence, weighted per neighbour by proximity of active
transmission × movement corridor × control/preparedness. Prevalence is taken from the **same
simulated latent paths** as §5, so a path that reaccelerates raises its own importation
probabilities and a declining path lowers them.

**Total calibration.** Zero land-border exportations to any of the nine in the whole outbreak
(the only realised land-border spillover was to Uganda in May–June; the two other
exportations were a medevac to Germany and an air traveller to France). Expressed in
current-week-equivalent exposure the outbreak has run 6,100/516 = **11.8 current-weeks**, so
a Jeffreys Gamma(0.5, 11.8) posterior on the combined weekly hazard gives a 28-day
P(any) ≈ 0.136. That historical zero, however, accumulated mostly before the outbreak reached
the northern frontier — Haut-Uélé from late June (6 of 13 zones), Bas-Uélé from 1 August
(3 of 11: Buta, Viadana, Ganga since 24 Aug). WHO's 2nd IHR EC report (28 Aug) states that
"risk to States Parties sharing land borders with DRC provinces with transmission is
significant" and that "beyond possible reintroduction into Uganda, the risk is highest for
South Sudan". The combined 28-day hazard is therefore uplifted to **Λ = 0.275**, giving
`ANY_NEIGHBOUR` imported = **0.2405** at +4 — *below* the 2026-08-25 round's 0.2722, because
national incidence is now falling, one more week of zero has accrued, and the window is
28 rather than 29 days. The hazard is spread across the four weeks in proportion to the
simulated prevalence profile (0.271 / 0.255 / 0.242 / 0.232).

**Weights `w` (share of Λ) and controlled `Rc`.** `Rc` is anchored on the BDBV-specific
readiness scores published in the 2nd IHR EC report (Q3 2026 WHO AFRO self-assessment, 11
domains): **Rwanda 94%, Zambia 70%, South Sudan 65%, Angola 64%, Tanzania 53%, Republic of
Congo 50%, CAR 38%; no data for Burundi or Kenya**, cross-read against the medRxiv finding
that readiness gaps are largest in South Sudan, Burundi and CAR (self-assessments are not
independent evaluations, so South Sudan's 65% is discounted).

| neighbour | w | Rc | why |
|---|---|---|---|
| South Sudan | 0.440 | 0.80 | borders Ituri (Aru, Ariwara, Adja affected) *and* Haut-Uélé (6/13 zones); the Ariwara–Aru–Mahagi corridor runs to West Nile and on to Eastern Equatoria; INSP names cross-border exchange with Uganda **and South Sudan** as a transmission driver in every context statement; weakest neighbouring health system |
| Rwanda | 0.125 | 0.25 | borders North Kivu, whose affected zones (15/34) are the Beni–Butembo–Lubero axis 200–350 km north of Goma; AFC/M23 movement controls on the Goma–Kirumba road and Lake Edward; readiness 94%, the best of any neighbour |
| CAR | 0.115 | 0.90 | borders Bas-Uélé, where transmission is small but growing (Ganga new on 24 Aug) and detection is weakest (readiness 38%); IOM flags Haut-Uélé growth as needing CAR coordination; a mobile laboratory is deployed at Obo |
| Rep. of the Congo | 0.100 | 0.60 | Congo-River barge traffic from Kisangani (Tshopo, affected, 7/23 zones) and the Kinshasa–Brazzaville crossing; "Fleuve Congo Sans Ebola" corridor initiative |
| Burundi | 0.060 | 0.65 | borders South Kivu (1 cumulative case, ended in May); refugee movement; no readiness score, flagged among the largest gaps |
| Kenya | 0.060 | 0.30 | no DRC land border; risk is the Northern Corridor trucking route through Uganda (Uganda's last case was on the DRC–Uganda route) plus Entebbe/Nairobi transit; isolation units assessed and SOPs finalised |
| Tanzania | 0.050 | 0.50 | borders South Kivu; readiness 53% |
| Zambia | 0.028 | 0.40 | no affected province adjacent; readiness 70% |
| Angola | 0.022 | 0.45 | no affected province adjacent; readiness 64% |

The South Sudan : Rwanda hazard ratio is set at 3.5 : 1. Chamla et al.'s published 12-week
probabilities imply 13 : 1, but they were calibrated in early June when North Kivu was small;
the medRxiv continental ranking puts Rwanda second after South Sudan. 3.5 : 1 is the explicit
compromise.

**Local transmission.** `P(≥1 onward case | importation) = 1 − (1 + Rc/k)^{−k}` with k = 0.18
(Althaus 2015): 0.276 at Rc 0.90, 0.263 at 0.80, 0.233 at 0.60, 0.145 at 0.25. This is then
delayed by the generation interval — the importation must occur early enough for a secondary
infection to occur inside the horizon — using the distribution of the *first* of `Rc/P(≥1)`
offspring infection times, `1 − (1 − F(t))^m` with F the gamma CDF (mean 15.3, sd 9.3).

| | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| South Sudan imported | 0.0315 | 0.0606 | 0.0880 | **0.1140** |
| South Sudan local | 0.0016 | 0.0074 | 0.0143 | 0.0215 |
| Rwanda imported | 0.0091 | 0.0176 | 0.0258 | 0.0338 |
| CAR imported | 0.0083 | 0.0162 | 0.0238 | 0.0311 |
| Rep. of the Congo imported | 0.0072 | 0.0141 | 0.0207 | 0.0271 |
| Burundi / Kenya imported | 0.0044 | 0.0085 | 0.0125 | 0.0164 |
| Tanzania / Zambia / Angola imported | 0.0036 / 0.0020 / 0.0016 | | | 0.0137 / 0.0077 / 0.0060 |
| **ANY_NEIGHBOUR imported** | 0.0702 | 0.1325 | 0.1888 | **0.2405** |
| **ANY_NEIGHBOUR local** | 0.0024 | 0.0118 | 0.0267 | **0.0418** |

Bounds at +4: max 0.1140 ≤ ANY 0.2405 ≤ Σ 0.2662 ✓, and `ANY = 1 − Π(1−pᵢ)` recomputed from
the written 4-dp values so the identity holds on the file's own numbers ✓.

**Uganda (inside the affected set, so outside this CSV).** Zero re-importations in the 10.0
weeks since 2026-06-21 under the closed-border / 31-screened-entry-point regime → Jeffreys
Gamma(0.5, 10.0) per week, uplifted ×1.30 because **Mutwanga** — the Mpondwe corridor zone
carrying 1,047 daily passengers into Uganda in the in-repo cross-border file — has been
affected since 21 August, and damped relative to last round because DRC prevalence is now
declining. `λ ~ Gamma(0.5, scale 0.130)/week` ⇒ P(≥1 by +4) = 1 − (1 + 4·0.130)^{−0.5} =
**0.189** (0.059 / 0.109 / 0.152 / 0.189 by horizon).

---

## 8. Deliverable 3.4 — Underreporting (nowcast at 2026-08-30)

### DRC cases — authoritative multiplier, reweighted by CFR coherence

The **WHO 2nd IHR Emergency Committee meeting report (28 Aug 2026, indicators as of 12 Aug)**
states that "triangulation across multiple methods and data sources further estimated that
the **true size of the epidemic is 3 to 4 times larger** than reflected by surveillance
data" ⇒ `r_C ∈ [0.25, 0.333]`. Africa CDC's Yap Boum (21 Aug) put detection at **30–40%**
⇒ [0.30, 0.40]; earlier WHO statements gave 2–4× ⇒ [0.25, 0.50]. Pushing lower: only ~20% of
cases are found through listed contacts and only ~40% are ever linked to a chain (same
report); 13 listed contacts per case against >40 in Uganda; health-service use down >40% in
transmission areas; WHO notes the case map understates spread where areas are outside
government control. Pushing higher: positivity has fallen sharply and alert volume doubled
since 12 August. Prior: `r_C ~ logNormal(ln 0.305, 0.30)`.

### DRC deaths — community-death arithmetic

With `s` the share of confirmed deaths that are community deaths confirmed by post-mortem
swab, `D_f` facility (CTE) deaths fully ascertained and `a_c` the ascertainment of community
deaths, reported community deaths = `s/(1−s)·D_f` regardless of `a_c`, true deaths =
`D_f(1 + s/((1−s)a_c))`, so

> **`r_D = a_c / (a_c(1−s) + s)`.**

From the INSP daily community/CTE split, week to 30 August: 18/35, 11/29, 35/42, 23/38,
24/38, 41/49, 19/39 ⇒ 171/270 = **0.633**; fortnight to 30 August 0.598. `s ~ N(0.615, 0.030)`.
Ituri death-alert operations 18–21 August: bodies swabbed / death alerts 56/103, 62/82,
45/82, 60/93 ⇒ swab yield **0.624** (N(0.624, 0.070)). Not every EVD community death raises
an alert: alert capture `~ Beta(9, 5)` (mean 0.643), lowered from last round because
health-service use is down >40%, burial refusals are documented in nine health zones, and
some affected areas are outside government control. `a_c = capture × yield` (mean 0.401)
⇒ `r_D ≈ 0.401/(0.401·0.385 + 0.615) = 0.521`.

### Joint reweighting

The two are reweighted by the requirement that the implied **true CFR** `= 0.4836 · r_C/r_D`
be plausible for BDBV: prior logNormal(median 0.345, σ 0.30) truncated to [0.18, 0.62],
spanning the 25–51% historical range (BMC Infect Dis scoping review, 9 July 2026; CDC MMWR
cites 25–50%) with an uplift for very poor care access.

| country | metric | reporting_rate | underreporting_rate | factor |
|---|---|---|---|---|
| DRC | cases | **0.330** [0.283–0.386] (90% 0.228–0.481) | 0.670 | **3.03** [2.59–3.53] (90% 2.08–4.39) |
| DRC | deaths | **0.507** [0.447–0.567] (90% 0.362–0.649) | 0.493 | **1.97** [1.76–2.24] |
| Uganda | cases | **0.895** [0.848–0.926] | 0.105 | 1.12 |
| Uganda | deaths | **0.602** [0.547–0.638] | 0.398 | 1.66 |

Implied true DRC burden at the anchor: **≈ 18,500 cases** (50% CI 15,800–21,500; 90% CI
12,700–26,800) and **≈ 5,800 deaths**, true CFR **0.320** (50% CI 0.275–0.373) — between the
two historical BDBV outbreaks, as required, and the case multiplier 3.03× sits squarely
inside WHO's stated 3–4×.

**Uganda** is anchored on a hard in-repo datapoint rather than a hidden-chain prior alone:
**WHO's weekly external situation report 12 (data to 2 Aug 2026) records 20 confirmed cases
and 2 confirmed deaths *plus 1 probable case and 1 probable death* — 21 total cases and 3
total deaths, CFR 14.3%.** So the confirmed counts already fall short of the officially
recognised burden by at least 1 case and 1 death, capping `r_C ≤ 20/21 = 0.952` and
`r_D ≤ 2/3 = 0.667`. Further hidden cases `H ~ Gamma(1.1, 1.7)` (mean 1.9) give
`r_C = 20/(21+H)` and `r_D = 2/(3 + H·CFR_true)` with `CFR_true ~ N(0.26, 0.09)`. Deaths score
much worse than cases in Uganda purely because the denominator is 3: one unrecognised death
moves the ratio far more than one unrecognised case. `reporting_rate` never reaches 1.0
(hi90 0.947 for Uganda cases). **Uganda underreporting ≤ DRC underreporting at every one of
the five quantiles, for both metrics** ✓.

---

## 9. Deliverable 3.5 — Late reporting (cohort week ending 2026-08-30)

**Cohort convention.** The cohort is the **occurrence week** — cases that truly became cases
in the week 24–30 August — not the publication week. This is the only reading under which
"that week's *true* cases" is meaningful, and it is what makes 3.5 distinct from 3.4: `ρ_0`
absorbs onset-to-confirmation delay as well as publication completeness. It also means the
published week increment of 516 is **not** predicted to be revised: the DRC series is a
confirmation-date cumulative, so late arrivals show up as extra cases in *later* published
weeks, which is exactly what the batch-reconciliation term in §5 does.

Structure follows Höhle & an der Heiden / Lawless. With `ρ_k` the share of the cohort's
*eventual* reports in the published national stream by the end of horizon k,

`unreported_this_week = 1 − ρ₀·r`,  `still_unreported_+k = 1 − ρ_k·r`,
`late_report_+k = (ρ_k − ρ_{k−1})·r`,

with `r` the **same reporting-rate draw as §8** — which is why 3.4 and 3.5 cannot
double-count and why `still_unreported_+4 → underreporting_rate` by construction.

`ρ₀` for DRC cases ~ N(0.780, 0.080). This is materially higher than the 2026-08-25 round's
0.700 because the whole cohort week is now published (SitRep n°108 covers reporting day
30 August, and the anchor is a Sunday), so the only remaining delay is onset-to-confirmation
plus reconciliation; it is well below 1 because sample-to-result runs a day in Ituri but
several in Bas-Uélé, Haut-Uélé and Tshopo (Haut-Uélé transmitted no surveillance data at all
on 25 August; 6–11 Ituri health zones failed to transmit on 23–24 August; five to six
Haut-Uélé points of control were on strike all week). Deaths get `ρ₀ ~ N(0.755, 0.090)` — a
larger recoverable delay, matching WHO's 174/470 = 37% retrospective share for deaths against
272/839 = 32% for cases, and the 329 Ituri CTE deaths still carried as "to be allocated" on
30 August. Weekly catch-up hazard 0.55 (cases) / 0.48 (deaths); a residual `~ Beta(2, 60)`
never closes. Uganda gets `ρ₀` 0.900 (cases) / 0.875 (deaths): the dashboard has been dormant
since the end-of-outbreak declaration (metadata: "updated 35 days ago") but a new case would
be announced immediately, as every case in May–June was. For Uganda these are structural
(conditional) quantities — the cohort week's true count is almost certainly zero.

| | DRC cases | DRC deaths | Uganda cases | Uganda deaths |
|---|---|---|---|---|
| unreported_this_week | **0.744** [0.696–0.783] (90% 0.614–0.830) | **0.621** [0.565–0.674] | 0.204 | 0.481 |
| late_report +1 / +2 / +3 / +4 | 0.032 / 0.014 / 0.006 / 0.003 | 0.048 / 0.024 / 0.012 / 0.006 | 0.039 / 0.014 / 0.005 / 0.002 | 0.032 / 0.013 / 0.005 / 0.002 |
| still_unreported +4 | **0.689** | **0.531** | 0.144 | 0.429 |

Arithmetic check, DRC cases: 0.032 + 0.014 + 0.006 + 0.003 + 0.689 = 0.744 ✓ (the identity is
enforced exactly at 3 dp in the writer). The recoverable part is 0.744 − 0.689 = **0.055 of
the week's true cases**, which is 0.055/0.330 = **16.7% of that cohort's eventual reports
arriving after the week closed** — consistent with, and smaller than, WHO's 32% retrospective
share for the exceptional batch week to 26 July. For deaths: 0.621 − 0.531 = 0.090, i.e.
0.090/0.507 = **17.8% of eventual reports** arriving late, against WHO's 37% for that batch
week.

---

## 10. Cross-deliverable coherence (Step 4)

1. **Numbers ↔ turning points.** The weekly-new median falls 516 → 497 → 479 → 460 → 446, so
   `continued_trend` dominates at short horizons (0.94 at +1, where less than half a
   generation elapses) and, at +4, `peak_decline` (0.26) exceeds `reacceleration` (0.19) —
   the ordering a declining median requires. Because the current regime is itself a decline,
   "still falling at +4" is `continued_trend` + `peak_decline` = **0.69** against
   `plateau` + `reacceleration` = 0.31. `plateau` (0.12) and `peak_decline` (0.26) are both
   meaningful, as the brief requires of a non-growing median. Both the median path and the
   regime probabilities come from the same simulated paths, so no turning point is imposed
   that the paths do not produce, and the median decline is not imposed either — it *is* the
   fitted current regime (§4.2).
2. **Numbers ↔ underreporting.** The reporting rate is wide (DRC cases 90% CI 0.228–0.481, a
   2.1-fold span) and that width is carried into the numbers: the +4 cumulative increment
   90% interval is [1,241, 2,935] around a median of 1,882, i.e. [0.66×, 1.56×]. The
   ascertainment-drift term (σ 0.0045/day, ±13% over four weeks) is the explicit channel by
   which detection uncertainty widens the reported-count intervals. The CFR path matches the
   case-versus-death ascertainment gap: `r_D/r_C = 0.507/0.330 = 1.54`, so the *reported* CFR
   (0.4836) must exceed the true CFR (0.320) by about that factor and must keep drifting up
   while the gap holds and deaths lag cases in a decline — the forecast has it going
   0.4836 → 0.4930 while the implied true CFR stays at 0.320.
3. **Late reporting ↔ underreporting.** `still_unreported_+4` (DRC cases 0.689, deaths 0.531;
   Uganda 0.144, 0.429) is ≥ `underreporting_rate` (0.670, 0.493, 0.105, 0.398) and of the
   same order in every case — the gap is +2.8% for DRC cases, +7.7% for DRC deaths, +7.8% for
   Uganda deaths and +37% for Uganda cases, where the base is small — because both are
   computed from the same `r` draw with
   `still_+4 = 1 − ρ₄·r` and `ρ₄` just short of 1. No backfill is counted as permanent
   undercount and no permanent undercount is counted as backfill.
4. **Late reporting ↔ numbers.** `unreported_this_week` is large (DRC cases 0.744) and ~17%
   of the cohort's eventual reports are still to arrive. That is the explicit reason (a) the
   fitted slope carries the right-truncation correction of +1.06%/week (§4.2), which lifts
   the central regime from −6.92% to −6.05%/week, so the recent dip is read cautiously and
   not extrapolated at face value; and (b) the near-term intervals stay wide — the +1 90%
   interval on the weekly increment is [365, 700] around 497, roughly ±35% at one week out,
   about twice the observed week-to-week variability of the reported series.
5. **Spillover ↔ the rest.** Same affected set, same anchors, same hotspot read. The
   importation hazard is driven path-by-path by the *simulated latent prevalence* from §5, so
   a path that reaccelerates raises its own spillover probabilities and the overall decline is
   why `ANY_NEIGHBOUR` at +4 falls from 0.2722 last round to 0.2405 now. The hotspot reads
   line up: Ganga (Bas-Uélé, 24 Aug) lifts CAR; the Haut-Uélé/Bas-Uélé frontier presence is
   what lifts South Sudan and CAR above their historical zero; Biena, Manguredjipa and
   Mutwanga (North Kivu) keep Rwanda's weight non-trivial and are the ×1.30 uplift on the
   Uganda re-importation hazard; and the prevalence denominator uses the same `r_C` draws as
   §8, so a lower reporting rate means a larger true prevalence and a proportionally larger
   hazard. Uganda's `reacceleration` probability (0.12 at +4) and its numbers upside
   (cumulative cases hi90 22, deaths hi90 3) are the same 0.189 re-importation hazard
   expressed in two other files.
6. **Calibration feedback from the previous rounds.** The 2026-08-25 round put the +1
   (2026-08-30) cumulative case median at **6,218**, 50% [6,148, 6,294], 90% [6,056, 6,438];
   the realised value is **6,100** — inside the 90% interval but *below* lo50. Deaths: median
   **3,022**, 50% [2,980, 3,068], 90% [2,927, 3,147]; realised **2,950**, again below lo50 and
   inside 90%. The 2026-08-18 round did the same at its own +1 (2026-08-23): cases median
   5,745, lo50 5,668, realised 5,584; deaths median 2,749, lo50 2,698, realised 2,680. So the
   central path has been high for two rounds running because the growth read lagged the turn
   (the 2026-08-11 round, by contrast, was well centred: median 4,985 against a realised
   5,021). That is why this round carries a genuinely negative central growth rate
   (−6.05%/week against +1.3%/week a week ago), weights the three short windows at 0.66
   combined, and gives `peak_decline` more mass than `reacceleration` at every horizon beyond
   +1 — while still keeping 0.14 on the long window and a +1.06%/week truncation correction so
   the turn is not over-extrapolated in the other direction.

---

## 11. Self-check

`reasoning/2026-09-01_all-forecast-full_validate.py` runs **1,541 checks — all pass**:
header strings; row counts (16/40/8+8/6/18 per country or neighbour); `forecast_date`,
`anchor_date`, `days_from_anchor` and `horizon_date` identical across all five files, with
every horizon date verified to be a Sunday and exactly 7/14/21/28 days from the anchor;
interval ordering `lo90 ≤ lo50 ≤ median ≤ hi50 ≤ hi90` on every banded row; non-negative
integers, `cumulative = anchor + Σ weekly-new` exactly, `cumulative lo90 ≥ anchor`, 90%
widths widening with horizon, cumulative and incident CFR in band, and no cumulative hi90
collapsed to the anchor; regimes summing to 1 with `continued_trend + any_substantial_change
= 1`, `any_substantial_change = plateau + peak_decline + reacceleration`, death change ≤ case
change at every horizon, and every probability strictly interior; spillover non-decreasing
with `local ≤ imported`, `max ≤ ANY ≤ Σ` and `ANY = 1 − Π(1−pᵢ)` to 4 dp; underreporting
transform coherence (`1 − rate`, `1/rate`) quantile by quantile with Uganda ≤ DRC at all five
quantiles and `reporting_rate` hi90 < 1.0; late-reporting identities
(`still_+k = unrep − Σ_{j≤k} late_+j` and `unrep = Σ late + still_+4`) exact at 3 dp, monotone
`still_unreported`, fractions in [0,1], and `still_+4 ≥ underreporting_rate` and of the same
order; plus the Step-4 cross-deliverable relations of §10 checked numerically.
