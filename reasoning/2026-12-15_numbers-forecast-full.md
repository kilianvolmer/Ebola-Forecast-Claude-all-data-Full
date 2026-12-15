# Four-week-ahead reported-numbers forecast — 2026 Bundibugyo virus disease outbreak, DR Congo

**forecast_date** 2026-12-15 · **information cutoff** 2026-12-15T01:07Z · **country** DRC
**anchor** 2026-12-12 (a **Saturday**) — **13,210** cumulative confirmed cases,
**6,598** cumulative confirmed deaths
**output** `forecasts/numbers/2026-12-15_full.csv` (16 rows)

| horizon | date | weekday | days from anchor | block |
|---|---|---|---|---|
| +1 | 2026-12-20 | Sunday | **8** | **8 days**, Sun 13 Dec – Sun 20 Dec |
| +2 | 2026-12-27 | Sunday | 15 | 7 days, Mon 21 Dec – Sun 27 Dec |
| +3 | 2027-01-03 | Sunday | 22 | 7 days, Mon 28 Dec – Sun 3 Jan |
| +4 | 2027-01-10 | Sunday | 29 | 7 days, Mon 4 Jan – Sun 10 Jan |

This forecast is about **reported confirmed counts only**. It is not a statement about true
incidence, about under-ascertainment, about spread to new provinces or countries, or about
whether the epidemic curve has turned.

**The headline of this round.** The case series is doing nothing: six consecutive
Saturday-ending blocks read **453, 456, 445, 497, 440, 452**, and the EWMA level lands at
**453.2/week**, within **0.3 %** of the anchor week itself. The deaths series is not doing
nothing: it printed **266** on 452 cases, a block κ of **0.5885**, the second-highest of all
29 blocks after the previous week's 0.6273. The unchanged walk-forward rule therefore raises
κ to **0.6079** and the whole revision of the round is on the deaths side: against the
previous round's forecast for the same dates, cases move **−0.1 % to −0.2 %** and deaths
**+0.4 % to +0.7 %**. That direction is the one the scored record has been asking for at
every horizon for six rounds (recent mean log ratio: cases −0.009/−0.034/−0.021/−0.032,
deaths **+0.027/+0.031/+0.050/+0.069**).

---

## 0. Sources

### 0.1 In repository — the only source of current-outbreak counts

| file | what is taken from it |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | **every** case and death figure in this forecast: the anchor, the Saturday-ending weekly blocks, the daily increments, the day-of-week table, the recovered series and the suspected-in-isolation pool. |
| `data/processed/DRC_numerical_data_daily_metadata.json` | column definitions. |
| `data/spread-summaries/spread_summary.json` | the INSP national SitRep sentence for each reporting day, carrying the **provincial split** of that day's new confirmations and the **community-death / treatment-centre-death split**. Parsed day by day and validated against the CSV. |
| `data/context-summaries/context_summary.json` | laboratory positivity and throughput (national where published, provincial thereafter), laboratory functionality, sampling and burial failures, the security / strike / supply / surveillance narrative. |
| `data/npi-summaries/npi_summary.json` | the **national contact-follow-up rate** and contacts under follow-up per day; the provincial **death-alert / safe-burial / body-swab** lines used in §6 (A1) and §8.5. |
| `data/pharma-summaries/pharma_summary.json` | population-level vaccination coverage and the fact that experimental treatment and post-exposure prophylaxis continue (§5). **Product names, regimens and dosing in that file are operational clinical detail outside this task's safety boundary; they were not used, summarised or recorded.** |
| `data/web_research/{effectiveness,other_findings,flexible,acceptance}_summary.json` | screened external material, newest entries **accessed 2026-12-15**, inside the cutoff. Qualitative context and artefact sizing only. **No number from it enters the model's level, rate or κ.** |
| `data/raw/bdbv2026_mobility_data/`, `data/processed/README_bdbv2026_mobility_data.md` | read; **not used** — see §12. |
| `data/processed/uganda/` | read; the Uganda series ends 2026-07-28 at 20 confirmed cases and that outbreak was declared over on 2026-08-26. DRC-only forecast; not used. |
| `forecasts/numbers/*_full*.csv`, `forecasts/all/numbers/*_full*.csv`, `reasoning/2026-12-08_numbers-forecast-full.md` | the previous rounds, scored in §2 and cross-checked in §10.1. Treated as a prior, not copied. |

No `prior_forecasts/` mount exists in this repository; the previous round is read from
`forecasts/numbers/2026-12-08_full.csv` in-repo, as the runtime contract directs.

### 0.2 Web — context and cross-check only; no model input

* **epiforecasts `BVDOutbreakSize`**, development build,
  <https://epiforecasts.io/BVDOutbreakSize/dev/estimates/summary>, *fetched 2026-12-15*:
  **unchanged since last round** — data cut-off still **4 December 2026**, page last updated
  **8 December 2026**. Latest reproduction number **0.98–1.12** (30 % CrI), 0.90–1.23 (60 %),
  0.77–1.48 (90 %); latest growth rate **−0.002 to +0.009 per day** (30 %), −0.019 to +0.031
  (90 %); cumulative infections 24,565–29,106 (30 %), i.e. 1.5–3.0× the confirmed cases at
  its cut-off; CFR 0.49–0.54 (30 %). It publishes **no national weekly case or death
  forecast** — only health-zone forecasts, for the week to 11 December. Cross-check only;
  see §4.4.
* **US CDC Center for Forecasting and Outbreak Analytics**, *Scenario assessment: 2026 Ebola
  disease outbreak caused by Bundibugyo virus in the DRC*,
  <https://www.cdc.gov/cfa-qualitative-assessments/php/data-research/eboladrc2026-scenarioassessment.html>,
  **assessment date 2 November 2026** (indicators as of 30 October), *fetched 2026-12-15* —
  **still not updated**, now six weeks old. Scenario C most likely at moderate confidence;
  reported case growth "not clearly declining", "may have stabilized", with the caveat that
  reporting lags could mask continued growth; it does not expect control before January 2027.
  A preparedness scenario set, not a forecast; **no number taken from it.**
* Two bounded searches (`WebSearch`, 2026-12-15) for (a) a published **national weekly** case
  or death forecast for this outbreak and (b) any announced change to INSP's reporting rhythm
  over the end-of-year holidays returned **nothing on either**. For the twenty-second round
  running, **no external forecast of DRC reported weekly counts exists to compare against**,
  and nothing says whether INSP will publish normally over Christmas and New Year.

*Methods* cited for the model family (methods only; no outbreak number taken from them):
Chowell, Tariq & Hyman, *BMC Medicine* 2019;17:164 (sub-epidemic wave framework);
Roosa et al., *J R Soc Interface* 2020;17:20200447 (damped growth rates for short-term DRC
Ebola forecasts); Worden et al., *PLoS NTD* 2019;13(8):e0007512 (Monte-Carlo percentile
intervals).

### 0.3 In-repo screened research used for qualitative context and artefact sizing

All reach this forecast **through** `data/web_research/`; URLs and dates are those recorded
in the repository's own `source_history` fields, all **accessed 2026-12-15**.

