# Turning-point / regime-change forecast — 2026 Bundibugyo virus disease outbreak (DR Congo, Uganda)

**forecast_date:** 2026-07-28 (run context)
**Output CSV:** `/home/user/Ebola-Forecast-Claude-all-data-Full/forecasts/turning_points/2026-07-28_full.csv` (80 rows = 2 countries x 2 metrics x 5 events x 4 horizons)
**Analysis scripts:** `/tmp/claude-0/-home-user-Ebola-Forecast-Claude-all-data-Full/5e91208b-7fd1-5599-a812-258c9ffcb417/scratchpad/{analyze.py,analyze2.py,sim.py,sim2.py,write_csv.py}`

This forecast estimates **P(the shape of the curve changes)** — a regime classification. It is **not** a forecast of case or death counts, of spillover, or of under-ascertainment.

---

## 1. Sources

### In-repo outbreak figures (all numbers below trace to these files)

| File | Content used | Latest date |
|---|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | DRC national cumulative confirmed cases / confirmed deaths, daily | 2026-07-25 |
| `data/processed/uganda/numerical_data_uganda_cases.csv` | Uganda new + cumulative confirmed cases, daily | 2026-07-21 |
| `data/processed/uganda/numerical_data_uganda_numerical_values.csv` | Uganda snapshot: cumulative deaths, contacts, testing, travellers | 2026-07-21 |
| `data/processed/uganda/numerical_data_uganda_metadata.json` | Dashboard as-of date (2026-07-21) | — |
| `data/context-summaries/context_summary.json` | 160 qualitative threads (INSP, Africa CDC, WHO AFRO); report_history to 2026-07-26 | 2026-07-26 |
| `data/spread-summaries/spread_summary.json` | 59 location records with per-location status / last confirmed case | 2026-07-25 |
| `data/npi-summaries/npi_summary.json`, `data/pharma-summaries/pharma_summary.json` | Response measures, ETC/lab build-out, trials | 2026-07-26 |
| `data/web_research/{effectiveness,acceptance,other_findings}_summary.json` | Contact-tracing shortfall, under-ascertainment multiplier, Uganda 42-day countdown, vaccine/therapeutic status | accessed 2026-07-28 |
| `data/raw/bdbv2026_mobility_data/README_bdbv2026_mobility_data.md` + `data/cross-border-movements/processed/cross_border__poe_passengers__static.csv` | Uganda–DRC point-of-entry passenger volumes | retrieved 2026-05-18 |

Reporting cadence verified against `context_summary.json` `report_history`: WHO AFRO reports are dated **2026-07-12, 2026-07-19** (both Sundays); INSP publishes daily, Africa CDC near-daily. **Week-ending = Sunday** confirmed.

### Methods sourced from the web (used only for *how* to forecast)

