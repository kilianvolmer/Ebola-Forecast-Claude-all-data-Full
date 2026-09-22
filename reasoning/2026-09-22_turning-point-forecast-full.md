# Turning-point / regime-change forecast — 2026 Bundibugyo virus disease outbreak
## DR Congo, and cross-border Uganda · `forecast_date` = **2026-09-22**

**Output:** `/home/user/Ebola-Forecast-Claude-all-data-Full/forecasts/turning_points/2026-09-22_full.csv`
(80 rows = 2 countries × 2 metrics × 5 events × 4 horizons)

**Scripts**
- `/home/user/Ebola-Forecast-Claude-all-data-Full/reasoning/2026-09-22_turning-point-forecast-full_sim.py`
  — two-component Monte-Carlo regime classifier (200,000 paths + 8 sensitivity variants);
  writes `…_sim.json`
- `/home/user/Ebola-Forecast-Claude-all-data-Full/reasoning/2026-09-22_turning-point-forecast-full_write_csv.py`
  — writes the CSV and runs the self-check

**What this is.** A forecast of **P(the shape of the curve changes)** — a regime
classification at four weekly endpoints. It is **not** a forecast of case or death
counts, of geographic spillover, or of the true (under-ascertained) burden.

---

## 1. Sources

### 1.1 In-repo outbreak figures (every number below traces here)

| File | Content | Coverage used |
|---|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | INSP national daily cumulative confirmed cases, confirmed deaths, recoveries, suspected cases in isolation | **120 rows, 2026-05-14 → 2026-09-18** (verified). Anchor **7,614 / 3,676** |
| `data/processed/uganda/numerical_data_uganda_cases.csv` | Uganda daily new / cumulative confirmed cases | **66 rows, 2026-05-15 → 2026-07-28** (verified). Last non-zero day **2026-06-21** |
| `data/processed/uganda/numerical_data_uganda_numerical_values.csv` | Uganda dashboard snapshot | rows for 2026-07-21 and **2026-07-28** |
| `data/processed/uganda/numerical_data_uganda_metadata.json` | `dashboard_as_of_date` = **2026-07-28**, "Updated 56 days ago" | — |
| `data/context-summaries/context_summary.json` (247 records) | WHO / INSP / Africa CDC narrative: risk assessment, surveillance quality, security, mobility, health system | narrative to **2026-09-19** |
| `data/spread-summaries/spread_summary.json` (80 records) | per-location status, first / last confirmed case, spread pathway | to **2026-09-20** |
| `data/npi-summaries/npi_summary.json` (178) | contact tracing, rings, burials, PoE screening, IPC | to **2026-09-20** |
| `data/pharma-summaries/pharma_summary.json` (105) | ETC capacity/occupancy, vaccination, therapeutics | to **2026-09-20** |
| `data/context-summaries/screened_reports.json` | 266 source reports; newest = **`2026-09-19_INSP_report.pdf`** (screened 2026-09-22); AfroWHO weeklies dated **2026-09-06** and **2026-09-13** — both **Sundays**, confirming Sunday week-endings |
| `data/web_research/*.json` (6 files, 532 records) | screened literature / institutional sources with URLs and access dates |
| `data/raw/bdbv2026_mobility_data/` + `README_bdbv2026_mobility_data.md`, `manifest.json` | OSRM travel-time matrices, Uganda–DRC point-of-entry passenger volumes, IOM DTM IDP matrices, Flowminder CDR relocation matrices | **static / historical only** (latest window 2026-04 → 2026-06-08); contributes coupling structure, **no current temporal signal** |

**Prior (used as a prior, not copied):** `reasoning/2026-09-15_turning-point-forecast-full.md`
and `forecasts/turning_points/2026-09-15_full.csv`.

### 1.2 Method and parameter sources (web / literature — all cited)