| date | source | what is used |
|---|---|---|
| 10–11 Dec 2026 | Reuters (Dakar), via The Star Malaysia <https://www.thestar.com.my/news/world/2026/12/11/congo039s-ebola-cases-exceed-13000-as-insecurity-hampers-the-response>; Al Jazeera <https://www.aljazeera.com/news/2026/12/11/dr-congo-ebola-cases-top-13000-as-insecurity-plagues-affected-areas>; China Daily Hong Kong <https://www.chinadailyhk.com/article/644102> | **Seven Ituri health zones cut off from humanitarian aid for about two weeks**, with **1,000 contacts unmonitored** and **testing and safe burials prevented**; **18 of the 20 health facilities in the Nizi area closed** and ~80 % of its population displaced; WHO has relocated or evacuated **more than 30 responders**. → **A6 (held, with reasons), A8 up.** |
| 8 Dec 2026 | Al Jazeera with Reuters <https://www.aljazeera.com/news/2026/12/8/ebola-outbreak-set-to-worsen-in-drc-amid-ongoing-clashes-who-warns> | WHO's Catherine Smallwood: fighting is **expected to push cases back up** in Ituri areas previously under control; the Bunia road was blocked for two weeks. → **A8 up.** |
| 9–11 Dec 2026 | Tchadinfos republishing TV5MONDE Afrique <https://tchadinfos.com/2026/12/09/rdc-une-greve-laisse-sept-corps-de-victimes-debola-sans-etre-enterres-a-bunia/>; AP photograph via CP24 <https://www.cp24.com/news/world/2026/12/11/ebola-outbreak-in-congo-tops-13000-confirmed-cases/> and China Daily HK | **Bunia safe-burial teams stopped work 7–9 December** over more than two months of unpaid wages, leaving **seven bodies unburied**. → **A1.** |
| 14 Dec 2026 | ACP <https://acp.cd/province/beni-levee-de-la-greve-des-prestataires-du-pilier-enterrements-dignes-et-securises/> | The **Beni** safe-and-dignified-burial strike was **lifted on 14 December** after a provincial commitment on three months of arrears. → **A1 not raised.** |
| 9–10 Dec 2026 | WHO DG to the UN Security Council, via Benin Web TV <https://beninwebtv.bj/ebola-rdc-mabalako-contaminations-doublent-nord-kivu-decembre-2026/> | New infections in the **Mabalako** health zone **doubled in the month after the November violence**, deaths tripling; 119 attacks on health services verified nationally since May. → **A8 up.** |
| 9–12 Dec 2026 | AP (Edith M. Lederer) via WSB-TV <https://www.wsbtv.com/news/world/un-health-chief/WNAMV65NLY3O3HECU7VZD7RNWM/>; Al Jazeera <https://aljazeera.com/news/2026/12/10/who-calls-for-six-month-truce-to-contain-dr-congo-ebola-outbreak>; MediaCongo <https://www.mediacongo.net/article-actualite-170547_l_epidemie_d_ebola_depasse_les_13_000_cas_confirmes.html> | WHO's DG asked the Security Council on **9 December** for a **humanitarian truce of at least six months**; the **MONUSCO mandate expires 20 December 2026** — the +1 horizon date. As reported this is a request, not a decision. → **A8.** |
| 13–14 Dec 2026 | MediaCongo <https://www.mediacongo.net/article-actualite-170588_ebola_des_organisations_de_jeunes_decretent_une_journee_ville_morte_a_beni_pour_denoncer_la_gestion_de_la_riposte.html>; ACP (Butembo) | A **'ville morte' general shutdown was called for Wednesday 16 December 2026** in **Beni**, and reported also for **Butembo**, against the management of the response. **16 December falls inside the +1 block.** → **NEW artefact A11.** |
| 14 Dec 2026 | Radio Moto <https://www.radiomoto.net/2026/12/14/rdc-tshisekedi-insiste-sur-le-renforcement-des-efforts-de-riposte-pour-eradiquer-ebola/> | The president's state-of-the-nation address puts **19 health zones past 42 days** without a confirmed case (against 17 on 7 December) and Ituri + North Kivu at over 94 % of cases. → **A9.** |
| 14 Dec 2026 | ACP <https://acp.cd/province/ebola-plus-de-vingt-deces-communautaires-objet-dune-reunion-durgence-a-kisangani/> | **More than twenty community deaths in one Kisangani health area** (Kisanga 1, Makiso-Kisangani, Tshopo) triggered an **emergency meeting on 14 December**, with newly confirmed cases in one family. The article does not say the twenty-odd deaths were Ebola-confirmed. → **A9 kept, not cut.** |
| 11 Dec 2026 | ACP / local reporting via `acceptance_summary.json` | Butembo and Katwa officials say patients are **still being hidden** rather than taken to facilities. → §5, A8. |
| 7 Dec 2026 | Radio Okapi <https://www.radiookapi.net/2026/12/07/actualite/sante/ebola-en-rdc-quatre-provinces-sans-nouveau-cas-depuis-plus-de-42-jours>; ABC News | Four provinces past 42 days; **Ituri and North Kivu 94.1 %** of the last 21 days; of 69 health zones ever affected, 46 still reporting, 17 past 42 days, 6 at 21–42 days. → **A9.** |
| 12 Dec 2026 | `other_findings_summary.json` reporting-discrepancy record | In the second week of December outlets **converged on one tally** but still with inconsistent cut-off attribution. Recorded in §4.5. |

**Deliberately not used.** The repository's screened research also contains laboratory-assay,
genomic-sequencing, antiviral-screening, animal-challenge and vaccine/therapeutic-construct
material (for example a December 2026 portable-assay performance paper and a contained
screening-platform paper). That is operational biological-methods content, outside this
task's safety boundary; those records were **not opened for content, not summarised and not
used**, and nothing in this forecast depends on them. Where a source mixes safe
population-level findings with such content, only the high-level counts of **samples
analysed**, **positivity**, **bodies swabbed** and **deaths** are taken.

### 0.4 Scripts (all under `reasoning/code/`, all run with `/usr/bin/python3 -I`)

| script | role | output |
|---|---|---|
| `2026-12-15_numbers-forecast-full_fit.py` | frame: anchor, horizons, **Saturday-ending** weekly blocks, paces, log-linear fits, day-of-week table, provincial daily/weekly splits, laboratory denominators (checked day by day against the CSV), isolation pool, contact follow-up, and a generic score of every past round | `..._frame.json` |
| `2026-12-15_numbers-forecast-full_ratecheck.py` | walk-forward backtest of 20 one-block and 16 multi-horizon rate estimators on the Saturday cut; provincial-vs-national test; lag-1 autocorrelation | `..._ratecheck.json` |
| `2026-12-15_numbers-forecast-full_kappacheck.py` | walk-forward backtest of ten κ estimators; community-death share by week | `..._kappacheck.json` |
| `2026-12-15_numbers-forecast-full_scoreprior.py` | day-of-week-aware re-scoring of every past round, split by metric | `..._scoreprior.json` |
| `2026-12-15_numbers-forecast-full_deathcheck.py` | the deaths side checked three ways — mean reversion, κ-route vs direct-deaths-EWMA, and a deaths-only projector backtest | `..._deathcheck.json` |
| `2026-12-15_numbers-forecast-full_evidence.py` | **rebuilt again this round**: the laboratory route, now from the *provincial* new-sample pairs because INSP's national positivity run stops on 5 December. Its verdict is that the route is **too thin to use** (§4.3) | `..._evidence.json` |
| `2026-12-15_numbers-forecast-full_model.py` | the model: central path, 400,000 joint paths, quantiles, **the published CSV** | `forecasts/numbers/2026-12-15_full.csv`, `..._sim.json` |
| `2026-12-15_numbers-forecast-full_sensitivity.py` | re-runs the central path and the simulation under 25 + 25 alternative judgements | `..._sensitivity.json` |
| `2026-12-15_numbers-forecast-full_validate.py` | the self-check in §13, re-derived from the raw CSV | `..._validate.json` |

---

## 1. Anchor and horizons

**The series stops three days before the forecast date.** The last row of
`data/processed/DRC_numerical_data_daily.csv` is **2026-12-12**, while `forecast_date` is
2026-12-15. The contract fixes the anchor as *"the latest date on or before the cutoff on
which the DRC series reports either cumulative confirmed cases or deaths"*, so:

```
ANCHOR_DATE = 2026-12-12  (Saturday)
anchor cases  = 13,210     <- row "DRC,2026-12-12,13210,6598,3721,,,1082,"
anchor deaths =  6,598     <- same row
cumulative CFR = 6,598 / 13,210 = 0.4995
```

Both figures trace to a single row of the in-repo CSV, and `..._validate.py` re-derives them
from that file independently of the model.

**The anchor is a Saturday for the second round running**, so the weekly blocks keep the
Saturday cut and line up **block for block** with the previous round's. That matters: it is
the first time in several rounds that this round's blocks and last round's are directly
comparable, and it is why the level and κ comparisons below are like-for-like. **29**
consecutive complete Saturday blocks are now available, ending 2026-05-30 … 2026-12-12.

**The +1 block is eight days**, Sun 13 Dec – Sun 20 Dec inclusive, `days_from_anchor = 8`.
The first two of those days (13 and 14 December) have *already happened* at the issue time
but are not in the repository, so +1 is a two-day nowcast bolted onto a six-day forecast.
Because the block runs Sunday-to-Sunday it contains **two Sundays**, so the day-of-week
multiplier is not identically 1 (§7.2). Blocks +2…+4 are full Mon–Sun weeks, multiplier 1.

**Calendar gaps in the last ten weeks:** 2026-10-07, 2026-10-08, 2026-11-02. None is a
Saturday, so no block in the usable history is broken.

**The window crosses three public holidays** — Christmas Day (Fri 25 Dec) inside +2, New
Year's Day (Fri 1 Jan) inside +3, Martyrs' Day (Mon 4 Jan 2027) inside +4 — and a named
protest day, the 'ville morte' of Wed 16 Dec, inside +1. These are handled as artefacts A10
and A11 (§6), not as central-path shifts.

---

## 2. Scoring the previous round, and what changed as a result

### 2.1 The 2026-12-08 round against what has since been observed

That round anchored on 2026-12-05 (12,758 / 6,332) and forecast the **8-day** block to
2026-12-13. Seven of those eight days are now observed (6–12 December); the eighth
(13 December) is not, so `..._scoreprior.py` completes the block with day-of-week weights.

| metric | observed, 6–12 Dec | day-of-week-completed 8-day block | published median | log ratio | PIT |
|---|---|---|---|---|---|
| cases | 13,210 − 12,758 = **452** | **515.4** | 523 | −0.0146 | **45.8** |
| deaths | 6,598 − 6,332 = **266** | **303.3** | 291 | +0.0414 | **62.3** |

**Both inside the 50 % interval; rms log error 0.0310 — the best of the twenty-one scored
rounds.** The all-forecaster's parallel series for the same horizon published 502 and 292,
i.e. slightly further from the case observation and essentially identical on deaths.

**What that does and does not license.** It does not license an architecture change: one
good round is one good round. What it confirms is the *sign* pattern that six rounds now
show, and that is acted on only through the standing rules:

| horizon | recent cases mean log ratio | recent deaths mean log ratio | n |
|---|---|---|---|
| +1 | −0.0093 | **+0.0274** | 8 |
| +2 | −0.0338 | **+0.0306** | 5 |
| +3 | −0.0211 | **+0.0502** | 4 |
| +4 | −0.0324 | **+0.0689** | 3 |

Published **case** medians run 1–3 % hot; published **death** medians run 3–7 % cold, and
the coldness grows with horizon. Coverage over the whole record is 65 % at the 50 % level
and 96 % at the 90 % level (n = 156), so the fans are honest; the bias is in the centre of
the deaths fan, not in its width.

### 2.2 What changed as a result

1. **κ rose to 0.6079** (from 0.5611) by the standing walk-forward rule applied to the
   re-cut series (§8.1). This is the mechanism that corrects the deaths coldness, and it
   does so by **+8.3 %** on every weekly death increment. No extra nudge is added on top.