- **Wallinga J, Lipsitch M (2007)**, growth-rate → reproduction-number mapping R = (1 + r/b)^a for a gamma-distributed generation interval — used for the Rt proxy. (Framework retrieved via web search 2026-07-28.)
- **Nash RK, Bhatia S, Morgenstern C, et al. "Ebola virus disease mathematical models and epidemiological parameters: a systematic review." *Lancet Infect Dis* 2024;24(12):e762–e773. doi:10.1016/S1473-3099(24)00374-8** — <https://pubmed.ncbi.nlm.nih.gov/39127058/> (accessed 2026-07-28). Random-effect pooled estimates used as priors: **serial interval 15.4 d (95% CI 13.2–17.5)**, incubation 8.5 d (7.7–9.2), **symptom-onset-to-death 9.3 d (8.5–10.1)**, onset-to-recovery 13.0 d. The review explicitly flags that parameters for non-Zaire *Ebolavirus* species are a knowledge gap — so these are Zaire-derived priors applied to Bundibugyo with caution.
- **Dehning J et al., "Inferring change points in the spread of COVID-19…", *Science* 2020**, doi:10.1126/science.abb9789 — change-point-in-effective-growth-rate framing. <https://www.science.org/doi/10.1126/science.abb9789>
- **US CDC, "Rt: Estimating the direction of disease transmission"** — <https://www.cdc.gov/cfa-modeling-and-forecasting/modeling-handbook/mh-rt.html> (accessed 2026-07-28): peak defined as the turning point where transmission crosses Rt = 1.
- **Historical base rate**: the 2018–2020 Kivu EVD epidemic (started 1 Aug 2018) peaked only in **April 2019 at ~126 confirmed cases/week**, ~8 months in, with several intervening local plateaus and re-accelerations, and ended 25 Jun 2020 with 3,470 cases (WHO / WikiJournal of Medicine "The Kivu Ebola epidemic"; <https://www.who.int/emergencies/disease-outbreak-news/item/11-april-2019-ebola-drc-en>). Used to calibrate how rarely a *clear* peak-then-decline appears inside any given 4-week window of a large, expanding EVD epidemic, and how often transient plateaus do.

No current-outbreak figures were taken from the web; the web-research JSONs in `data/web_research` are in-repo files.

---

## 2. Countries included / excluded

| Country | Status in `spread_summary.json` | Decision |
|---|---|---|
| **DR Congo** | `active`; last confirmed case 2026-07-25; 5 provinces (Ituri, North Kivu, Haut-Uélé, Tshopo, South Kivu-silent) | **Included** |
| **Uganda** | `silent`; last confirmed case **2026-06-21**; last patient discharged 2026-07-16; **42-day countdown started 16 Jul, ends ~27 Aug 2026** (`effectiveness_summary.json`, Matooke Republic 2026-07-16). All 836 contacts completed 21-day follow-up (WHO 19 Jul). | **Included** — a contained-but-not-closed chain. The outbreak is not formally closed at any horizon in this forecast (+4 = 23 Aug < 27 Aug). |
| **France** | `silent`; single imported case (ALIMA physician, symptoms 23 Jun at CDG), recovered and discharged 4 Jul 2026 | **Excluded** — single imported, recovered case; no transmission chain |
| **Germany** | single medical evacuation (US humanitarian worker from Bunia) to Frankfurt high-level isolation unit | **Excluded** — single evacuated case; no local chain |

---

## 3. Frame

- `forecast_date` = **2026-07-28** (Tuesday).
- Horizons = the next four weekly reporting week-endings (Sunday) on/after the forecast date:

| horizon | horizon_date | weekday | days_from_anchor (DRC, anchor 07-25) | days_from_anchor (Uganda, anchor 07-21) |
|---|---|---|---|---|
| +1 | 2026-08-02 | Sunday | 8 | 12 |
| +2 | 2026-08-09 | Sunday | 15 | 19 |
| +3 | 2026-08-16 | Sunday | 22 | 26 |
| +4 | 2026-08-23 | Sunday | 29 | 33 |

Each horizon is a **point-in-time snapshot** — the regime at `horizon_date` versus the anchor trajectory — not a cumulative "emerged by +k". Probabilities are therefore not forced to be monotone in k.

### Anchors

| Country | anchor_date | Cumulative confirmed cases | Cumulative confirmed deaths | Source |
|---|---|---|---|---|
| DRC | **2026-07-25** | **3,200** | **1,405** | `DRC_numerical_data_daily.csv` last row (INSP sitrep published 2026-07-26 for reporting day 25 Jul) |
| Uganda | **2026-07-21** | **20** | **2** | Uganda MoH dashboard snapshot, `numerical_data_uganda_*.csv` |

Sources reconcile on matching dates: the Al Jazeera item captured in `web_research/effectiveness_summary.json` (27 Jul 2026) independently quotes **3,200 infections / 1,405 deaths**, identical to the in-repo INSP-derived anchor. Where aggregators and INSP/WHO differ, INSP/WHO is used.

---

## 4. DR Congo — dynamics read

### 4.1 The 22 July harmonisation must be removed before any growth read

Raw daily increments jump on **2026-07-22** from ~63 cases/day to **+369 cases and +236 deaths in one day** (2,536→2,905 cases; 1,033→1,269 deaths).

`context_summary.json` (surveillance_data_quality / DRC, report_history to 2026-07-26) records the INSP footnote verbatim: INSP **"integrated the harmonised provincial databases of Ituri and North Kivu"** and states that *"the large increases observed in the cumulative counts result mainly from the integration of the harmonised provincial databases and do not reflect only the notifications of the last 24 hours."* Zone-level burden was redistributed (Mongbwalu 364→482, Nizi 224→308, Lita 79→101, Tchomia 23→39) and zone CFRs were reshaped (Bunia 33.5%→25.1%, Rwampara 32.2%→48.0%).

**This is a retrospective backfill, not a transmission event.** Adjustment used: replace the 22-Jul increment with the mean of the four surrounding days (20, 21, 23, 24 Jul) = **70.8 cases / 37.8 deaths**, i.e. an excess of **298 cases and 198 deaths** reallocated out. All growth arithmetic below is on the adjusted series. The raw series is retained for comparison.

### 4.2 Weekly incidence (week-ending Sunday, 7-day-equivalent, adjusted)

| Week ending | New confirmed cases | WoW | New confirmed deaths | WoW |
|---|---|---|---|---|
| 2026-05-31 | 216 | 2.35 | 38 | 6.33 |
| 2026-06-07 | 229 | 1.06 | 53 | 1.39 |
| 2026-06-14 | 258 | 1.13 | 91 | 1.72 |
| 2026-06-21 | 240 | **0.93** | 75 | 0.82 |
| 2026-06-28 | 256 | 1.06 | 113 | 1.50 |
| 2026-07-05 | 321 | 1.25 | 142 | 1.26 |
| 2026-07-12 | 339 | 1.06 | 198 | 1.40 |
| 2026-07-19 | 460 | 1.36 | 248 | 1.25 |
| 2026-07-26 (6 of 7 days, scaled) | **559** | **1.21** | **280** | **1.13** |

(Unadjusted, the last week reads 907 cases / 511 deaths, WoW 1.97 / 2.06 — a spurious near-doubling driven entirely by the harmonisation.)

**Note the June plateau.** Weeks ending 7 Jun → 28 Jun sat at 229 / 258 / 240 / 256 cases — four essentially flat weeks (WoW 1.06, 1.13, 0.93, 1.06) — before re-accelerating in July. INSP itself recorded that "case numbers appeared stable in epidemiological weeks 23 and 24". **The curve has already produced one transient plateau followed by re-acceleration.** That is the single most important empirical fact for calibrating plateau probability: plateaus in this series are real, common, and reversible.

### 4.3 Growth rate, doubling time, Rt proxy

Log-linear regression of log(daily incidence) on time, adjusted series, window ending 2026-07-25:

| Window | Metric | r (per day) | 95% CI | Doubling time |
|---|---|---|---|---|
| 14 d | cases | **+0.0562** | +0.0286 … +0.0837 | **12.3 d** |
| 21 d | cases | +0.0322 | +0.0127 … +0.0516 | 21.6 d |
| 28 d | cases | +0.0316 | +0.0178 … +0.0454 | 22.0 d |
| 14 d | deaths | +0.0394 | +0.0139 … +0.0650 | 17.6 d |
| 21 d | deaths | +0.0322 | +0.0119 … +0.0525 | 21.5 d |
| 28 d | deaths | +0.0317 | +0.0177 … +0.0456 | 21.9 d |

From raw cumulative counts (level-shifted by the harmonisation, so an upper read): cases r = +0.0363/d over 14 d (1,926→3,200), deaths r = +0.0496/d.

**Cross-check against WHO:** WHO's own log-linear fit published 12 Jul 2026 gave **+2.3 %/day (95% CI 2.0–2.5 %)** (`context_summary.json`, risk_assessment/DRC). The 28-day adjusted estimate here (+3.2 %/d) and the 14-day estimate (+5.6 %/d) both sit **above** WHO's mid-July figure — i.e. the growth rate has itself increased since 12 July. This is a genuine acceleration, not just a level shift.

**Rt proxy** (Wallinga–Lipsitch, gamma generation interval; SI mean 15.3 d SD 9.3 and the Nash 2024 pooled SI 15.4 d):

| GI assumption | 21-d window (r=+0.032) | 14-d window (r=+0.056) |
|---|---|---|
| mean 14 d, SD 9 d | **Rt ≈ 1.51** (1.19–1.88) | Rt ≈ 1.98 (1.45–2.60) |
| mean 15.3 d, SD 9.3 d | Rt ≈ 1.57 (1.21–2.00) | Rt ≈ 2.11 (1.50–2.85) |
| mean 12 d, SD 5.2 d | Rt ≈ 1.45 (1.16–1.80) | Rt ≈ 1.89 (1.40–2.51) |

**Rt is comfortably and significantly above 1 on every plausible generation-interval assumption.** The lower 95% bound never touches 1.0. Getting to a *clear peak-then-decline* requires driving Rt from ~1.5–2.1 to below 1 and holding it there — a ~35–55 % reduction in transmission — within four weeks.

7-day rolling mean of adjusted daily confirmed cases: 41 (4 Jul) → 48 (12 Jul) → 66 (19 Jul) → **80 (25 Jul)**. Deaths: 21 → 28 → 35 → **40**.

**State: DRC cases = accelerating.** **DRC deaths = growing, with growth *decelerating*** (death WoW 1.40 → 1.25 → 1.13 while case WoW rose 1.06 → 1.36 → 1.21).

### 4.4 Confounder / reporting-artifact assessment (DRC)

Artifacts that could **mimic a turn without a transmission change**:

1. **Retrospective harmonisation / backfill (large, upward).** Demonstrated on 22 Jul (+298 cases, +198 deaths of backfill). Haut-Uélé was revised 7→14→22→16→38 cases across 12–25 Jul, with a further Wamba case added on 25 Jul; Africa CDC stated on 17 Jul that Haut-Uélé data "remain under harmonisation review". INSP repeats in **every** report 21–26 Jul that "recent fluctuations must be interpreted with caution because of notification delays and progressive consolidation". **Another harmonisation would look like re-acceleration.** This is the single largest artifact risk.
2. **Diagnostic scale-up (upward).** Labs went from 14 (12 Jul) to 16 (19 Jul) operational across Ituri/North Kivu plus INRB Kinshasa and INRB-Goma, with new labs at Logo (20–21 Jul), Haut-Uélé (21 Jul) and Kasenyi/Tchomia (23–24 Jul); 54 lab experts, 2,496 PCR kits, 14,000 RadiOne tests. More testing mechanically raises reported cases.
   - **But test positivity rose at the same time**, which is the discriminating signal: Ituri apparent positivity 37.2 % (20 Jul) → 34.8 → 33.0 → 32.9 → 36.3 → **51.3 % on 25 Jul (115/224 samples)** — the highest of the outbreak; WHO reads Ituri positivity of 37.9–63.3 % as "sustained intense transmission". If the case rise were a testing artifact, positivity would fall. **It rose. The acceleration is real.**
3. **Right-truncation.** The week ending 26 Jul has 6 of 7 days in the anchor file; each Sunday snapshot will initially under-read and be revised up. This biases the *most recent* week down and can create a false apparent plateau at +1.
4. **Death backfill and swab-capacity ceiling (both directions).** 92.3 % of confirmed deaths (397/430 as of 5 Jul, WHO) occurred in the community or before admission, so confirmed deaths depend on post-mortem swabbing throughput, which is saturating: Ituri handled 75 death alerts → 68 burials / 43 swabs (91 %) on 22 Jul, 89 alerts → 71 burials / 49 swabs (80 %) on 23 Jul, 65 alerts → 50/40 on 25 Jul. Families still formally refuse swabs (INSP's first-ranked challenge every day 21–26 Jul) and burial teams were attacked (Muchanga bridge; Nyankunde paralysed). **A reported-death plateau could reflect swab-team saturation rather than falling mortality.**
5. **Response-worker strikes / insecurity (downward).** Providers stopped activities in Bunia HZ (5–9 Jul) — the largest-caseload zone. A repeat would depress reported counts for a week and mimic a peak.
6. **Alert-investigation collapse in new provinces (downward).** Haut-Uélé 24-h alert investigation 77.8 % (22 Jul) → 8.9 % (24 Jul) → 11.5 % (25 Jul); Tshopo 86.7 % (22 Jul) → 27.3 % (23 Jul) → 18.2 % (25 Jul). Undetected cases in expanding provinces suppress reported counts now and generate catch-up spikes later.
7. **Under-ascertainment.** WHO DG: true cases "more than double" official; STAT/AP: WHO estimates 2–4x (`web_research/other_findings_summary.json`, 22 and 25 Jul). Improvements in ascertainment therefore have a lot of headroom to inflate reported growth independently of transmission.

### 4.5 Balance of forces (DRC)

**Downward (toward plateau / peak):**
- Very large treatment-capacity build-out: 100-bed permanent CTE plan finalised (13 Jul), +200 beds planned for Bunia within two weeks (WHO, 5 Jul), +60 beds HGR Bunia, 80-bed Kasenyi CTE started, 50-bed Bambu CTE prepared, Lita CTE extension, Nia-Nia tents rebuilt after the 14 Jul fire.
- Free-of-charge care launched in the four priority Ituri HZs (Bunia, Mongbwalu, Nyankunde, Rwampara) from 29 Jun — reduces care-seeking delay, the key driver of community deaths.
- Diagnostic decentralisation (16 labs) shortens confirmation delay → faster isolation.
- Burial capacity multiplied (SOP harmonisation 18–20 Jul, 4 extra teams to Lita/Nizi, 6 vehicles to Mongbwalu, teams trained at Tchomia/Kasenyi/Nia-Nia/PK51).
- Political surge: new national Incident Manager (Prof. Steve Ahuka) arrived in Bunia 22 Jul; Prime Minister travelled to Tshopo and Ituri 23 Jul; Minister received by the President of Uganda 22 Jul.
- **Concentration**: five Ituri hotspots = 81.7 % of provincial and 72.8 % of national cases (19 Jul); Ituri = 88.6–89.3 % of cumulative cases. INSP argues targeted intensification in a few foci should have outsized impact — a genuine mechanism for a fast inflection *if* it lands.
- Therapeutics: PARTNERS trial (MBP134 + remdesivir) launched 2 Jul; EBO-PEP (obeldesivir post-exposure prophylaxis) launched 13 Jul. **Enrolment is tiny (1 patient on 11 Jul) — negligible population-level effect within four weeks.**

**Upward (toward continued growth / re-acceleration):**
- **No deployable vaccine.** Unlike Zaire *Ebolavirus* outbreaks there is no licensed ring-vaccination tool for Bundibugyo. The ChAdOx1 BDBV Phase I trial began dosing healthy adults in Oxford only in mid/late July (Reuters 13 Jul; Al Jazeera 27 Jul), with ~620,000 doses stockpiled by Serum Institute but **no deployment in DRC or Uganda**. This removes the intervention that bent the 2018–20 Kivu curve and materially lowers the probability of a fast peak.
- **Contact tracing is failing at scale.** Africa CDC (via Xinhua, 22 Jul): of ~97,000 contacts that should have been traced, only ~10,000 identified and 8,500 actively followed. STAT/AP (22 Jul): <9 % of expected contacts monitored and **~80 % of new cases arise from unknown transmission chains**. (Outlets disagree — Euronews 77 %, Al Jazeera ~80 %, HumAngle 87 % for North Kivu — but those use *already-listed* contacts as denominator; the discrepancy is flagged unresolved in `other_findings_summary.json`. Either way the *expected*-contact coverage is ~9–10 %.)
- **Geographic expansion is ongoing and accelerating**, which is fresh susceptible fuel: Haut-Uélé 16→38 cases in a week with a fifth HZ (Rungu) added 23 Jul and new transmission in Isiro (5 confirmed + 2 community deaths in 24 h, 21 Jul); Tshopo/Kisangani (1.6 M people); new Ituri HZs Mahagi (15 Jul), Adja (19 Jul). WHO (12 Jul): the outbreak "appears to be entering a new phase characterised by progressive geographic expansion beyond its original epicentre".
- Nizi is the fastest-growing focus (24 of 73 provincial confirmations on 22 Jul; 20 of 115 on 25 Jul).
- 121→123 infected health workers with 36–37 deaths; IPC scorecards 16–43 % in Tshopo, 25.1 % mean in Musienene/Beni; only 5 functional triage units across 79 Tshopo facilities.
- Insecurity (CODECO, ADF), attacks on burial teams, patient absconding, US$21.5 M funding gap unchanged since 1 June.
- Africa CDC (14 Jul): "the outbreak remains controllable but the window is narrow"; (17, 21 Jul): "active expansion phase". WHO (19 Jul): "continues to intensify despite the ongoing scale-up".

**Net:** upward forces dominate. Continued growth is by a wide margin the modal regime at every horizon. Historical analogy reinforces this: the 2018–20 Kivu epidemic peaked ~8 months in at ~126 confirmed/week; this outbreak is ~3.5 months from its first cases (cluster dating to 1 Apr 2026) and already at ~560 confirmed/week — larger and faster, with a weaker toolkit.

### 4.6 Quantitative anchoring (simulation)

To discipline the numbers I fitted the weekly log-growth process and simulated forward (`sim2.py`; 120k–200k paths):
- Weekly log-growth of adjusted cases since week ending 14 Jun: [0.119, −0.072, 0.063, 0.227, 0.056, 0.305, 0.194]; mean +0.127, sd 0.117, week-to-week innovation sd **0.175**. Deaths: mean +0.238, sd 0.217, innovation sd 0.394.
- Model: AR(1) weekly log-growth (φ = 0.35, σ = 0.11, marginal sd 0.117 matching the data) around a mean with an **uncertain** control drift (δ ~ N(+0.020, 0.030)/week — so ~25 % of paths have an *accelerating*, not decelerating, mean); plus reporting-artifact hazards (backfill 12 %/wk, disruption 8 %/wk). Deaths simulated as a lagged convolution of cases (weights 0.50/0.35/0.15 at lags 1/2/3 weeks) times a drifting reported-CFR with log-noise — this enforces the case-to-death lag structurally.
- Classification at the endpoint uses the **smoothed 2-week local log-growth** ĝ_k: re-acceleration if ĝ_k ≥ g_now + 0.18; peak_decline if ĝ_k ≤ −0.08 **and** below the running maximum; plateau if −0.08 < ĝ_k ≤ +0.07; otherwise continued_trend.

Simulated `any_substantial_change` for cases, across scenarios:

| Scenario | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| base (drift +0.02/wk, artifacts on) | 0.33 | 0.33 | 0.38 | 0.44 |
| no control drift | 0.32 | 0.31 | 0.34 | 0.38 |
| strong control drift (+0.05/wk) | 0.36 | 0.37 | 0.48 | 0.59 |
| artifacts off | 0.21 | 0.18 | 0.27 | 0.36 |

Judgement adjustments applied on top of the base run:
- **Down at +1 and +2.** +1 is only 8 days from the anchor — shorter than one EVD generation interval (~15 d, Nash 2024). A transmission-driven regime change cannot mechanically express itself that fast; almost any +1 change would be a reporting artifact (the simulation attributes 59 % of +1 changes to artifacts). Response scale-up needs ≥2–3 generations (~4–6 weeks) to show.
- **peak_decline held low throughout.** Rt ≈ 1.5–2.1 with a lower CI bound well above 1; no vaccine; ~9–10 % expected-contact coverage; ~80 % of cases off known chains; active geographic expansion. A clear, sustained peak inside four weeks is a tail outcome.
- **plateau given the largest share of the change mass**, because the series has already demonstrated a four-week plateau in June, and because several of the plausible mechanisms (swab-team saturation, targeted intensification in the five Ituri hotspots, right-truncation) produce levelling rather than decline.
- **re-acceleration held at ~0.10–0.11**, mainly reflecting the pending Haut-Uélé/Tshopo harmonisations and urban seeding in Kisangani/Isiro, tempered by the fact that the curve has *already* re-accelerated (so a further marked step-up is a higher bar).

### 4.7 DRC final probabilities

**Cases** (anchor: 3,200 cumulative confirmed, 2026-07-25; ~80 confirmed/day 7-day mean; r ≈ +3.2 to +5.6 %/d; Rt ≈ 1.5–2.1; **accelerating**)

| horizon | continued_trend | plateau | peak_decline | reacceleration | any_substantial_change |
|---|---|---|---|---|---|
| +1 (2026-08-02) | 0.75 | 0.12 | 0.03 | 0.10 | **0.25** |
| +2 (2026-08-09) | 0.71 | 0.15 | 0.04 | 0.10 | **0.29** |
| +3 (2026-08-16) | 0.65 | 0.18 | 0.06 | 0.11 | **0.35** |
| +4 (2026-08-23) | 0.59 | 0.22 | 0.08 | 0.11 | **0.41** |

**Deaths** (anchor: 1,405 cumulative confirmed deaths, 2026-07-25; ~40/day 7-day mean; r ≈ +3.2 to +3.9 %/d; **growing but growth decelerating**, WoW 1.40 → 1.25 → 1.13)

| horizon | continued_trend | plateau | peak_decline | reacceleration | any_substantial_change |
|---|---|---|---|---|---|
| +1 (2026-08-02) | 0.80 | 0.11 | 0.02 | 0.07 | **0.20** |
| +2 (2026-08-09) | 0.76 | 0.14 | 0.03 | 0.07 | **0.24** |
| +3 (2026-08-16) | 0.69 | 0.18 | 0.05 | 0.08 | **0.31** |
| +4 (2026-08-23) | 0.62 | 0.22 | 0.07 | 0.09 | **0.38** |

Death change probabilities are held **below** the corresponding case probabilities at every horizon, consistent with onset-to-death 9.3 d (Nash 2024) plus post-mortem swab and confirmation delay — a 1–3 week lag. A case-curve turn at +1 would only surface in deaths around +2 to +4, so the near-horizon death regime is more strongly pinned to the current trend. The decelerating death WoW and the saturating swab throughput are the reasons plateau nonetheless carries most of the death change mass.

---

## 5. Uganda — dynamics read

### 5.1 State

- Cumulative confirmed cases **20**; cumulative deaths **2** (dashboard as-of 2026-07-21).
- **New confirmed cases have been 0 every day from 2026-06-22 to 2026-07-21** (30 consecutive zero days in the file). Last confirmed case **2026-06-21** — a truck driver on the DRC–Uganda international route, symptomatic 15 Jun, entered Uganda 19 Jun, isolated 20 Jun (`spread_summary.json`).
- 15 of 20 cases imported, 5 local. Chain confined to Kampala/Wakiso.
- All **836** contacts identified since the start completed 21-day follow-up; **0 remaining under active follow-up** from 13 Jul (WHO, 19 Jul). Dashboard: 831 contacts completed, 0 active, 594 alerts verified, 2,482 persons tested, 5,465 travellers screened, 18 recoveries, 0 current admissions.
- Last patient discharged **16 Jul** after two negative tests → **42-day countdown began 16 Jul; Day 5 on 19 Jul; ends ~27 Aug 2026** — one week *after* horizon +4. Uganda remains formally in outbreak throughout the forecast window.
- Growth read: **quiescent / effectively zero incidence.** No growth rate, doubling time or Rt is estimable from 30 zero days. Rt for the Ugandan chain is effectively 0 with a wide upper bound driven by re-importation, not by local transmission.

**Because the chain is quiescent, the salient regime change for Uganda is `reacceleration` — renewed sustained transmission — not plateau or peak.**

### 5.2 Re-introduction hazard

- **Pressure is high and rising.** DRC incidence roughly doubled over the 5 quiescent weeks (weekly confirmed 256 → 559). WHO assessed on both 12 and 19 Jul that "Uganda remains at high risk of re-introduction because of the ongoing outbreak in the neighbouring Democratic Republic of the Congo, continued population movement across the shared border". Africa CDC describes the situation as contained around Kampala with the national task force and border screening still active.
- **Mobility** (`cross_border__poe_passengers__static.csv`, retrieved 2026-05-18): 7 monitored PoEs carry **~4,357 passengers/day** into Uganda (Kamango/Busunga 1,308; Mutwanga/Mpondwe 1,047; Mahagi/Goli 593; Aru/Vurra 566; Ariwara/Odramacaku 448; Boga/Ntoroko 264; Binza/Busanza 131). On the DRC side, Ituri's monitored PoE traveller volumes rose from ~14,000/day (early June) to 47,000–56,000+/day (mid-June onward). This is a static May snapshot and predates the 27 May border closures, so it is an upper bound on formal flow — informal crossings are explicitly flagged by WHO as the residual pathway. Importation pressure is unambiguously material.
- **Counter-evidence:** despite that pressure, **zero detected importations in 5 weeks** while DRC tripled. Attributable to the 27 May closure of official crossings, army-supported PoE screening, and the fact that the early importations were care-seeking travellers from Bunia now served by expanded DRC treatment capacity. Empirical Bayes on 0 events in ~4.3 weeks of quiescence (Jeffreys prior) gives ≈0.10/week for at least one *detected* imported case, scaled modestly for rising DRC incidence but discounted for the closures → **~0.08/week**.
- **Conditional split** of a detected importation: ~35 % establishes renewed sustained transmission (`reacceleration`); ~55 % is an isolated case contained on detection, so incidence nets back to flat at the horizon (`plateau`); ~10 % a small cluster that peaks and is extinguished within the window (`peak_decline`).
- **Detection capability is strong**, which matters because the forecast is on *reported* cases: 4 operational labs incl. mobile labs at Bwera (Kasese) and Arua (both confirmed operational 7 and 11 Jul), <24 h sample-transport turnaround, national + 6 regional EOCs activated, task forces in all 31 high-risk districts, >3,028 VHT members trained across 19 high-risk districts, >3,500 health workers IPC-trained. A re-introduction would very likely be detected and reported quickly — which raises the probability that a true change appears in the reported curve, but also that it is contained fast.

Because a chain seeded early persists, the **snapshot** probability of `reacceleration` rises across horizons, while the transient-blip (`plateau`) probability stays roughly per-week.

### 5.3 Uganda final probabilities

**Cases** (anchor: 20 cumulative confirmed, 2026-07-21; 0 new cases for 30 consecutive days; **quiescent**)

| horizon | continued_trend | plateau | peak_decline | reacceleration | any_substantial_change |
|---|---|---|---|---|---|
| +1 (2026-08-02) | 0.92 | 0.04 | 0.01 | 0.03 | **0.08** |
| +2 (2026-08-09) | 0.90 | 0.04 | 0.01 | 0.05 | **0.10** |
| +3 (2026-08-16) | 0.89 | 0.04 | 0.01 | 0.06 | **0.11** |
| +4 (2026-08-23) | 0.87 | 0.05 | 0.01 | 0.07 | **0.13** |

**Deaths** (anchor: 2 cumulative confirmed deaths, 2026-07-21; static since early June; **quiescent**)

| horizon | continued_trend | plateau | peak_decline | reacceleration | any_substantial_change |
|---|---|---|---|---|---|
| +1 (2026-08-02) | 0.96 | 0.02 | 0.01 | 0.01 | **0.04** |
| +2 (2026-08-09) | 0.95 | 0.02 | 0.01 | 0.02 | **0.05** |
| +3 (2026-08-16) | 0.94 | 0.02 | 0.01 | 0.03 | **0.06** |
| +4 (2026-08-23) | 0.93 | 0.02 | 0.01 | 0.04 | **0.07** |

Deaths sit below cases at every horizon: a death requires a case first, then survives the ~9.3 d onset-to-death delay, then the CFR filter — and Uganda's CFR in this chain has been low (2 deaths / 20 cases = 10 %, against 44 % in DRC) because cases were detected among followed contacts and treated early at the 80-bed Mulago ETU.

No probability is set to 0.00 or 1.00: the floors of 0.01 on `peak_decline` reflect that a small cluster could genuinely peak and extinguish inside a horizon week, and that reporting revisions can create such a shape.

---

## 6. Leading indicators to watch

1. **Ituri test positivity.** The cleanest discriminator between real transmission change and testing artifact. It hit **51.3 % on 25 Jul (115/224)** — a record. A sustained fall below ~30 % while sample volume holds would be the first credible signal of a genuine turn; a further rise means continued growth regardless of what case counts do.
2. **Adjusted weekly incidence, harmonisation-corrected.** Track new confirmed cases per week-ending Sunday with any INSP-footnoted database integration stripped out. Two consecutive weeks with WoW ≤ 1.05 would move plateau above continued_trend.
3. **Any new INSP footnote about "integration of harmonised provincial databases"** — especially for **Haut-Uélé and Tshopo**, both explicitly under harmonisation review. A repeat of the 22 Jul event will produce a spurious `reacceleration` signal. Treat any single-day jump >150 cases as artifact until INSP says otherwise.
4. **Contact-tracing denominator.** Africa CDC's ~10,000 identified of ~97,000 expected. Movement of *identified* contacts toward the expected figure is the precondition for Rt < 1; the already-listed-contact follow-up percentages (77–87 %) are not informative on their own.
5. **Community-death share and post-mortem swab completion.** 92.3 % of confirmed deaths community-acquired; Ituri swab completion 80–91 % against 65–89 death alerts/day. A fall in reported deaths while alert volume holds = swab-team saturation, **not** falling mortality.
6. **Haut-Uélé and Tshopo alert-investigation rates.** Currently collapsed (8.9–18.2 % and 18.2–27.3 %). These provinces are under-detecting now; recovery will generate catch-up spikes.
7. **Nizi, Mongbwalu, Isiro trajectories.** Nizi is the fastest-growing Ituri focus; Isiro is the newest Haut-Uélé focus; Kisangani (1.6 M) is the urban tail risk.
8. **Uganda:** any confirmed case before 27 Aug 2026 resets the 42-day countdown. Watch Bwera and Arua mobile-lab positives and alert verifications on the dashboard, plus the trucking-corridor pathway that produced the 21 Jun case.
9. **Operational disruption:** renewed provider strikes in Bunia/Rwampara (as 5–9 Jul) or attacks on burial teams (Muchanga bridge, Nyankunde) — both depress reported counts and mimic a peak.

## 7. Key uncertainties

- **The 22 July harmonisation** dominates the recent series. My adjustment (neighbour-mean interpolation) is a judgement call; if the backfilled cases actually had onsets concentrated in the last two weeks, current growth is *understated* and the plateau probabilities here are too high.
- **Right-truncation** of the week ending 26 Jul (6 of 7 days) means the last data point may revise upward, again biasing toward an apparent plateau.
- **Zaire-derived parameters applied to Bundibugyo.** Nash et al. (2024) explicitly flag non-Zaire species as a knowledge gap. If the BDBV generation interval is shorter than 15 d, the Rt proxies above are over-estimates (and control is somewhat easier); if longer, they are under-estimates.
- **Under-ascertainment of 2–4x** (WHO) means the reported curve and the true curve can diverge in *shape*, not just level. Improving ascertainment can manufacture apparent re-acceleration; deteriorating access can manufacture apparent plateau.
- **Whether the July response surge bites.** The scale-up (ETC beds, 16 labs, free care, new Incident Manager, PM/presidential engagement) is real and large, but its effect lag is 4–6 weeks — i.e. it lands at the *far end* of this window. This is the main reason plateau probability rises from 0.12 to 0.22 across +1 to +4.
- **Geographic expansion vs. focal concentration.** These pull opposite ways: 89 % of cases sit in Ituri (favouring a targeted, fast inflection) while five new provinces/health zones opened in July (favouring prolonged growth). Which dominates is the dominant structural uncertainty.
- **Uganda's zero-case run** could reflect either genuine interruption plus effective border control, or undetected informal-crossing importation. The former justifies the 0.87–0.92 continued_trend; if the latter, re-acceleration is under-priced.