| Used for | Source |
|---|---|
| Sub-national Rt heterogeneity as the mechanism behind an aggregate plateau — national Rt 1.03 masking health-zone Rt from **0.35 (Beni-area zones) to 1.11 (Mandima)** in the 2018–20 Nord-Kivu EVD outbreak | Mizumoto, Chowell et al., *Eurosurveillance*, Oct 2019 — https://pmc.ncbi.nlm.nih.gov/articles/PMC6807257/ (fetched 2026-09-22) |
| Calibration ceiling on peak calls: "the time at which growth halts … cannot be calculated with certainty before the turning point is actually attained"; a slowdown during expansion permits inference of neither the position of the maximum nor whether control will hold | Castro, Ares, Cuesta & Manrubia, *PNAS* 2020;117(42):26190–96 — https://www.pnas.org/doi/full/10.1073/pnas.2007868117 (retrieved 2026-09-22) |
| Generation-interval / onset-to-death priors: pooled **serial interval 15.4 d (95% CI 13.2–17.5)**, incubation 8.5 d, **onset-to-death 9.3 d** | Nash, Bhatia, Morgenstern et al., *Lancet Infect Dis* 2024 — https://doi.org/10.1016/s1473-3099(24)00374-8 (in-repo `flexible_summary.json`) |
| BDBV-specific GI mean **15.3 d** used in the 2026 outbreak's own R₀ estimation; explicit warning that confirmed-only growth rates are an ascertainment artefact | Fujiwara & Nishiura, *New Microbes New Infect*, 7 Jul 2026 — https://pmc.ncbi.nlm.nih.gov/articles/PMC13380055/ |
| BDBV incubation ≈ 6.3 d; corpse handling aOR 3.83; no BDBV persistence data | Bongiovanni et al., *Int J Infect Dis*, 28 Jun / 6 Aug 2026 — https://doi.org/10.1016/j.ijid.2026.108939 |
| "Detection ceiling" argument — a flat case count with a rising death-to-case ratio is hard to reconcile with a true transmission plateau | Bouhentala, medRxiv 17 Jul 2026 — https://doi.org/10.64898/2026.07.16.26358218 (single-author preprint, low confidence) |
| Provincial Rt heterogeneity for **this** outbreak: Ituri 0.91 (0.68–1.24), Nord-Kivu 1.23 (0.87–1.72), Haut-Uele 1.79 (1.24–2.67) for w/e 6 Aug 2026 | Verheyden & Nzanzu Mudogo, medRxiv 22 Aug 2026 — https://www.medrxiv.org/content/10.64898/2026.08.19.26360792v1.full (preprint) |
| September **rentrée** introduction pressure ≈ 11 infected school-age children (2.5–97.5%: 5.6–21.0); top zones Bunia, Rwampara, Nizi, Katwa, Nia-Nia | Verheyden & Nzanzu Mudogo, medRxiv 23 Aug 2026 — https://www.medrxiv.org/content/10.64898/2026.08.20.26360976v1.full (preprint) |
| Growth deceleration: doubling time **8.9 → 19.5 → 25.1 d** (−64.1% in growth rate) over 14 May–14 Jul 2026 | Lupande Mwenebitu et al., Preprints.org 18 Aug 2026 — https://doi.org/10.20944/preprints202608.1151.v1 (preprint) |
| Sub-exponential after **16 Aug 2026** (cumulative below the exponential fit) | Nesteruk, Research Square 7 Sep 2026 — https://doi.org/10.21203/rs.3.rs-10910292/v1 (preprint) |
| Upper anchor on Uganda re-introduction hazard: **94.2% over 12 weeks** (rejected as an operative rate, §4.2) | Chamla, Belizaire et al. (WHO), *Lancet Infect Dis*, 25 Jun 2026 — https://www.eurekalert.org/news-releases/1133585 |
| Forecast-horizon discipline: 21 days, not 28, is the longest routinely supportable horizon on this outbreak's own history | rolling-origin evaluation preprint, medRxiv 30 Jul 2026 — https://doi.org/10.64898/2026.07.28.26359159 |
| Reporting latency: the official figure becomes public a median of **2 days** after its data date | Nyman, medRxiv 8 Sep 2026 — https://www.medrxiv.org/content/10.64898/2026.09.05.26362336v1.full |
| Uganda's WHO 42-day post-declaration monitoring window from **28 Jul 2026** | WHO DON614, recorded in `flexible_summary.json` |

The **Rt proxy** used throughout is the task-specified `Rt ≈ exp(r·T)` with `T ≈ 14 d`
(Wallinga–Lipsitch form with a point-mass generation interval). It is cross-checked
against `T = 15.3 d`; the two differ by <1.5 percentage points on every figure quoted.

---

## 2. Frame

### 2.1 Countries

| Country | Evidence | Decision |
|---|---|---|
| **DR Congo** | `spread_summary.json`: country record **`active`**, first case 2026-05-14, **last confirmed 2026-09-19**; 7 affected provinces (Ituri, North Kivu, Haut-Uele, Tshopo, Bas-Uele, South Kivu, Sud Ubangi); ~65 affected health zones; INSP 19 Sep: all of Ituri, North Kivu, Haut-Uele, Tshopo and Bas-Uele notified ≥1 confirmed case in the preceding 7 days | **Included** |
| **Uganda** | `spread_summary.json`: country record **`ended`**, last confirmed case **2026-06-21**; `context_summary.json`: "Uganda's Ministry of Health declared the outbreak over on **28 July 2026**, the country having reported no new confirmed case since 22 June 2026 and having entered its countdown on 16 July"; WHO's 42-day post-declaration monitoring ran to **≈8 September 2026** and is now closed | **Included with an explicit caveat.** On a strict "not formally closed" reading Uganda would be *excluded* — it is closed by both the national MoH and WHO. It is retained because (i) the task names cross-border Uganda and eight prior rounds carry it, preserving continuity of the scored series, and (ii) the live regime question — post-declaration **re-introduction** — remains real (IHR EC, 28 Aug 2026: risk to land-bordering States Parties "significant", Uganda named first). **Its probabilities are re-introduction probabilities, not epidemic-curve probabilities.** |
| Germany | `spread_summary.json` `active` (record last updated 2026-07-12): **one** medevacuated US humanitarian worker infected in Bunia, treated in a high-level isolation unit at Frankfurt University Hospital; no onward transmission reported | **Excluded** — single imported case, no transmission chain |
| France | `spread_summary.json` **`ended`**: one imported ALIMA intensive-care physician, notified 2026-06-24; `flexible_summary.json` records a mild course in a vaccinated responder with **no secondary cases** | **Excluded** — single imported, recovered case |
| South Sudan, Rwanda, Burundi, CAR | at-risk / preparedness only; **no reported cases** in any in-repo record | **Excluded** |

### 2.2 Horizons

Weekly reporting week-endings for this outbreak are **Sundays** (verified against
AfroWHO situation-report dates **2026-09-06** and **2026-09-13** in
`data/context-summaries/screened_reports.json`). 2026-09-20 is a Sunday but falls
before `forecast_date`, so the four week-endings on/after 2026-09-22 are:

| horizon | `horizon_date` | weekday | DRC `days_from_anchor` (anchor 2026-09-18) | Uganda `days_from_anchor` (anchor 2026-07-28) |
|---|---|---|---|---|
| +1 | 2026-09-27 | Sunday | 9 | 61 |
| +2 | 2026-10-04 | Sunday | 16 | 68 |
| +3 | 2026-10-11 | Sunday | 23 | 75 |
| +4 | 2026-10-18 | Sunday | 30 | 82 |

Each horizon is a **point-in-time snapshot** — the regime at `horizon_date` versus the
anchor trajectory, **not** a cumulative "emerged by +k". Probabilities are therefore
**not** forced monotone in k, and a transient change that reverts nets to `plateau`.

### 2.3 Anchors

| Country | `anchor_date` | Anchor value | Staleness vs `forecast_date` |
|---|---|---|---|
| **DRC** | **2026-09-18** | **7,614 cumulative confirmed cases; 3,676 confirmed deaths** (recoveries 1,798 and suspected in isolation 905 last reported 2026-09-16) | 4 days |
| **Uganda** | **2026-07-28** | **20 cumulative confirmed cases; 2 confirmed deaths** (18 recoveries, 0 current admissions, 0 active contacts, 821/831 contacts completed 21-day follow-up, 3,525 persons tested) | 56 days |

An INSP report for the reporting day **2026-09-19** was screened on 2026-09-22 and its
narrative is in `context_summary.json`; it is **not** in the processed numerical series,
so it is used qualitatively only and the numeric anchor stays at 2026-09-18. INSP's
national cumulative series contains 8 missing days (2026-05-15/16, 06-12, 06-26, 06-28,
07-16, 07-28/29), all before 6 August; every day from 2026-08-06 to the anchor is present
and both cumulative series are strictly monotone (checked).

---

## 3. DR Congo — dynamics read

### 3.1 Weekly incidence (7-day windows ending on the anchor date and back)

| window ending | 2026-07-03 | 07-10 | 07-17 | 07-24 | 07-31 | 08-07 | 08-14 | 08-21 | 08-28 | 09-04 | 09-11 | **09-18** |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| confirmed cases | 325 | 345 | 394 | **808** | 599 | 535 | 634 | 615 | 487 | 577 | 591 | **501** |
| confirmed deaths | 171 | 180 | 221 | **461** | 267 | 295 | 356 | 334 | 256 | 272 | 303 | **239** |
| deaths / cases | 0.53 | 0.52 | 0.56 | 0.57 | 0.45 | 0.55 | 0.56 | 0.54 | 0.53 | 0.47 | 0.51 | **0.48** |

The 2026-07-24 window (808/461) is a **backlog dump**, not a transmission event, and is
excluded from trend fits (it also sits beside the only two consecutive missing days,
07-28/29). Since then the series has oscillated inside a band of **487–634 cases** and
**256–356 deaths** for **eight consecutive weeks** — week-over-week ratios of
0.79, 1.07, 1.11, 0.88, 0.92, 1.14, 0.98, **0.85**. The anchor week is the lowest of
the eight, but is within the band's own spread (log-ratio sd 0.164 over the last 8 weeks).

### 3.2 Growth-rate arithmetic (log-linear fit to weekly incidence, windows ending at the anchor)

| metric | window | r (per day) | weekly growth | doubling / halving | Rt proxy (T=14 d) | Rt (T=15.3 d) |
|---|---|---|---|---|---|---|
| cases | 2 wk | −0.0236 | 0.848 | halving 29 d | 0.72 | 0.70 |
| cases | 3 wk | −0.0101 | 0.932 | halving 69 d | 0.87 | 0.86 |
| cases | 4 wk | +0.0016 | 1.011 | — (flat) | 1.02 | 1.02 |
| cases | 5 wk | −0.0031 | 0.979 | halving 224 d | 0.96 | 0.95 |
| **cases** | **6 wk** | **−0.0046** | **0.968** | **halving 151 d** | **0.94** | **0.93** |
| deaths | 2 wk | −0.0339 | 0.789 | halving 20 d | 0.62 | 0.60 |
| deaths | 3 wk | −0.0092 | 0.937 | halving 75 d | 0.88 | 0.87 |
| deaths | 4 wk | −0.0014 | 0.990 | — (flat) | 0.98 | 0.98 |
| **deaths** | **6 wk** | **−0.0091** | **0.938** | **halving 76 d** | **0.88** | **0.87** |

The 2-week fits (r = −0.024 for cases, −0.034 for deaths) are dominated by the single
anchor week and are **not** the regime; the sign flip between the 3-, 4- and 5-week
windows is the signature of an oscillating plateau, not of a trend.

**Read — cases:** a **high-level plateau with a slow downward drift**, r ≈ −0.005/day,
Rt ≈ 0.94, halving time ~150 days. Not accelerating, not clearly declining.
**Read — deaths:** the same regime one step behind, r ≈ −0.009/day, Rt ≈ 0.88; the
death-to-case ratio has been stable at 0.47–0.56 for eight weeks, so deaths are tracking
cases rather than moving independently.

### 3.3 The two-component decomposition — the single most important structural fact

WHO's situation interpretation for **13 September 2026** (`context_summary.json`,
risk_assessment / DRC) gives, for 24 Aug–13 Sep versus the preceding 21 days:
**national cases −6.1%, national deaths −14.7%, Ituri −25.0% cases / −29.9% deaths,
Haut-Uele −16.7% cases, while "North Kivu intensifies rapidly" and Tshopo shows renewed
activity.** INSP's key messages for 17/18/19 September put Ituri at **56.1% / 63.0% /
65.5%** of the day's new confirmed cases → share of new cases **s ≈ 0.62**.