2. **A8 raised 0.32 → 0.36** on the first reported instance of its mechanism completing
   (Mabalako: infections doubled, deaths tripled, in the month after the November attacks).
3. **A11 added** for the 16 December shutdown; **A10 re-indexed** onto +2/+3/+4 and A2's
   catch-up moved to the two blocks that follow a holiday.
4. Everything else is the standing architecture, re-fitted. **No rule was changed.**

---

## 3. The trend: the backtest, re-run on 29 blocks

`..._ratecheck.py` re-runs the walk-forward exercise from scratch — 29 blocks, 21 scored
one-block predictions and **78** scored multi-horizon predictions, every estimator fitted
only on blocks strictly before the one it predicts.

**Q1 — how much trend should be extrapolated? rms log error, pooled over h = 1…4 (n = 78):**

| estimator | h=1 | h=2 | h=3 | h=4 | **pooled** |
|---|---|---|---|---|---|
| **EWMA(λ=0.50) over 6 blocks, r = 0.15 × slope₄** | **0.2081** | **0.1433** | **0.1439** | **0.1912** | **0.1744** |
| EWMA(λ=0.50), r = 0 | 0.2116 | 0.1493 | 0.1550 | 0.1912 | 0.1791 |
| mean of last 2, r = 0 | 0.2125 | 0.1445 | 0.1515 | 0.1980 | 0.1793 |
| EWMA(λ=0.50), r = 0.30 × slope₄ | 0.2056 | 0.1443 | 0.1490 | 0.2133 | 0.1806 |
| mean of last 3, r = 0 | 0.2162 | 0.1512 | 0.1706 | 0.2033 | 0.1873 |
| persistence (last block), r = 0 | 0.2136 | 0.1795 | 0.1570 | 0.1986 | 0.1888 |
| EWMA(λ=0.50), r = 0.45 × slope₄ | 0.2043 | 0.1521 | 0.1686 | 0.2517 | 0.1968 |
| persistence, r = 1.00 × slope₄ | 0.2487 | 0.3075 | 0.3860 | 0.5354 | 0.3786 |

The winner is unchanged and its margin has widened slightly (2.6 % over the no-trend
variant, now on 78 predictions rather than 74). Beyond 0.15 the error rises monotonically
again, and full trend extrapolation is **2.2× worse** pooled. `RATE_SHRINK = 0.15`,
unchanged for the sixth round.

Over the **last eight** scored blocks only, a six-block **mean** still wins (rms 0.0591)
ahead of the damped EWMA (0.0700) and persistence (0.0739) — but those three estimators now
disagree about the level by about 1 % (six-block mean 457.2, damped EWMA 453.2, persistence
452.0), so the alternative is no longer interesting.
§11 prices it anyway (`LEVEL_BLOCKS = 8` moves cumulative cases at +4 by **+0.0 %**).

**The mechanism, in one number:** the **lag-1 autocorrelation of the national weekly log
change is −0.2360** over 28 changes. A step in one direction anti-predicts another in the
same direction. The same statistic for deaths is **−0.1432** (§8.2). This is why neither the
440→497 spike nor the 497→440 fall nor the 440→452 recovery is carried forward.

**Q2 — does the provincial decomposition earn its place?** Predicting each of the last three
national blocks from the blocks before it: provincial-sum rms **0.0871**, national damped
**0.0827**, national persistence **0.0962**. Three points is thin and is reported as thin;
there is again no evidence the decomposition helps. Sign stability of the weekly log change
over the last four changes: Ituri 0 of 4, North Kivu 1 of 4, Haut-Uélé 1 of 4, Tshopo 1 of 4,
national 0 of 4. **Provincial shares are therefore used only to target province-specific
artefacts (A6, A7, A11), never to project.**

---

## 4. The level

### 4.1 The seven national rate estimators

| estimator | slope / week |
|---|---|
| 3-block log-linear | **−0.04745** |
| 4-block log-linear | −0.00750 |
| 6-block log-linear | −0.00022 |
| 8-block log-linear | −0.01484 |
| 14-day pace (892 vs 942) | −0.02727 |
| 21-day pace (1,389 vs 1,354) | +0.00851 |
| 28-day pace (1,834 vs 1,921) | −0.01159 |
| **mean r̂** | **−0.01434** |
| **× RATE_SHRINK 0.15 → carried rate** | **−0.00215 /week** |

**Six of the seven are negative, but the mean is dominated by one estimator.** The 3-block
log-linear fit reads −4.7 %/week only because the 497 block sits at the left end of its
three-point window; drop it and r̂ is −0.0088. The carried rate of −0.215 %/week is, as in
every round since mid-October, a tilt inside the noise: it moves cumulative cases at +4 by
0.1 % against no trend at all (§11).

### 4.2 The level estimator, with arithmetic

`LEVEL_BLOCKS = 6`, `LEVEL_LAMBDA = 0.50`. The six Saturday blocks and the EWMA weights
(newest first, 0.5079365, 0.2539683, 0.1269841, 0.0634921, 0.0317460, 0.0158730), with older
blocks detrended **forward** at the carried rate so a clean log-linear run evaluates to its
own last block:

```
2026-11-07  453   2026-11-14  456   2026-11-21  445
2026-11-28  497   2026-12-05  440   2026-12-12  452   (the anchor week)

 j=0  ln 452 = 6.113682  -0.000000 = 6.113682  x 0.5079365 = 3.105362
 j=1  ln 440 = 6.086775  -0.002151 = 6.084624  x 0.2539683 = 1.545301
 j=2  ln 497 = 6.208590  -0.004301 = 6.204289  x 0.1269841 = 0.787846
 j=3  ln 445 = 6.098074  -0.006452 = 6.091622  x 0.0634921 = 0.386770
 j=4  ln 456 = 6.122493  -0.008603 = 6.113890  x 0.0317460 = 0.194092
 j=5  ln 453 = 6.115892  -0.010753 = 6.105139  x 0.0158730 = 0.096907
                                        total  = 6.1162783  ->  exp = 453.17
```

**LEVEL = 453.17 cases/week**, which is **100.3 %** of the anchor week's 452 — the tightest
agreement between the EWMA and the anchor week in the whole record. It sits inside the
cluster of the other level estimators: anchor week 452.0, 14-day pace 446.0, 21-day pace
463.0, 28-day pace 458.5, 3-block log-linear 440.9, 4-block 452.8, 6-block 456.6, 8-block
444.9, 10-block 457.3. The spread of that cluster is 440.9–463.0, about ±2.5 %.

`SIGMA_LEVEL` is **derived, not chosen**: the residual sd of ln(block) about the EWMA level
is **0.040350**, the EWMA's effective sample size is 1/Σw² = **2.9077**, so the level's
standard error is 0.040350/√2.9077 = **0.023663**. The level is known to about **±2.4 %**,
against ±3.3 % last round — tighter because the six-block window (440–497) no longer contains
the 503 of late October.

### 4.3 The laboratory route — rebuilt, and this round it cannot be used

The previous two rounds cross-checked the level against an independent laboratory route.
**That route has run out of data.** INSP published a national sample denominator for the
last time on **30 November 2026**, and the dated national positivity run it published
instead **stops on 5 December**. For the anchor week (6–12 December) the in-repo record
carries **no national positivity figure at all** (`..._evidence.json`,
`national_route.days_of_anchor_week_covered` = `[]`).

`..._evidence.py` was therefore rebuilt around the **epicentre new-sample pair** — the count
of new samples from living suspects in Ituri and North Kivu, and how many were positive —
parsed with nine alternative sentence forms. What it recovers:

| date | Ituri new samples | North Kivu new samples | combined positivity |
|---|---|---|---|
| 2026-12-06 | 19 / 107 | 26 / 134 | 18.7 % |
| 2026-12-10 | 14 / 58 | 15 / 98 | 18.6 % |
| 2026-12-11 | 15 / 116 | 16 / 169 | 10.9 % |
| 2026-12-12 | 13 / 102 | 13 / 194 | 8.8 % |

**Four days of the anchor week, and — decisively — zero days in any of the five preceding
weeks with both provinces present.** No week-on-week comparison can be built. The
North-Kivu-only comparison the script does produce (throughput ×1.23, positivity ×3.47
against the week ending 21 November) is an artefact of comparing against 19–20 November, two
abnormally low-positivity days (2.7 % and 4.0 %), and is reported as unusable.

**So this round the level rests on the case series alone.** The one thing the table above
does say, within the anchor week, is that new-sample throughput in the epicentre rose over
10–12 December (156 → 285 → 296 samples) while positivity fell (18.6 % → 10.9 % → 8.8 %) —
weak evidence against an acceleration, on three days, one of which is a Sunday. It is
recorded and **not used**. This is the clearest "too thin" finding of the round (§12).

### 4.4 Cross-check against the only live external model

The epiforecasts dev build has **not** been rebuilt since last round (data to 4 December,
page updated 8 December), so its numbers are unchanged: latest growth rate **−0.002 to
+0.009 per day** (30 % CrI) = **−0.014 to +0.063** in weekly log terms, 90 % band −0.133 to
+0.217. The carried rate here, **−0.00215/week**, sits inside its 30 % band but **below its
midpoint of about +0.025/week**. Carrying that midpoint for four weeks would put the +4 week
at 453.2 × e^0.098 = **500**, which sits between this forecast's **hi20 (490) and hi30
(506)** on the `cases/new +4` row — about its 63rd percentile, inside the published fan but
above its middle. Recorded as a real, small disagreement. **No number from that page enters this
model**; the series' own seven estimators do, and six of them are negative.

### 4.5 Disagreements with the series, recorded