Solving the two-component identity `s·ρ_Ituri + (1−s)·ρ_rest = ρ_national` on 21-day ratios:

```
r_Ituri = ln(0.750)/21                                   = −0.01370 /day   (halving 51 d)
ρ_rest  = (0.939 − 0.62 × 0.750) / 0.38   = 1.247
r_rest  = ln(1.247)/21                                   = +0.01053 /day   (doubling 66 d)
national = 0.62 × (−0.01370) + 0.38 × (+0.01053)         = −0.00449 /day
```

That **−0.00449/day reproduces the independently fitted 6-week national rate of
−0.00460/day** to within 2%. Two completely different data paths — a WHO narrative
comparison and a log-linear fit to the INSP daily cumulative series — agree. This is the
mechanism Mizumoto et al. documented in the same geography in 2019 (national Rt 1.03
masking health-zone Rt 0.35–1.11): **the national plateau is not a plateau anywhere; it
is a declining Ituri almost exactly cancelling a growing North-Kivu-led remainder.**

Projecting both components forward at their current rates (no drift, no noise):

| days from anchor | 9 (+1) | 16 (+2) | 23 (+3) | 30 (+4) | 42 | 56 |
|---|---|---|---|---|---|---|
| national level vs now | 0.966 | 0.948 | 0.937 | **0.932** | 0.940 | 0.973 |
| implied weekly cases | 536 | 526 | 520 | **517** | 522 | 540 |
| national r (/day) | −0.0032 | −0.0022 | −0.0012 | **−0.0002** | +0.0015 | +0.0034 |
| Ituri share of new cases | 56.7% | 52.5% | 48.3% | **44.1%** | 37.1% | 29.6% |

Two decision-relevant consequences:

1. **Rest-of-country overtakes Ituri at t = 20.2 d → 2026-10-08**, i.e. between +2 and +3.
2. **The national curve bottoms at t = 31.1 d → 2026-10-19**, essentially the **+4 horizon
   date**, at **0.93 × the current level** — it never falls more than ~7% inside the
   window, and it turns upward afterwards.

So the central structural projection is: *the plateau holds through all four horizons,
drifting down by <10%, flattening to r ≈ 0 by mid-October, with the composition inverting
from Ituri-dominated to North-Kivu-dominated.* This caps `peak_decline`, makes `plateau`
the leading single change class at short horizons, and loads `reacceleration` toward
+3/+4 and beyond.

### 3.4 Confounders — is the anchor week's 15% drop real?

**Probably not, or not mostly.** Four independent in-repo indicators say the last week's
fall in *confirmed* cases is substantially a confirmation-throughput artefact:

1. **Suspected cases in isolation rose while confirmed cases fell.** National mean
   suspected-in-isolation: **628.6** (1–14 Aug) → **793.9** (15–28 Aug) → **802.5**
   (29 Aug–11 Sep) → **919.5** (12–18 Sep). The anchor fortnight is **+14.6%** on the
   preceding fortnight *while confirmed cases fell 15.2% (591 → 501)*. A real transmission
   decline empties the isolation pipeline; it does not fill it.
2. **Laboratory throughput collapsed in the epicentre while positivity rose.** Ituri
   samples analysed: **347 (1 Sep) → 211 (13 Sep) → 151 (19 Sep)**; Ituri positivity
   **11.2% → 20.9% → 25.2%**. Holding throughput at the 13 Sep level would have produced
   **211 × 25.2% ≈ 53** Ituri positives on 19 Sep against the **38** observed — **×1.40**.
   Haut-Uele positivity likewise rose (15.3% → 22.2% → 26.3%) and North Kivu's from 7.3%
   to 12.1%. Falling tests with rising positivity is the classic under-ascertainment
   signature, and the same caution appears in-repo (`flexible_summary.json`: reported
   laboratory indicators "are strongly shaped by testing volume and backlog").
3. **The alert stream is unstable.** INSP alerts **2,819 (17 Sep) → 1,852 (18 Sep) →
   2,399 (19 Sep)**, with validated suspected cases **1,329 → 360 → 427** — Ituri's
   validated suspects moved 1,058 → 232 in a single day. INSP's own summary: "the alert
   series cannot be read as a stable measure of detection effort."
4. **Reporting completeness fell inside the anchor week.** National contact follow-up
   **89.3% (14 Sep) → 87.4 → 87.6 → 87.2 → 87.8 → 79.9% (19 Sep)**, INSP explicitly
   attributing the 19 Sep retreat "to a fall in reporting completeness in several health
   zones"; the denominator itself swung 35,158 → 29,873 → 32,958 within five days.
   Ituri's community-engagement pillar reported from only 8–13 of its 28 health zones
   (29–46%) on 17–19 Sep; South Kivu sent no alert data at all on 18 Sep; Sud Ubangi sent
   none on 14, 16 and 19 Sep.

**Artefacts that could manufacture the opposite (an apparent re-acceleration):** declared
laboratory capacity is **>4,700 samples/day across 26 active laboratories** (WHO, 13 Sep)
against roughly **292 samples actually analysed nationally on 19 Sep** (Ituri 151 +
North Kivu 116 + Haut-Uele 19 + Tshopo 4 + Bas-Uele 2). Any unwind of the confirmation
backlog, or a step change in the alert-to-sample pipeline, would lift reported confirmed
cases sharply **with no change in transmission** — exactly as the 2026-07-24 week did.
Bas-Uele logged 84–100 alerts a day on 17–19 Sep and referred **none** of them.