* **Convergence, with the lag still unflagged.** In the second week of December the outlets
  converged on one tally — Reuters (10 Dec), AP via CP24 (11 Dec), Al Jazeera (11 Dec) and
  MediaCongo (12 Dec) all reporting the outbreak "topping 13,000 confirmed cases" — but
  mostly without stating which cut-off date applies. The in-repo series crosses 13,000 on
  **2026-12-09** (13,037). Every figure circulating is a row of the in-repo series on *its
  own* date; a reader comparing this forecast against a news figure must check the date
  first. **The in-repo CSV is the count of record.**
* **A small standing difference.** CDC's scenario page cites 10,498 confirmed cases and
  5,107 deaths as of 31 October against the series' 10,467 and 5,103 (+0.30 %, +0.08 %).
  Different cut or inclusion rule; not material and not used.
* **Mandima.** ACP (14 Dec) reports the zone's chief medical officer giving 781 confirmed
  cases and 511 deaths since 5 June, with more than 300 of the deaths in the community. That
  is a zone-level figure from a single outlet and cannot be reconciled against the national
  series, which is not published by zone. Used only qualitatively.
* **Community-death share.** Outlets carry one-third (AP, 15 Nov), two-thirds (Africa CDC,
  MSF, WHO) and "six in ten" (WHO DG, 9 Dec). The in-repo parsed share for the anchor week is
  **58.4 %**, consistent with the last of these. Flagged in §8.3, where it is used.

---

## 5. Intervention effects inside the window — assessed, and excluded from the central path

* **Therapeutics.** Trial enrolment continues and INSP reports experimental treatment and
  post-exposure prophylaxis continuing in the affected provinces. The one population-level
  effect size in the repository is the previously recorded comparison of trial-participant
  mortality (~21 %) against outbreak-wide mortality (~50 %) (Reuters via Yahoo News,
  30 November 2026, in `data/web_research/effectiveness_summary.json`). **Only that
  population-level comparison is used; product names, regimens and trial-design detail in the
  same records are outside the safety boundary and were not taken.** It **cannot move the
  national κ inside four weeks**, and the series says why: **58.4 % of the anchor week's
  confirmed deaths were community deaths confirmed by post-mortem swab** — people who never
  reached a treatment centre and could not have been enrolled.
* **Vaccination.** Ring vaccination continues at scale (North Kivu vaccinated 346 people on
  10 December and 513 on 11 December, cumulative 8,878; Haut-Uélé cumulative 7,263). Its
  effect, where it works, appears 1–3 incubation periods out and is **already inside the
  plateau the level estimator fits**. No separate term.
* **Risk communication and acceptance.** Coverage reached 31 health zones (~56 % of target)
  and the rumour share of community feedback roughly halved; North Kivu suspended wakes and
  requiem masses and capped burial attendance at 20 relatives (26 November). Pulling the
  other way, Butembo and Katwa officials said on 11 December that **patients are still being
  hidden**, and a shutdown against the response's management was called for 16 December.
  These are slow mechanisms acting on care-seeking and they point both ways — earlier
  presentation means *more* reported cases, concealment means fewer. Not carried centrally.
* **Case isolation and burial.** Both are failing in quantified ways that *reduce* reported
  confirmations. North Kivu's own daily lines for the anchor week: **89 death alerts
  postponed on 6 December, 76 on 9 December, 89 on 10 December, 78 on 12 December**, and on
  **8 December only two bodies were swabbed with eight swab failures**. That is carried as
  **A1**, a reporting artefact, not as an epidemiological effect.

**Conclusion: no intervention effect is carried in the central path.** The level estimator is
fitted to weeks that already contain every intervention now running; what the window could
plausibly add is inside the artefact stack and the fan.

---

## 6. Named reporting artefacts

Each is a judgement stated with the dated evidence that moved it; §11 prices the
alternatives. Because the central path is re-centred (§7.4), the **down** artefacts act on
the left tail and the **up** artefacts on the right tail, rather than on the median.