**Net effect on the forecast:** the apparent turn at the anchor is discounted. Mass is
moved out of `peak_decline` at +1/+2 and into `plateau` (the backlog-unwind scenario
returns the reported curve to ~530–600/week, which classifies as `plateau`, not
`reacceleration`), with a smaller allocation to `reacceleration`.

### 3.5 Balance of forces

**Toward `reacceleration`**
- North Kivu growing at r ≈ +0.011/day and **overtaking Ituri around 2026-10-08** (§3.3);
  provincial Rt 1.23 (0.87–1.72) and Haut-Uele 1.79 (1.24–2.67) in the in-repo hierarchical
  Bayesian preprint.
- **North Kivu treatment capacity is saturated**: 19 Sep — 376 patients, only 218 in
  standardized structures whose 228 beds are **95.6%** occupied, **42.0% of patients cared
  for outside standards**, **no bed available at Butembo or Katwa**; INSP's key messages
  repeat a call for a rapid increase in reception capacity. Ituri by contrast runs
  **439/1,015 beds (43.3%)**.
- **Response protection is failing in North Kivu**: security pillar with no permanent
  vehicle, unpaid agents, unpaid police guarding health facilities, **no security support
  at four Butembo-axis points of control**, threats against PoE providers and IPC actors
  (17–19 Sep); refusals of contact listing and decontamination at Butembo and Biena.
- **Continued geographic expansion**: 62 affected health zones at 13 Sep; since then
  **Dungu** (Haut-Uele, first case 18 Sep, bordering **South Sudan** — INSP has added
  cross-border surveillance with South Sudan to its key messages), Nyankunde, Kabondo and
  a reactivated Mabalako; **Sud Ubangi** became the 7th affected province on 10 Sep via a
  case who travelled South Kivu → Ituri → Tshopo by river transport.
- **Movement is intense and uncontrolled**: 252,583 (13 Sep) → **291,557 (17 Sep)** →
  281,145 (18 Sep) → 265,594 (19 Sep) travellers through monitored crossings; bodies
  repeatedly intercepted moving between zones and provinces; Avakubi (Ituri) still
  non-functional for insecurity; a body forcibly recovered by the family before swabbing
  at PK10 (Isiro) on 17 Sep (0% of Haut-Uele's intercepted bodies swabbed that day).
- **September school reopening** introduction pressure ≈ 11 infected school-age children
  nationally, ranked highest in Bunia, Rwampara, Nizi, **Katwa** and Nia-Nia.
- **No efficacious vaccine.** SAGE (19 Aug 2026) concluded evidence is insufficient for
  programmatic ERVEBO use against BDBV; the 70,000 allocated doses go to a Phase 3 trial
  (20k), the BRAVO effectiveness study (20k) and off-label frontline-worker use (30k) —
  frontline coverage in Tshopo is **30.6% (3,576/11,703)**, with 424 thawed doses expiring
  24 Sep. PARTNERS (MBP134/remdesivir) and EBO-PEP (obeldesivir) report **no interim
  efficacy**. BDBV-specific candidates (Oxford ChAdOx1, Moderna mRNA-1469) are Phase 1.
  **Nothing pharmaceutical will bend this curve inside four weeks.**
- Official position that reported transmission understates the truth by a factor of **3–4**
  (`other_findings_summary.json`) — a large unobserved reservoir.
- Wetter-than-normal Oct–Dec outlook for the Great Lakes side of the outbreak region.

**Toward `peak_decline`**
- **Ituri — still 62–77% of the caseload — is genuinely declining**: −25.0% cases and
  −29.9% deaths over 21 days, r = −0.0137/day, halving 51 days; provincial Rt 0.91
  (0.68–1.24). Ring-opening rates 70.7%/61.3%/62.0% on 17–19 Sep on a **shrinking
  denominator** (41 → 44 → 37 expected rings), and Ituri contact follow-up reached
  **94.0%** on 18 Sep.
- **Contact tracing has been transformed**: from ~7–20% of contacts seen daily in May to
  **87–88% nationally** through mid-September (79.9% on 19 Sep for reporting reasons).
- **Diagnostic decentralisation**: 2 laboratories at onset → 19 (9 Aug) → **26 active
  laboratories** (13 Sep), including a Ugandan mobile laboratory activated in Butembo.
- **Zones going quiet**: 13 of 62 affected health zones reported no confirmed case in the
  21 days to 13 Sep; INSP counts seven zones at ~42 days (Adja, Kambala, Mahagi, Goma,
  Miti-Murhesa, Lubunga, Wanie-Rukula).
- Two independent in-repo analyses find deceleration: doubling time lengthening
  8.9 → 19.5 → 25.1 d, and cumulative counts running **below** the exponential fit after
  16 Aug 2026.
- Conflict fatalities in Ituri and North Kivu were **lower in August 2026** than in
  August 2025 and than the April–May 2026 peak.

**Why `continued_trend` still dominates.** Eight consecutive weeks inside a 487–634 band;
the structural projection never leaves ±8% of the current level inside the horizon; and
the 21-day operational-horizon finding from this outbreak's own rolling-origin evaluation
means a 30-day-ahead regime call is at the edge of what the data support. Castro et al.
(PNAS 2020) is the formal statement of the same caution: a slowdown observed during a
plateau permits inference of neither the position of the maximum nor whether control will
hold — which is why no `peak_decline` probability here exceeds 0.13.

### 3.6 Operational regime definitions at this anchor

Anchor regime: **high-level plateau with a slow downward drift**, r₀ = **−0.0045/day**
(weekly ratio 0.969; Rt ≈ 0.94). Smoothed anchor levels (geometric mean of the last three
weekly windows): **B₀ = 555 cases/week** and **270 deaths/week**.

Classification is on the 2-week-smoothed reported weekly series at the horizon endpoint,
using `m` = mean growth rate from anchor to horizon (the **net** change) and `g` = growth
rate over the 2 weeks ending at the horizon (the **state** at the endpoint). Bands are
asymmetric about r₀ so that a path simply continuing the anchor regime always lands in
`continued_trend`:

| regime | rule | meaning here |
|---|---|---|
| `reacceleration` | m ≥ +0.004 **and** g ≥ +0.004 **and** level ≥ 1.10·B₀ | plateau breaks **upward** — North Kivu's growth outruns Ituri's decline (≥ ~610/wk and rising) |
| `peak_decline` | m ≤ −0.013 **and** g ≤ −0.013 **and** level ≤ 0.85·B₀ | plateau breaks **downward** into a clear sustained decline (halving ≤ 53 d) |
| `plateau` | m ≥ −0.0015 **and** \|g\| ≤ 0.004 **and** level ≥ 0.92·B₀ | the slow decline has **demonstrably stopped**; incidence is level at ~the current height (this is also where a confirmation-backlog unwind lands) |
| `continued_trend` | otherwise | the current slow-decline plateau persists |

`plateau` and `continued_trend` are **neighbours** here because the anchor is already
near-flat; the boundary is a matter of where "the drift stopped" is drawn.
`any_substantial_change` is invariant to that choice and is the number to read if a single
"the curve will not keep doing what it is doing" figure is wanted.

### 3.7 Simulation and the judgement adjustments applied

`…_sim.py`, 200,000 paths, seed 20260922. Two components (Ituri / rest) seeded at
s = 0.62 ± 0.05 with r_Ituri = −0.0137 ± 0.0055 and r_rest = +0.0105 ± 0.0075; a weekly
random walk on each component's growth rate (sd 0.0055/day) with a response-trajectory
drift (Ituri −0.0008/day/week; rest a 45/55 mixture of North Kivu control at
−0.0042/day/week versus continued amplification at +0.0012/day/week); observation noise
from this series' own last nine weekly windows (log sd **0.121** cases, **0.163** deaths);
a sticky three-state reporting/ascertainment regime (7% entry to a +20% level shift, 9% to
−18%, 62% persistence); and a 1.4-week reported-death lag with a death-to-case ratio of
0.487 ± 6%.

| | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| **sim, cases** `any` | 0.35 | 0.42 | 0.37 | 0.32 |
| **sim, cases** (plat / peak / reacc) | .31/.00/.03 | .27/.05/.10 | .18/.06/.12 | .12/.07/.13 |
| **sim, deaths** `any` | 0.25 | 0.39 | 0.33 | 0.25 |
| **filed, cases** `any` | **0.34** | **0.38** | **0.40** | **0.42** |
| **filed, deaths** `any` | **0.22** | **0.29** | **0.34** | **0.38** |

Sensitivity envelope (8 variants: North Kivu control 0.25/0.65, growth-rate volatility
0.0085, Ituri share 0.77, artifact frequency up/off, flat national 21-day ratio, faster
decline 0.88/0.70) moves `cases any` between **0.29 and 0.47**, `reacceleration` at +4
between **0.07 and 0.21**, and `peak_decline` at +4 between **0.04 and 0.13** — i.e. the
filed numbers sit inside the envelope everywhere.

**Three deliberate departures from the raw simulation, and why:**
1. **`any_substantial_change` is made gently increasing in k for cases (0.34 → 0.42)**
   where the simulation peaks at +2 and falls back. The simulation's fall at +3/+4 is an
   artefact of the broad `continued_trend` band absorbing the central path at long lead;
   epidemiologically, more time means more chance the Ituri/North-Kivu divergence resolves
   in one direction, and the structural projection puts both the composition crossover
   (8 Oct) and the national trough (19 Oct) inside +3/+4.
2. **`peak_decline` at +1 is raised from 0.002 to 0.02** — the simulation makes a clear
   sustained decline nearly impossible at 9 days by construction; 0.02 is an honest floor,
   not a zero.
3. **The death series' simulated `reacceleration` (0.10–0.16) is cut.** It is noise-driven
   — the death series is lagged 1.4 weeks and 35% noisier, so spurious upticks are common
   — and it violated the required ordering. Death probabilities are instead derived by
   evaluating the case probabilities at a lead shortened by the ~10-day onset-to-death lag
   (Nash et al.) and then capped at the case value, which is the substantive reason the
   constraint exists.

### 3.8 Filed probabilities — DRC

| metric | horizon | continued_trend | any_change | plateau | peak_decline | reacceleration |
|---|---|---|---|---|---|---|
| cases | +1 (2026-09-27) | 0.66 | **0.34** | 0.25 | 0.02 | 0.07 |
| cases | +2 (2026-10-04) | 0.62 | **0.38** | 0.22 | 0.05 | 0.11 |
| cases | +3 (2026-10-11) | 0.60 | **0.40** | 0.17 | 0.09 | 0.14 |
| cases | +4 (2026-10-18) | 0.58 | **0.42** | 0.14 | 0.12 | 0.16 |
| deaths | +1 | 0.78 | **0.22** | 0.17 | 0.01 | 0.04 |
| deaths | +2 | 0.71 | **0.29** | 0.19 | 0.03 | 0.07 |
| deaths | +3 | 0.66 | **0.34** | 0.16 | 0.07 | 0.11 |
| deaths | +4 | 0.62 | **0.38** | 0.13 | 0.11 | 0.14 |

`plateau` falls across horizons (a stall is easiest to identify while the curve is still
near the anchor level, and the backlog-unwind scenario resolves within 1–2 weeks) while
`peak_decline` and `reacceleration` rise — the composition of the change shifts from
"the dip was noise and the shelf firms" to "the shelf breaks, in one direction or the
other". Deaths lag cases by roughly 1–1.5 weeks throughout, so each death probability is
approximately the case probability one lead-step earlier, and is capped at the case value
at the same horizon.

### 3.9 Revision against the 2026-09-15 round

Last week filed `cases any` = 0.48 / 0.60 / 0.70 / 0.77 with `reacceleration`
0.21 / 0.29 / 0.35 / 0.39, on the reading that "the Ituri→North Kivu handover is
essentially complete" and that North Kivu had reached 44.7% of the national week against
Ituri's 48.6%. **That did not hold.** INSP's own province shares for 17/18/19 September
put Ituri back at **56.1% / 63.0% / 65.5%** of the day's new cases, and the week ending
2026-09-18 printed **501** — at or below the bottom of last week's stated decision band
("below ~500 → the September rise was the North Kivu laboratory unwind"). The death
"turn up" flagged last week (rolling-7 deaths 264 → 300) also reversed: the anchor week is
**239**. This round therefore revises `reacceleration` down by about 0.23 at +4 and
`any_substantial_change` down by about 0.35, and relocates most of the remaining change
mass from `reacceleration` to `plateau`. The structural North-Kivu-overtakes-Ituri
mechanism is retained — it is simply slower than last week's matched-block rates implied
(crossover now 2026-10-08 rather than already complete).

---

## 4. Uganda

### 4.1 Anchor and state

Anchor **2026-07-28**: cumulative **20 confirmed cases, 2 confirmed deaths**, 18 recoveries,
**0 current admissions**, **0 active contacts under follow-up**, 821 of 831 listed contacts
having completed 21-day follow-up, 3,525 persons tested. The daily case file records its
last non-zero day on **2026-06-21** (one case — a truck driver on the DRC–Uganda
international route who developed symptoms on 15 June, entered Uganda on 19 June and was
isolated on 20 June). All 20 cases were in the Kampala Metropolitan Area (Kampala +
one Wakiso case); 15 imported, 5 local; five were health workers.

**Growth read: none — the series is flat at zero for 13.3 weeks (2026-06-21 → 2026-09-22).**
Uganda's MoH declared the outbreak over on **28 July 2026**; WHO's 42-day post-declaration
monitoring closed around **8 September 2026**. The dashboard itself has not been refreshed
for 56 days, so the anchor is stale as a *snapshot* but not as a *state*: WHO's external
situation report of 6 September still carries Uganda as `ended` with unchanged totals.

For a quiescent chain the only salient regime change is **`reacceleration` = a new
laboratory-confirmed BDBV case in Uganda opening an active transmission episode**.
`plateau` and `peak_decline` are close to undefined from a zero baseline; they are given
0.01 each rather than 0.00 to cover retrospective reclassification, a dashboard refresh
that revises historical totals, or a probable-case reallocation.

### 4.2 Re-introduction hazard

**Pressure is real and has shifted geographically.** The static Uganda–DRC point-of-entry
volumes in the mobility mirror (`cross_border__poe_passengers__static.csv`, retrieved
2026-05-18) are, in mean daily passengers entering Uganda: **Kamango/Busunga 1,308**,
**Mutwanga/Mpondwe 1,047**, Mahagi/Goli 593, Aru/Vurra 566, Ariwara/Odramacaku 448,
Boga/Ntoroko Main 264, Binza/Busanza 131. Cross-referencing against `spread_summary.json`:

| DRC health zone behind the crossing | crossing | daily passengers | status | last confirmed case |
|---|---|---|---|---|
| **Mutwanga** | **Mpondwe** | **1,047** | **active** | **2026-09-17** |
| Aru | Vurra | 566 | active | 2026-08-28 |
| Boga | Ntoroko Main | 264 | active | 2026-08-24 |
| Ariwara | Odramacaku | 448 | silent | 2026-08-17 |
| Mahagi | Goli | 593 | ended | 2026-07-27 |

The Ituri border zones that seeded the May–June Ugandan cases (Mahagi, Ariwara) have gone
quiet, but **Mutwanga — the second-busiest crossing — became an affected zone on
2026-08-21 and was still notifying on 2026-09-17**, as part of the intensifying
Beni–Butembo–Katwa–Mutwanga corridor. Net importation pressure is roughly unchanged to
mildly higher than over the past quarter, with the corridor moved from West Nile/Arua to
Kasese/Bundibugyo.

**Counter-pressure.** Zero detected importations in **13.3 weeks** despite DRC running at
~500 reported confirmed cases/week throughout. Uganda closed official DRC crossings on
27 May 2026 and screens at 31 of 37 targeted points of entry; all 831 listed contacts
completed follow-up with no case arising from them. The 2025 Ugandan SUDV analogue
(*Int J Infect Dis*, 27 Aug 2026) recorded Rt 1.1, 14 cases, and **no secondary
transmission among the ten cases who were known contacts** — evidence that Ugandan
contact-based control terminates filovirus chains quickly.

**Hazard estimate.** WHO's stochastic SEIRD model (*Lancet Infect Dis*, 25 Jun 2026) put
Uganda importation at **94.2% over 12 weeks** — 0.211/week, under which 13 consecutive
case-free weeks would have probability 0.789¹³ = **0.046**. That model was calibrated
during the June growth phase and is rejected as an operative rate. A Jeffreys estimate on
0 events in 13.3 weeks gives **≈0.036/week**; ~**0.03/week** is used, with a detected chain
persisting for several weeks once opened (hence a probability that rises and then
flattens rather than accumulating linearly).

### 4.3 Filed probabilities — Uganda

| metric | horizon | continued_trend | any_change | plateau | peak_decline | reacceleration |
|---|---|---|---|---|---|---|
| cases | +1 (2026-09-27) | 0.95 | **0.05** | 0.01 | 0.01 | 0.03 |
| cases | +2 | 0.93 | **0.07** | 0.01 | 0.01 | 0.05 |
| cases | +3 | 0.92 | **0.08** | 0.01 | 0.01 | 0.06 |
| cases | +4 (2026-10-18) | 0.91 | **0.09** | 0.01 | 0.01 | 0.07 |
| deaths | +1 | 0.97 | **0.03** | 0.01 | 0.01 | 0.01 |
| deaths | +2 | 0.96 | **0.04** | 0.01 | 0.01 | 0.02 |
| deaths | +3 | 0.95 | **0.05** | 0.01 | 0.01 | 0.03 |
| deaths | +4 | 0.94 | **0.06** | 0.01 | 0.01 | 0.04 |

Deaths trail cases because a new Ugandan death requires an importation **plus** a fatal
course: BDBV incubation ≈ 6.3 d and onset-to-death ≈ 9.3 d, so an importation in week +1
would not plausibly register a death before +3.

---

## 5. Leading indicators to watch (they will decide the next round)

1. **Suspected cases in isolation vs confirmed cases.** If the ~920 in isolation converts
   into confirmations, the anchor dip was a backlog and `plateau`/`reacceleration` firm up.
   If isolation falls *with* confirmations, the decline is real and `peak_decline` rises.
2. **Ituri samples analysed per day and Ituri positivity.** Recovery of throughput toward
   250–350/day with positivity falling back below ~15% would be the first artefact-resistant
   evidence of a genuine Ituri decline. Positivity holding ≥25% on ~150 samples means the
   epicentre is simply not being tested.
3. **North Kivu's share of new confirmed cases.** The structural model puts the crossover
   at **2026-10-08**. If North Kivu exceeds Ituri earlier, `reacceleration` is materially
   under-priced.
4. **North Kivu standardized-bed occupancy and the share cared for outside standards**
   (95.6% / 42.0% on 19 Sep). Relief here is the single most plausible route to a real
   national decline; further saturation is the most plausible route to re-acceleration.
5. **Weekly confirmed cases at 2026-09-27.** Above ~620 → `reacceleration` becomes live;
   530–600 → `plateau`/`continued_trend`; below ~470 with recovered laboratory throughput →
   `peak_decline` moves up sharply.
6. **New provinces / zones.** Dungu (South Sudan border) and Sud Ubangi (Congo River
   corridor) are the two open fronts; INSP has repeated a Fluvial-Corridor preparedness
   call daily since 11 September.
7. **Any laboratory-confirmed case in Uganda** — Kasese/Bundibugyo districts opposite
   Mutwanga are now the highest-exposure corridor, not West Nile.

## 6. Key uncertainties

- **The anchor week may be wrong in level.** If 501 is 15–40% low for confirmation-throughput
  reasons (§3.4), the true current level is 550–700/week and the whole classification shifts
  toward `plateau`/`reacceleration`. This is the largest single uncertainty.
- **The 0.62 Ituri share is a three-day average of a daily indicator** that moved 56.1% →
  63.0% → 65.5%; the sensitivity run at 0.77 (WHO's *cumulative* share) moves `reacceleration`
  at +4 from 0.13 to 0.14 — small, but the share also drives the crossover date.
- **Haut-Uele, Tshopo, Bas-Uele and Sud Ubangi are barely observed.** Haut-Uele contact
  follow-up 73.6% and no continuity-of-care data at all on 19 Sep; Bas-Uele referred none of
  84–100 daily alerts; Sud Ubangi's alert indicators are "not available" on most days. A
  hidden cluster in any of these would appear as a step, not a trend.
- **`plateau` versus `continued_trend` is a boundary choice** at a near-flat anchor
  (§3.6); `any_substantial_change` is the robust quantity.
- **Uganda's inclusion is a continuity decision, not an epidemiological one** — the outbreak
  is formally closed there and its filed probabilities are re-introduction hazards.
- **Horizon discipline**: this outbreak's own rolling-origin evaluation supports 21 days as
  the longest routine operational horizon, so the +4 (30-day) figures carry materially more
  model risk than +1 to +3.
- **Mobility inputs are static** (latest window April–June 2026); they inform coupling
  structure and the Uganda corridor ranking, not the current trend.

## 7. Self-check (executed by `…_write_csv.py`)

- `continued_trend + any_substantial_change = 1` at all 16 (country, metric, horizon) cells — **PASS**
- `any_substantial_change = plateau + peak_decline + reacceleration` (±0.01) at all cells — **PASS**
- all probabilities in [0, 1]; none is 0.00 or 1.00 — **PASS**
- death `any_substantial_change` ≤ case `any_substantial_change` at every horizon
  (DRC 0.22≤0.34, 0.29≤0.38, 0.34≤0.40, 0.38≤0.42; Uganda 0.03≤0.05, 0.04≤0.07, 0.05≤0.08, 0.06≤0.09) — **PASS**
- 40 rows per country, 80 total; header exactly
  `forecast_date,anchor_date,days_from_anchor,country,metric,event,horizon,horizon_date,probability` — **PASS**
- no monotonicity imposed across horizons; `plateau` in fact **falls** with k for DRC — **PASS**