| id | what it is | this round | moved by |
|---|---|---|---|
| **A1** | transient suppression **not** given back | **held** p 0.33, ×U(0.82, 0.97) | Bunia safe-burial teams **struck 7–9 Dec**, seven bodies unburied; five lifeless bodies intercepted at Ituri's points of control **without any swab** (8 Dec); family refusals in Tshopo left 2 of 13 swabs and 10 of 28 suspected-case samples taken (9 Dec); Tshopo analysed **one** of 46 samples over 7–11 Dec; North Kivu swabbed **two** bodies with eight failures on 8 Dec. **Not raised**: the anchor week's 452 was printed under exactly these conditions, and the Beni burial strike was lifted on 14 Dec. |
| **A2** | additive backlog / harmonisation lump | p **0.05, 0.05, 0.09, 0.09**; U(60, 320) cases, ×0.6396 deaths | Sized on the one unambiguous lump in this series (2026-07-22: ΔC 369, ΔD 236). The anchor week shows none — increments 82, 48, 68, 81, 68, 53, 52, max/mean 1.270. **Re-indexed**: a catch-up for Christmas lands in +3 and for New Year in +4. |
| **A3** | persistent **detection** catch-up | p **0.10** held, ×U(1.03, 1.15) | FOR: a Starlink kit at the Tshopo treatment centre and construction of the Musienene isolation unit (12 Dec); works started on the Kabondo transit centre and finished at Lubunga (11 Dec); Haut-Uélé asked for round-the-clock laboratory staffing (14 Dec). AGAINST: backlogs persist — Tshopo one analysed result from 46 samples, Bas-Uélé 36 samples in transit with none analysed on 11 Dec. The two offset. |
| **A4** | persistent **ascertainment** catch-up | p **0.06** held | The suspected-in-isolation pool fell for a **third** week, 1,312.9 → 1,148.4 → **1,050.9** per day. The contacts-under-follow-up denominator fell with it, 36,090 → **30,976**. Not zero: ~31,000 contacts remain under follow-up at an unchanged 0.8091 follow-up rate. |
| **A5** | reporting-calendar slippage | p **0.08** held | The anchor week has all seven reporting days; the last hole is 40 days back. What matters is the three-day data lag: a late row for 13–14 December arriving after the cut and landing in +1. |
| **A6** | **Ituri** suppression, through Ituri's **38.0 %** share | **held** p 0.60, ×U(0.86, 1.00), continuing at 0.55/0.30 with shrinkage | Seven Ituri health zones cut off for ~two weeks, 1,000 contacts unmonitored, testing and safe burials halted; 18 of Nizi's 20 facilities shut and ~80 % of its population displaced; >30 responders relocated. **Not raised because Ituri's own block was flat** (171.0 → 171.9, +0.5 %): the cost is already printed and already inside LEVEL. |
| **A7** | **Haut-Uélé** suppression, through its **2.3 %** share | **held** p 0.55 | Laboratory reporting covered **3 of 13** health zones (23 %) on 8, 10 and 11 Dec; point-of-entry completeness collapsed to **23.5 %** on 9 Dec before recovering to 82.4 %; contact follow-up the country's weakest at 63.9 %. At a 2.3 % share this knob can move the national block by at most ~0.9 %. |
| **A8** | control degradation → **more** reported cases 1–2 generations later (+2…+4 only) | p 0.32 → **0.36**, ×U(1.03, 1.20)^(0, 1, 1.5, 1.9) | **Mabalako infections doubled and deaths tripled in the month after the November attacks** (WHO DG to the UN Security Council, 9 Dec) — the first reported instance of this mechanism completing; 1,000 contacts unmonitored in the cut-off Ituri zones; WHO expects cases to be pushed back up in Ituri; the MONUSCO mandate expires 20 Dec with no truce agreed. AGAINST: the follow-up **rate** held at 0.8091. |
| **A9** | geographic frontier **re-opening**, additive, +2…+4 | p **0.10** held, U(5, 40)/week | DOWN: **19** health zones now past 42 days (14 Dec) against 17 a week earlier; Sud-Ubangi at 79 days; "Other" provinces zero for a **fourth** consecutive week; Tshopo down to 1.2/week. UP, and why it is not cut: **>20 community deaths in one Kisangani health area** triggered an emergency meeting on **14 December**, with newly confirmed cases in one family. |
| **A10** | **year-end holiday** reporting slowdown | p **(0, 0.35, 0.35, 0.18)**, ×U(0.86, 0.99), drawn independently per block | **Re-indexed** onto +2 (Christmas), +3 (New Year) and +4 (Martyrs' Day, 4 Jan 2027). See §6.1. |
| **A11** | **'ville morte' shutdown of Wed 16 Dec**, +1 only, through North Kivu's **59.4 %** share | **NEW**, p **0.30**, ×U(0.92, 1.00) | See §6.2. |

### 6.1 A10, and why the holidays are still a tail and not a central shift

Christmas Day and New Year's Day both sit at the **end** of their blocks, so any catch-up
lands in the *next* block — which is why A2's probability is raised at +3 and +4. Martyrs'
Day sits at the *start* of +4, so its own catch-up falls inside +4; it is a one-day holiday
of much lower salience, hence p = 0.18 rather than 0.35.

**The only direct evidence this series offers still says no dip.** The outbreak began in May
2026 and has lived through two DRC public holidays, and neither dipped:

* **30 June 2026 (Independence Day):** +73 confirmations in one day, against a 23–30 June
  mean of 41.1/day. **1.78× the weekly mean.**
* **1 August 2026 (Parents' Day):** +74, against a 26 July – 1 August mean of 78.3/day.
  **0.95× — essentially normal.**

Weekend reporting is likewise near-normal (Saturday factor 0.993, Sunday 0.981 over the 35
days to the anchor). A bounded search found nothing announcing a change to INSP's reporting
rhythm over the year end.

So `HOLIDAY_CENTRAL = (1.0, 1.0, 1.0, 1.0)`: **the published median is not moved by the year
end.** A10 carries only the possibility that Christmas and New Year behave unlike an ordinary
DRC public holiday — which the response's documented fragility (two burial-pillar pay strikes
in one fortnight, reagent and refrigeration shortages, lethal attacks on transport
contractors) makes worth a left tail. §11 prices the alternative: imposing a real dip
(`HOLIDAY_CENTRAL = 1, 0.98, 0.96, 0.99`) moves cumulative cases at +4 from 15,077 to
**15,046, −0.2 %**, and deaths from 7,733 to 7,715. **The judgement is not load-bearing**,
which is the main reason it is settled the conservative way.

### 6.2 A11, the 16 December shutdown, and why it is deliberately small

Two youth organisations in **Beni** called a city-wide 'ville morte' for **Wednesday
16 December 2026** against the management of the response, demanding the replacement of
health officials, an audit of response funds and the departure of the provincial response
coordinator; a citizen movement declared the same for **Butembo**. **16 December falls inside
the +1 block**, and North Kivu now prints **59.4 %** of national confirmations with Beni its
largest zone. Structurally this is a reason to expect one depressed reporting day.

**Against that, the one precedent in this series says the effect is near zero.** The
'Stop Ebola' shutdown day of **19 October 2026** in North Kivu was widely observed; the
national series printed **+85** that day against a surrounding run of 40–97, and the weekly
block **rose** 477 → 509.

A11 is therefore sized as **at most about one lost reporting day in North Kivu with no
catch-up**: ×U(0.92, 1.00) on North Kivu's share, i.e. a worst case of −4.8 % on the +1
block and an expected effect of about **−0.7 %**. Left tail, +1 only. §11 shows that
switching it off entirely, or raising it to p = 0.70 with U(0.80, 1.00), moves the +1
5th percentile by at most one case. **Not load-bearing; recorded because the date is named.**

---

## 7. The central path, with arithmetic

### 7.1 Structure

A single national component carries an instantaneous weekly rate λ and a log growth rate r
that damps geometrically, r ← r·φ per week (φ = 0.90). A block of *d* days contributes

&nbsp;&nbsp;&nbsp;&nbsp;`block = λ · (exp(r·d/7) − 1)/r · DOW(d) · HOLIDAY_CENTRAL(d)`

`HALFWEEK_CALIBRATION` converts the observed weekly **total** L into the instantaneous rate
at the end of that week, λ = L / ((1 − e^(−r))/r):

```
cal  = (1 − e^(+0.00215067)) / (−0.00215067) = 1.001076
λ₀   = 453.1750 / 1.001076 = 452.6878 /week
```

### 7.2 The day-of-week term — live, and smaller than last round

Factors from the 35 days 2026-11-08 … 2026-12-12, renormalised to mean exactly 1 (Sunday
first), each with n = 5 — **the first round in a while with no calendar hole in the window**:
**0.9812, 0.9201, 1.1402, 1.1157, 0.9843, 0.8651, 0.9934**.

* **+1** is eight days Sun…Sun, so it double-counts a Sunday:
  raw = (7 + 0.9812)/8 = **0.997653**; with `DOW_SHRINK = 0.50`, **0.998826**.
* **+2…+4** are full Mon–Sun weeks: raw = **1.000000** exactly, so the term drops out.

The adjustment is a tenth of a per cent because Sunday is now almost exactly an average day
(0.981 against 0.927 last round). `DOW_SHRINK = 0.50` is kept as the standing hedge; §11
shows the full range (0.0 → 1.0) moves cumulative cases at +4 by less than 0.02 %.

### 7.3 The resulting path

| block | days | arithmetic | **central new cases** | weekly-equivalent |
|---|---|---|---|---|
| +1 | 8 | λ 452.6878, r −0.002151 → integral 516.722, × 0.998826 | **516.12** | 451.60 |
| +2 | 7 | λ 451.5765, r −0.001907 → 451.146, × 1 | **451.15** | 451.15 |
| +3 | 7 | λ 450.7163, r −0.001716 → 450.330, × 1 | **450.33** | 450.33 |
| +4 | 7 | λ 449.9436, r −0.001544 → 449.596, × 1 | **449.60** | 449.60 |

Against the anchor week's 452, the central weekly-equivalent path is **−0.1 %, −0.2 %,
−0.4 %, −0.5 %**: flat, where the EWMA puts the level.

**Why the published medians sit 0.6–2.8 % above this path.** Published medians are
519, 457, 462, 462 against 516.1, 451.1, 450.3, 449.6 — ratios **1.0056, 1.0130, 1.0259,
1.0276** (`..._validate.json` recomputes these from the published CSV). That gap is
**entirely A2, A5 and A9**, the three mechanisms applied *after* re-centring: A5 moves one
reporting day of the anchor week into +1 on 8 % of paths, A2 adds an occasional lump (9 % at
+3 and +4), and A9 adds 5–40 cases per block on 10 % of paths at +2…+4. The published
weekly-equivalent path is therefore **454.1 → 457 → 462 → 462**: flat, with a +1.8 % drift
across the window.

### 7.4 Re-centring: kept

`RECENTRE_TO_CENTRAL_PATH = True`. A3 and A4 are ratchets (a 6–10 % chance per block of a
permanent ×1.03…1.15 step with no way back), A8 and A9 are one-sided up, while the downward
artefacts A1, A6, A7, A10 and A11 are already inside LEVEL — an EWMA of blocks that were
themselves printed under strike, evacuation and access-denial conditions. Re-centring
corrects that double count; the skew survives as fatter right tails.

The raw simulated medians needed adjusting by **×1.0469, ×1.0063, ×0.9729, ×0.9344**: the
heavy downward artefacts bite hardest on +1 (A1 0.33, A6 0.60, A7 0.55, A11 0.30 all land
there), so re-centring *raises* +1 and *lowers* +3 and +4, where A8's compounding exponent
reaches 1.9. With it **off**, the published median path would be **496 → 455 → 475 → 490**
for cases and 305 → 275 → 289 → 301 for deaths — a path that *starts below persistence and
climbs 10 % by +4* with no evidence behind the climb. **Re-centring stays on**, and the raise
of A8 is therefore a statement about the *right tail*, not about the median.

---

## 8. Deaths

### 8.1 κ rose again, and the rule that picks it is unchanged

κ = confirmed deaths per confirmed case in the **same** Saturday-ending block. The last
twelve blocks:

```
0.5114  0.4465  0.5115  0.4717  0.5501  0.5209  0.4857  0.5373  0.5438  0.4950  0.6273  0.5885
```

The anchor week's **0.5885** (266 deaths on 452 cases) is the **second-highest of all 29
blocks**, after the previous week's 0.6273; the highest before those two, in the whole
plateau regime, was 0.5501. Ten estimators, walk-forward, one block ahead, **23** scorable
blocks (`..._kappacheck.py`):

| estimator | rms log error | mean abs log error | bias | value now |
|---|---|---|---|---|
| **mean2** | **0.0939** | **0.0779** | +0.0149 | **0.60788** |
| mean3 | 0.1046 | 0.0857 | +0.0233 | 0.5702 |
| last | 0.1058 | 0.0867 | +0.0063 | 0.5885 |
| published_hedge | 0.1093 | 0.0892 | +0.0297 | 0.5674 |
| mean4 | 0.1156 | 0.0925 | +0.0322 | 0.5636 |
| ewma(0.35) | 0.1217 | 0.0967 | +0.0440 | 0.5661 |
| pooled6 | 0.1453 | 0.1057 | +0.0482 | 0.5450 |
| mean6 | 0.1564 | 0.1091 | +0.0581 | 0.5462 |
| mean8 | 0.1845 | 0.1314 | +0.0816 | 0.5436 |
| all | 0.2223 | 0.1805 | +0.1788 | 0.4818 |

The **selection rule is unchanged** (lowest rms log error; mean2 also wins on mean absolute
log error) and picks `mean2`: (0.6273 + 0.5885)/2 = **0.60788**.

**The honest statement of the risk.** `mean2` is this round the **highest value in the whole
family** — higher even than `last`. Every alternative κ lowers the published deaths. §11
prices the whole span: `all` (0.4818) moves cumulative deaths at +4 by **−3.0 %**, `mean6`
and `pooled6` by −1.5 %, `mean4`/`mean3`/`ewma35` by −0.9 to −1.1 %, `last` by −0.5 %, and
simply not updating κ at all (last round's 0.5611) by −1.1 %. Read the other way: the κ raise
adds about **87 deaths** to the +4 cumulative median and about **8.3 %** to each weekly
increment.

**Two checks, because this rests on two weeks:**

1. **It is not purely block alignment.** Deaths lag cases, so a week with falling cases
   mechanically prints a high ratio. Re-computing κ against **lag-weighted** cases
   (0.750 × this week + 0.250 × last week) leaves the anchor week at **0.5920** and the
   previous week at 0.6094, against a next-highest of 0.5580 — so alignment explains very
   little of the two-week excess this time.
2. **It has a mechanism, and it is an ascertainment mechanism, not a lethality one.** INSP's
   own provincial laboratory lines for 10–12 December keep showing samples taken from the
   dead testing positive far more often than new samples from living suspects (North Kivu,
   12 Dec: 23.1 % on death samples and 22.2 % on re-samples against 6.7 % on new samples). If
   detection among the living is the part that is failing, the *reported* deaths-per-reported-
   case ratio rises with no change in how lethal the disease is. That is consistent with the
   community-death share sitting at 58–65 % throughout.

### 8.2 The deaths side checked without κ at all

`..._deathcheck.py` asks the deaths blocks three questions directly.

**(a) Do deaths mean-revert too?** Lag-1 autocorrelation of the weekly log change:
**cases −0.2360, deaths −0.1432** (n = 28 changes each). Yes — weaker than cases, but
negative.

**(b) Do two independent routes agree? This round they do not, and the gap has flipped sign.**

```
route 1 (kappa):  0.60788 x (0.7504 x 453.17 + 0.2496 x 452.00) = 0.60788 x 453.6 = 275.7 /week
route 2 (direct): EWMA(0.50, 6 blocks) of the DEATHS series  =                      262.8 /week
                                                                ratio 1.0493 (+4.9%)
```

Last round the κ route sat **2.1 % below** the direct route and the published deaths came in
**4.1 % high**. This round it sits **4.9 % above**.

**(c) Which deaths projector would have scored best?** Walk-forward, one block ahead, n = 21,
on the deaths blocks alone:

| projector | rms | mae | bias | value now |
|---|---|---|---|---|
| **mean2** | **0.2384** | 0.1609 | +0.0078 | **271.0** |
| mean3 | 0.2387 | **0.1472** | +0.0141 | 262.7 |
| ewma6(0.50) | 0.2414 | 0.1448 | +0.0291 | 262.8 |
| persistence | 0.2472 | 0.1639 | +0.0073 | 266.0 |
| mean4 | 0.2614 | 0.1527 | +0.0248 | 257.5 |
| mean6 | 0.3198 | 0.1954 | +0.0528 | 249.2 |

The deaths projectors cluster at **249–271**; the best of them on rms, `mean2`, says **271**,
and the κ route's central +1 weekly-equivalent is **274.6** — within **1.3 %** of it. The
published +2…+4 weekly medians (279, 283, 285) sit **above the whole cluster**, by 3–5 %
against its best member, because the one-sided artefacts add 1.7–4.2 % after re-centring.

**This is recorded as the live tension of the round.** The rule is kept for three reasons:
it is the rule and has been for seven rounds; mean2 wins the κ backtest on both rms and mae
by a clear margin, and wins the deaths-block backtest too; and the scored record has said
for six consecutive rounds that published deaths run cold at every horizon. §11 prices the
alternative that makes the two routes agree exactly (κ = 0.5795 → −0.7 % on the +4
cumulative), and the reader who prefers it should read the deaths medians about 4–5 % lower.

### 8.3 The lag, derived from the community-death share

A community death confirmed by post-mortem swab is notified as a case **and** as a death on
the same day; only treatment-centre deaths lag. Weekly share, parsed from the INSP national
sentence:

| week ending | days parsed | community | treatment centre | share |
|---|---|---|---|---|
| 2026-11-07 | 6 | 108 | 64 | 0.628 |
| 2026-11-14 | 7 | 146 | 99 | 0.596 |
| 2026-11-21 | 7 | 158 | 86 | 0.648 |
| 2026-11-28 | 7 | 161 | 85 | 0.654 |
| 2026-12-05 | 7 | 172 | 104 | 0.623 |
| **2026-12-12** | **4** | **80** | **57** | **0.584** |

The share has oscillated in 0.584–0.679 for six weeks with no trend, so the effective lag is
stable; the anchor week is parsed on only four of seven days and is at the bottom of the
range, which is a reason to treat the fall as noise rather than signal. The weights are
**derived** from it, not chosen:

```
LAG_W_CURRENT = community_share + (1 − community_share) × SAME_BLOCK_CENTRE_FRACTION
              = 0.5839 + 0.4161 × 0.40 = 0.7504        LAG_W_PREV = 0.2496
```

`SAME_BLOCK_CENTRE_FRACTION = 0.40` is carried unchanged for the fifth round, so the weights
move with the data and not with a new judgement. §11 shows its extremes (0.0 and 1.0) move
cumulative deaths at +4 by **less than 0.05 %**.

### 8.4 The central death path

`deaths_h = κ · (0.7504 · weekly_h + 0.2496 · weekly_{h−1}) · days_h/7`, with
weekly_{−1} = 452 (the anchor week):

| block | arithmetic | **central new deaths** | weekly-equivalent |
|---|---|---|---|
| +1 | 0.60788 × (0.7504×451.60 + 0.2496×452.00 = 451.70) × 8/7 | **313.81** | 274.58 |
| +2 | 0.60788 × (0.7504×451.15 + 0.2496×451.60 = 451.26) | **274.31** | 274.31 |
| +3 | 0.60788 × (0.7504×450.33 + 0.2496×451.15 = 450.53) | **273.87** | 273.87 |
| +4 | 0.60788 × (0.7504×449.60 + 0.2496×450.33 = 449.78) | **273.41** | 273.41 |

Published medians 315, 279, 283, 285 are 0.4–4.2 % above these (A2/A5/A9 plus the small
convexity of the κ walk; `kappa_mean_by_block` drifts 0.6091 → 0.6109 across the window
because the truncation is asymmetric about the base). Implied **cumulative** CFR moves
0.4995 → 0.5035 → 0.5070 → 0.5108 → **0.5146**, a drift of 1.5 points across the window,
consistent with κ = 0.6079 sitting well above the cumulative ratio of 0.4995.

### 8.5 A capacity ceiling the deaths series is already pressing against

The deaths count is not incidence-limited; it is swab-limited. North Kivu's daily lines for
the anchor week (`npi_summary.json`): **6 Dec** 78 alerts received, 69 bodies swabbed, **90
postponed**; **8 Dec** 62 received, **2 swabbed, 8 swab failures, 89 postponed**; **9 Dec**
92 received plus 72 carried over, 83 swabbed, 76 postponed; **10 Dec** 75 received plus 98
carried over, 57 swabbed, 89 postponed; **12 Dec** 72 received plus 76 carried over, 58
swabbed, **78 postponed**, three bodies unsecured at Musienene and Kalunguta after refusal
of the body bag.

So roughly **a full day's worth of death alerts is permanently deferred**, and one day in
the anchor week saw post-mortem sampling collapse almost entirely. Two consequences, both
carried in the fan rather than the median: the reported death count **cannot run far above
swab capacity**, which argues against the upper reaches of the deaths fan; and a backlog
that clears can **lurch**, which is part of why A2's death leg exists. This is the main
reason the deaths fan is 15–19 % wider than the case fan in log terms at every horizon.

### 8.6 Assessed and **not** carried: a provincial case-mix term

North Kivu now prints 59.4 % of confirmations and Ituri 38.0 %. If the two had materially
different death-per-case ratios the national κ would drift with the mix. The series does not
support building that in: κ has sat in 0.447–0.627 across seventeen weeks spanning the whole
re-weighting from Ituri to North Kivu with no visible step at the crossover, and §3 Q2 shows
the provincial decomposition does not beat the national series at predicting the national
block. Deaths by province are published only intermittently, so a provincial κ cannot be
built to the same standard as provincial cases. Recorded as assessed and rejected, with the
cost bounded by §8.1's sensitivity range of −3.0 % to 0.

---

## 9. Dependence across horizons, and how the bands widen

All sixteen rows come from **one** simulation of 400,000 joint paths (seed 20261215). On
every path `cumulative_h = 13,210 (or 6,598) + Σ_{j≤h} new_j`; the CSV reports the marginal
quantiles of that single joint distribution. Quantiles do not add, which is why only at +1
does `cumulative = anchor + new` quantile by quantile — and the code **constructs** the +1
cumulative row as `anchor + the +1 new row`, so the identity is exact at all nineteen levels.
The cumulative rows are then forced to be ≥ anchor and non-decreasing across horizons at
every quantile (a no-op in practice; `..._validate.py` confirms it).

**Shared across horizons** (and so making the cumulative fan narrower than four independent
blocks would be): the national rate draw and its damping, the national level draw, the
persistent catch-ups A3/A4, the κ level and its walk, the A6/A7 suppression states, and the
single per-path draws of A8 and A9.
**Independent across horizons:** the per-block process noise and the per-block A1/A2/A5/A10
draws (A11 is a single draw on +1 only).

### 9.1 The width targets are computed, not typed, and split by metric

```
target_{m,h} = sqrt( 0.50 × recent_{m,h}²  +  0.50 × all_{m,h}² ) ,  min step 0.025
```

| h | all record | recent (raw) | recent bias | n | **target** | **achieved** |
|---|---|---|---|---|---|---|
| **cases** +1 | 0.1673 | 0.0528 | −0.009 | 21 / 8 | **0.1241** | 0.1314 |
| cases +2 | 0.2369 | 0.0862 | −0.034 | 20 / 5 | **0.1783** | 0.1687 |
| cases +3 | 0.2446 | 0.0892 | −0.021 | 19 / 4 | **0.2033** ← min step | 0.2057 |
| cases +4 | 0.2831 | 0.0978 | −0.032 | 18 / 3 | **0.2283** ← min step | 0.2298 |
| **deaths** +1 | 0.1802 | 0.1332 | +0.027 | 21 / 8 | **0.1585** | 0.1556 |
| deaths +2 | 0.2559 | 0.1159 | +0.031 | 20 / 5 | **0.1986** | 0.1943 |
| deaths +3 | 0.2751 | 0.1381 | +0.050 | 19 / 4 | **0.2236** ← min step | 0.2453 |
| deaths +4 | 0.3277 | 0.2046 | +0.069 | 18 / 3 | **0.2731** | 0.2692 |

`WIDTH_DEBIAS_RECENT` stays **False** — de-biasing a recent sample of n = 3–8 would remove
more signal than bias, and the minimum step binds at +3 and +4 either way. §11 prices it
(+1 case 90 % interval 426–646 rather than 425–648, i.e. nothing).

**Fit quality, reported honestly.** Two scalars cannot match four targets exactly: for cases
the solved fan is **6 % wider than target at +1**, 5 % narrower at +2, 1 % wider at +3 and
1 % wider at +4. For deaths the κ scalar leaves +3 **9.7 % wider** than its target, which is
A10's left tail plus A2's +3 lump arriving together in that block. Over-wide is the safer
error and it is left in.

### 9.2 Solving for the three scalars

Marginal log-variance is very nearly additive in its sources, so three probe runs at
(rate_scale, noise_scale) = (0,0), (1,0), (0,1) identify each source's contribution and the
case target vector is solved by grid search:

```
rate_scale  : 0.4280 (2026-12-01) -> 0.3461 (2026-12-08) -> 0.3399 (this round)
noise_scale : 1.1748 (2026-12-01) -> 0.8635 (2026-12-08) -> 0.6042 (this round)
   implied per-block process noise = 0.085 x 0.6042 = 0.0514 /week
```

Then, holding that solution fixed, two further probes at κ dispersion scale 0 and 1 identify
the variance κ contributes, and the deaths target vector is solved in closed form:

```
KAPPA_SCALE = 0.4466
   implied kappa common sd = 0.0793 x 0.4466 = 0.0354
   implied kappa walk sd   = 0.1474 x 0.4466 = 0.0465
```

**Why the cut is principled and not a fudge.** κ churn and case churn are **not
independent**: a block that prints few cases mechanically prints a high κ. Stacking the full
κ churn on top of the full case churn therefore adds variance the realised errors say is not
there — §11 shows `KAPPA_SCALE_CALIBRATION = False` publishes a deaths fan with log sd
0.195/0.239/0.290/0.316 against targets of 0.158/0.199/0.224/0.273, i.e. 16–23 % too wide.
The clearest evidence this is the right object to calibrate: once `KAPPA_SCALE` is solved,
the *choice* of κ dispersion becomes nearly irrelevant — a full random walk at 0.1474 and a
pure level draw with the walk off both produce deaths fans within 4 % of the published one,
because the scale simply re-solves.

### 9.3 Why the bands widen with horizon

(i) the rate draw integrates over more weeks; (ii) independent block noise accumulates;
(iii) A8 adds a compounding right tail at +2…+4 and A9 an additive one; (iv) A10 adds a left
tail at +2, +3 and +4 and A2 a right tail at +3 and +4; (v) κ's walk adds to deaths. Deaths
are uniformly **15–19 %** wider than cases in log terms, which is what the scored record
shows (recent +1 rms: deaths 0.1332 against cases 0.0528).

**Against last round's fan**, the case fan is narrower at every horizon (0.131 / 0.169 /
0.206 / 0.230 against 0.143 / 0.172 / 0.203 / 0.237) and the deaths fan narrower at +1, +2
and +4 and wider at +3 (0.156 / 0.194 / 0.245 / 0.269 against 0.170 / 0.204 / 0.233 / 0.280).
The case narrowing is earned: eight consecutive +1 case observations have now landed inside
the 50 % interval.

---

## 10. The forecast

`forecasts/numbers/2026-12-15_full.csv` — 16 rows, header exactly as specified.

**Cases, new** (+1 covers **8 days**, 13–20 Dec; +2…+4 cover 7 days each)

| h | date | lo90 | lo50 | **median** | hi50 | hi90 | weekly-equivalent median |
|---|---|---|---|---|---|---|---|
| +1 | 2026-12-20 | 425 | 480 | **519** | 560 | 647 | 454.1 |
| +2 | 2026-12-27 | 354 | 412 | **457** | 509 | 615 | 457 |
| +3 | 2027-01-03 | 342 | 407 | **462** | 531 | 677 | 462 |
| +4 | 2027-01-10 | 329 | 400 | **462** | 543 | 704 | 462 |

**Cases, cumulative**

| h | date | lo90 | lo50 | **median** | hi50 | hi90 |
|---|---|---|---|---|---|---|
| +1 | 2026-12-20 | 13,635 | 13,690 | **13,729** | 13,770 | 13,857 |
| +2 | 2026-12-27 | 14,038 | 14,123 | **14,190** | 14,267 | 14,417 |
| +3 | 2027-01-03 | 14,420 | 14,553 | **14,662** | 14,790 | 15,011 |
| +4 | 2027-01-10 | 14,786 | 14,976 | **15,135** | 15,322 | 15,640 |

**Deaths, new**

| h | date | lo90 | lo50 | **median** | hi50 | hi90 | weekly-equivalent median |
|---|---|---|---|---|---|---|---|
| +1 | 2026-12-20 | 262 | 293 | **315** | 341 | 407 | 275.6 |
| +2 | 2026-12-27 | 217 | 252 | **279** | 312 | 394 | 279 |
| +3 | 2027-01-03 | 207 | 248 | **283** | 329 | 479 | 283 |
| +4 | 2027-01-10 | 198 | 244 | **285** | 340 | 492 | 285 |

**Deaths, cumulative**

| h | date | lo90 | lo50 | **median** | hi50 | hi90 |
|---|---|---|---|---|---|---|
| +1 | 2026-12-20 | 6,860 | 6,891 | **6,913** | 6,939 | 7,005 |
| +2 | 2026-12-27 | 7,095 | 7,151 | **7,195** | 7,249 | 7,413 |
| +3 | 2027-01-03 | 7,322 | 7,412 | **7,489** | 7,587 | 7,799 |
| +4 | 2027-01-10 | 7,540 | 7,673 | **7,789** | 7,936 | 8,197 |

### 10.1 Revision against the 2026-12-08 round, on the three dates both cover

| date | metric | prior median (cum.) | this round | move | prior 90 % width | this round |
|---|---|---|---|---|---|---|
| 2026-12-20 | cases | 13,748 | **13,729** | −0.14 % | 404 | 222 |
| 2026-12-20 | deaths | 6,887 | **6,913** | +0.38 % | 315 | 145 |
| 2026-12-27 | cases | 14,219 | **14,190** | −0.20 % | 609 | 379 |
| 2026-12-27 | deaths | 7,157 | **7,195** | +0.53 % | 453 | 318 |
| 2027-01-03 | cases | 14,698 | **14,662** | −0.24 % | 881 | 591 |
| 2027-01-03 | deaths | 7,437 | **7,489** | +0.70 % | 626 | 477 |

On weekly-equivalent **new** counts the revision is larger, because each date is a different
block in the two rounds. Comparing like weekly blocks — the 7 days to 20 Dec (prior +2, 463
cases / 260 deaths), to 27 Dec (prior +3, 463 / 262) and to 3 Jan (prior +4, 469 / 266) —
against this round's weekly-equivalents of 454.1 / 275.6, 457 / 279 and 462 / 283, the
revision is **cases −1.3 % to −1.9 %, deaths +6.0 % to +6.5 %**. It comes from two changes
and nothing else: a slightly lower level
(453.2 against 456.6) and a higher κ (0.6079 against 0.5611). The intervals narrow because
each date is now one week closer and because the recent case record keeps improving.

**Cross-check against the parallel all-forecaster series** (`forecasts/all/numbers/`), which
forecast 2026-12-20 from the same anchor one week earlier: it published cumulative **13,705**
cases and **6,877** deaths for that date. This round publishes 13,729 and 6,913 — **+0.18 %**
and **+0.52 %**. Two independently-run pipelines, a week apart, agree on the case level to
within a fifth of a per cent; the deaths gap is the κ raise.

---

## 11. Sensitivity — how far the answer moves under each alternative judgement

Cumulative at +4 on the deterministic central path (published: **15,077 cases / 7,733
deaths**; `..._sensitivity.json`):

| alternative judgement | cases | deaths |
|---|---|---|
| **published** | 15,077 | 7,733 |
| RATE_SHRINK = 0.00 (no trend at all) | 15,091 (+0.1 %) | 7,741 (+0.1 %) |
| RATE_SHRINK = 0.30 / 0.45 | 15,064 / 15,051 (−0.1 / −0.2 %) | 7,726 / 7,719 |
| RATE_SHRINK = 1.00 (full trend extrapolation) | 15,004 (−0.5 %) | 7,693 (−0.5 %) |
| LEVEL_BLOCKS = 1 (persistence: the anchor week's 452 alone) | 15,072 (−0.0 %) | 7,731 (−0.0 %) |
| LEVEL_BLOCKS = 4 / 8 | 15,078 / 15,079 (±0.0 %) | 7,734 / 7,735 |
| LEVEL_LAMBDA = 0.35 / 0.65 | 15,081 / 15,072 (±0.0 %) | 7,736 / 7,731 |
| PHI = 1.00 / 0.75 | 15,076 / 15,078 (±0.0 %) | 7,733 / 7,734 |
| DOW_SHRINK = 0.0 / 1.0 | 15,078 / 15,076 (±0.0 %) | 7,734 / 7,733 |
| **HOLIDAY_CENTRAL = (1, 0.98, 0.96, 0.99)** | **15,046 (−0.2 %)** | **7,715 (−0.2 %)** |
| κ = last (the anchor week alone, 0.5885) | 15,077 | 7,697 (−0.5 %) |
| **κ = 0.5795 (the value that makes the κ route equal the direct deaths EWMA)** | 15,077 | **7,680 (−0.7 %)** |
| κ = mean3 (0.5702) | 15,077 | 7,663 (−0.9 %) |
| **κ not updated at all (last round's 0.5611)** | 15,077 | **7,646 (−1.1 %)** |
| κ = mean4 (0.5636) / ewma35 (0.5661) | 15,077 | 7,651 / 7,655 (−1.1 / −1.0 %) |
| κ = mean6 (0.5462) / pooled6 (0.5450) | 15,077 | 7,618 / 7,616 (−1.5 %) |
| **κ = all (0.4818, includes the growth phase)** | 15,077 | **7,498 (−3.0 %)** |
| SAME_BLOCK_CENTRE_FRACTION = 0.0 / 1.0 | 15,077 | 7,734 / 7,733 (±0.0 %) |
| all of the 2026-12-08 round's settings together | 15,077 | 7,646 (−1.1 %) |

**Nothing on the central path moves the case answer by more than half a per cent, and
nothing but κ moves deaths at all.** The honest headline for deaths is the asymmetry: κ is
the highest member of its family this round, so **every** alternative lowers the published
deaths, by 0.5 % (κ = `last`) to 3.0 % (κ = `all`).

Spread (new cases at +1 and +4, 5th / 50th / 95th percentile):

| alternative judgement | +1 (8 days) | +4 | cases log sd |
|---|---|---|---|
| **published** | 425 / 519 / 648 | 329 / 463 / 705 | 0.131 / 0.169 / 0.206 / 0.230 |
| WIDTH_RECENT_WEIGHT = 0.00 (whole record only) | 390 / 521 / 713 | 292 / 465 / 765 | 0.183 / 0.219 / 0.260 / 0.293 |
| WIDTH_RECENT_WEIGHT = 1.00 (recent record only) | 434 / 518 / 625 | 356 / 462 / 682 | 0.117 / 0.150 / 0.180 / 0.196 |
| WIDTH_CALIBRATION = False (untuned priors) | 393 / 521 / 707 | 235 / 468 / 918 | 0.179 / 0.265 / 0.345 / 0.415 |
| width targets pooled across metrics | 416 / 520 / 667 | 320 / 464 / 718 | 0.146 / 0.182 / 0.219 / 0.245 |
| WIDTH_MIN_STEP = 0.040 | 428 / 519 / 641 | 312 / 464 / 729 | 0.126 / 0.177 / 0.223 / 0.257 |
| **RECENTRE_TO_CENTRAL_PATH = False** | 407 / **496** / 619 | 347 / **490** / 743 | 0.131 / 0.169 / 0.206 / 0.230 |
| A8_P = 0.00 / 0.60 | 425 / 519 / 649 · 425 / 519 / 648 | 323 / 462 / 693 · 326 / 463 / 696 | — |
| A9_P = 0.00 / 0.20 | 425 / 519 / 647 both | 328 / 461 / 703 · 331 / 465 / 709 | — |
| A10 off / A10 at p 0.70 with U(0.78, 0.97) | 423 / 519 / 650 · 429 / 519 / 639 | 328 / 463 / 708 · 329 / 462 / 702 | — |
| **A11 off / A11 at p 0.70 with U(0.80, 1.00)** | 425 / 519 / 647 · 424 / 519 / 648 | 329 / 463 / 705 both | — |
| A1_P = 0.00 | 431 / 520 / 658 | 331 / 463 / 707 | — |
| A6_P back to 0.45, A7_P to 0.35 | 425 / 519 / 648 | 329 / 463 / 705 | — |

And for deaths:

| alternative judgement | +1 | +4 | deaths log sd |
|---|---|---|---|
| **published** | 262 / 315 / 407 | 199 / 286 / 494 | 0.156 / 0.194 / 0.245 / 0.269 |
| **KAPPA_SCALE_CALIBRATION = False** (κ dispersion raw) | 240 / 316 / 437 | 175 / 286 / 503 | **0.195 / 0.239 / 0.290 / 0.316** |
| κ walk as a full random walk at 0.1474 | 261 / 315 / 408 | 197 / 286 / 495 | 0.157 / 0.197 / 0.248 / 0.273 |
| κ walk off (a pure level draw) | 259 / 315 / 412 | 202 / 285 / 490 | 0.161 / 0.194 / 0.241 / 0.262 |
| WIDTH_RECENT_WEIGHT = 0.00 / 1.00 | 242 / 317 / 448 · 271 / 314 / 389 | 174 / 288 / 524 · 220 / 284 / 482 | 0.195 … / 0.140 … |

**The three judgements that actually matter**, in order: (1) **κ** — the only thing that
moves the deaths centre, and it moves it by up to 3 %; (2) how much weight the recent record
gets in the width target — the whole range moves the +1 90 % interval from 390–713 to
434–625; (3) whether the median is re-centred — without it the whole path tilts up, +1 from
519 to 496 and +4 from 463 to 490. **Every artefact probability, taken one at a time, moves
the published numbers by less than 1 %**, and A11 by less than 0.2 %.

---

## 12. Where the data were too thin for a defensible forecast

* **The laboratory route has run out.** INSP published a national sample denominator for the
  last time on **30 November 2026** and its national positivity run stops on **5 December**.
  The anchor week has **no national laboratory figure at all**, and the provincial
  replacement covers four of seven days with **no comparable days in any preceding week**
  (§4.3). For the first time in several rounds the level rests on the case series alone, with
  no independent corroboration. This is the single largest loss of evidence this round.
* **Any holiday effect.** This series has never been observed over a Christmas or New Year,
  and no source says whether INSP will publish normally. Two DRC public holidays inside the
  series show no dip, so the central path assumes none; A10 carries the alternative as a left
  tail. **If reporting pauses over 25–27 December and 1–3 January, the +2 and +3 published
  medians will be too high** and the catch-up will land in +3 and +4. This remains the
  largest known unmodelled risk in the long horizons.
* **κ rests on two weeks.** 0.6079 is the mean of the two highest blocks of 29. The mechanism
  (§8.1) and the direction of the scored record (§2.1) both support it, but the deaths-block
  projectors say 249–271 and the published +2…+4 medians sit above all of them. §11 prices
  the whole family; a reader who prefers the direct route should read the deaths medians
  4–5 % lower.
* **The community-death share for the anchor week is parsed on four days of seven** and is
  at the bottom of its six-week range (0.584). It feeds only the lag weights, whose extremes
  move cumulative deaths at +4 by under 0.05 %.
* **Post-mortem swab capacity is a ceiling that is not modelled explicitly.** North Kivu
  defers roughly a day's worth of death alerts every day (§8.5). The deaths forecast is
  therefore partly a forecast of swab throughput, and nothing in the repository forecasts
  that. It is carried as fan width, not as a term.
* **The mobility data** (`data/raw/bdbv2026_mobility_data/`, 68 files, manifest `checked_at`
  2026-07-27) were read together with `data/processed/README_bdbv2026_mobility_data.md`.
  **Every component ends well before the forecast window**: the OSRM travel-time and
  road-distance matrices are a single static routing run (`period: 2026-03`); the
  cross-border passenger vector is a static mean from a report dated 18 May 2026; the IOM DTM
  relocation matrices run weekly only to **2025-12-22**; the Flowminder CDR relocation
  matrices describe relocations **2026-03 → 2026-04**; and the short-trip cohort snapshots
  end **2026-06-08**. The README also flags that the March Flowminder inflow file is
  byte-identical to the outflow file and must not be used for directional features. Nothing
  in the mirror speaks to December 2026, and the quantities are movements between health
  zones rather than anything that maps onto a national *reported* weekly count. **Read, and
  not used** — the reason is data coverage, not a judgement about mobility.
* **The provincial decomposition** is parsed on 6 of 7 days for the anchor week but does not
  beat the national series at predicting the national block (§3 Q2, n = 3). Used only for
  artefact targeting.
* **The +1 block's first two days** (13–14 December) have already happened but are not in the
  repository. Nothing in the repository constrains them; they are forecast, not nowcast, and
  the three-day lag is itself a reason the +1 interval is not narrower.
* **Whether the 16 December shutdown took place** is unknown as of the cutoff; no report of
  observance was located (§6.2).

---

## 13. Self-check

Run by `..._validate.py`, which re-derives the anchor and the blocks from the raw CSV
independently of the model:

* **anchor re-derived from `data/processed/DRC_numerical_data_daily.csv`: 2026-12-12,
  cases 13,210, deaths 6,598** — matches the CSV's `anchor_date` and the +1 identity.
* header matches the specification exactly; **16 data rows**; 16 distinct
  metric × type × horizon combinations; `country` = DRC on every row; `forecast_date` =
  2026-12-15 on every row.
* horizon dates 2026-12-20, 2026-12-27, 2027-01-03, 2027-01-10 — all **Sundays**, all
  strictly after the forecast date — with `days_from_anchor` 8, 15, 22, 29, each consistent
  with `horizon_date − anchor_date`.
* `new` at +1 covers the **8-day** bridging interval 13–20 December; `new` at +2…+4 covers
  the 7 days ending each horizon date.
* every value is a **non-negative integer**; all nineteen quantiles **ascend** on every row.
* **+1 cumulative = anchor + +1 new at all nineteen quantile levels** (constructed that way
  in code, then verified: 13,210 + 519 = 13,729; 6,598 + 315 = 6,913).
* cumulative quantiles are **≥ anchor** and **non-decreasing across horizons** at every
  quantile level.
* every current-outbreak figure traces to `data/processed/DRC_numerical_data_daily.csv` or,
  for the narrative indicators, to the named in-repo summary file; every web input carries a
  URL and a date in §0.2–0.3; **no number from a web source enters the level, the rate
  or κ.**

**ALL CHECKS PASSED.**
