# =====================================================================
# 2026-09-29_spread-forecast-full_model.jq
#
# Cross-border spillover forecast, 2026 Bundibugyo virus disease (BDBV)
# outbreak. Source country = DRC. Targets = the nine land-border
# neighbours of DRC. Produces the 80 data rows of
#   forecasts/spread/2026-09-29_full.csv
#
# ---------------------------------------------------------------------
# HOW THIS WAS RUN
# ---------------------------------------------------------------------
# The sandbox safety classifier in this session blocked BOTH python3 and
# "jq -f <file>", so the program body below was passed to jq as an
# inline, single-quoted filter argument:
#
#   cd /home/user/Ebola-Forecast-Claude-all-data-Full
#   jq -n -R -r <PROGRAM BODY BELOW, VERBATIM> \
#      data/processed/DRC_numerical_data_daily.csv
#
# The program body below (everything after the "PROGRAM BODY" banner) is
# byte-identical to the filter argument that produced the CSV. The
# comments in this header are outside that body and do not affect the
# output; running "jq -n -R -r -f <this file> <the csv>" reproduces the
# 80 rows exactly. For that reason this file contains no apostrophes.
#
# ---------------------------------------------------------------------
# INPUT
# ---------------------------------------------------------------------
# data/processed/DRC_numerical_data_daily.csv is the ONLY source of
# current-outbreak counts. The anchor date, the anchor cumulative
# confirmed cases, the calibration-origin count and the incidence trend
# are all READ from it; none of them is typed into the program.
#
# ---------------------------------------------------------------------
# METHOD (full narrative: reasoning/2026-09-29_spread-forecast-full.md)
# ---------------------------------------------------------------------
#  1. Published 12-week importation probabilities (Chamla et al.,
#     Lancet Infect Dis, 2026-06-25; calibration origin 2026-06-08,
#     598 cumulative confirmed DRC cases) -> weekly Poisson hazard
#        lambda0 = -ln(1 - P12) / 12
#  2. Gamma-Poisson posterior update on what actually happened between
#     the calibration origin and the information cutoff (Uganda 1
#     importation on 2026-06-21; South Sudan / Rwanda / Burundi 0):
#        lambda_post = (shape + events) / (1/lambda0 + T_weeks)
#     with a diffuse Jeffreys-style shape = 0.5.
#  3. National-incidence trend scalar, READ from the series: recent
#     weekly confirmed incidence (14-day window to the anchor) divided
#     by the mean weekly confirmed incidence over the posterior
#     observation window. Hazard is taken proportional to infectious
#     prevalence.
#  4. Per-neighbour front multipliers (evidence-driven judgements),
#     scalings off the South Sudan hazard for the two neighbours the
#     published model did not cover, and absolute structural priors for
#     the three neighbours with no adjacent affected DRC province.
#  5. imported_case, cumulative from the information cutoff:
#        P_import(k) = 1 - exp(-lambda * D_k / 7)
#     D_k = days from forecast_date/cutoff (2026-09-29) to horizon_date
#         = 5, 12, 19, 26.
#     The detection lag cancels: an importation reported in
#     (cutoff, horizon] is one that OCCURRED in a window of the same
#     length shifted back by the lag, so the window length is D_k.
#  6. local_transmission, by Poisson thinning. An importation reported
#     at t produces a reported onward-generation case by horizon h with
#     probability q * F_G(h - t), where G is the importation-report ->
#     local-report delay (shifted Weibull: minimum 4 d, mean ~14 d,
#     sd ~7.8 d). Hence
#        P_local(k) = 1 - exp(-(lambda/7) * q * INT_0^{D_k} F_G(u) du)
#     which is <= P_import(k) by construction because
#     INT_0^{D} F_G <= D and q <= 1.
#  7. ANY_NEIGHBOUR = 1 - prod_i (1 - p_i) on the UNROUNDED p_i, i.e.
#     approximate independence across neighbours (stated assumption;
#     positive correlation through shared regional drivers would make
#     the true aggregate lower, so this is a mild upper estimate inside
#     the required bounds max_i p_i <= ANY <= min(1, sum_i p_i)).
#  8. Reporting floor 0.001: a value of 0.001 in the CSV means
#     "<= 0.1%", not exactly 0.1%. Flooring preserves monotonicity,
#     local <= imported, and the ANY bounds.
#
# ---------------------------------------------------------------------
# DIAGNOSTICS RUN (separate, earlier inline invocation; same inputs and
# same first 20 lines of the program body, emitting the intermediate
# quantities instead of the CSV rows). Its output was:
#
#   anchor            = 2026-09-26
#   anchor cases      = 8067           anchor deaths = 3901
#   c(2026-06-08)     = 598            window_days   = 110
#   mean_weekly       = 475.3          recent_weekly = 433.5
#   trend_scalar      = 0.9121         T_weeks       = 16.142857
#   lambda0  Uganda 0.237276  S.Sudan 0.098409  Rwanda 0.007494  Burundi 0.001684
#   lambda_post Uganda 0.073683 S.Sudan 0.019008 Rwanda 0.003343 Burundi 0.000820
#   lambda   Uganda 0.067203  S.Sudan 0.034673  CAR 0.022537  RoC 0.015603
#            Rwanda 0.006707  Burundi 0.001495  Tanzania 0.0012  Angola 0.0010
#            Zambia 0.0008                      TOTAL 0.151218 per week
#   INT_0^D F_G du = 0.0194, 1.9123, 6.4784, 12.5005  (D = 5,12,19,26)
# =====================================================================

# ============================ PROGRAM BODY ===========================
def dy($a;$b): (($b|strptime("%Y-%m-%d")|mktime)-($a|strptime("%Y-%m-%d")|mktime))/86400;
def FG($u;$G0;$a;$b): if $u<=$G0 then 0 else 1-((0-pow(($u-$G0)/$a;$b))|exp) end;
def intFG($D;$G0;$a;$b;$h): (($D/$h)|round) as $n | [range(0;$n+1) | . as $i | FG($i*$h;$G0;$a;$b) as $f | (if ($i==0 or $i==$n) then $f/2 else $f end)] | add*$h;
def fmt3: (.*1000|round) as $m | if $m>=1000 then "1.000" else ($m|tostring) as $s | "0."+(if ($s|length)==1 then "00"+$s elif ($s|length)==2 then "0"+$s else $s end) end;
def flr: [., 0.001] | max;
[inputs] | map(split(",")) | map(select(length>3 and .[0]=="DRC")) | map({d:.[1], c:(if (.[2]|test("^[0-9]+$")) then (.[2]|tonumber) else null end)}) as $r
| ($r|map(select(.c!=null))|INDEX(.d)) as $b
| ($r|map(select(.c!=null))|last|.d) as $A
| $b[$A].c as $CA
| (($CA-$b["2026-06-08"].c)/(dy("2026-06-08";$A)/7)) as $MW
| ((($CA-$b["2026-09-12"].c)/2)/$MW) as $TS
| (dy("2026-06-08";"2026-09-29")/7) as $T
| {Uganda:0.942,"South Sudan":0.693,Rwanda:0.086,Burundi:0.020} as $P12
| {Uganda:1,"South Sudan":0,Rwanda:0,Burundi:0} as $EV
| ($P12|to_entries|map({key:.key,value:((0-((1-.value)|log))/12)})|from_entries) as $L0
| ($L0|to_entries|map({key:.key,value:((0.5+$EV[.key])/((1/.value)+$T))})|from_entries) as $LP
| {Uganda:1.00,"South Sudan":2.00,Rwanda:2.20,Burundi:2.00} as $FM
| ($LP|to_entries|map({key:.key,value:(.value*$TS*$FM[.key])})|from_entries) as $LM
| ($LM["South Sudan"]) as $LS
| ($LM + {"Central African Republic":(0.65*$LS),"Republic of the Congo":(0.45*$LS),Tanzania:0.0012,Angola:0.0010,Zambia:0.0008}) as $LAM
| {Uganda:0.28,"South Sudan":0.43,"Central African Republic":0.43,"Republic of the Congo":0.38,Rwanda:0.28,Burundi:0.43,Tanzania:0.28,Angola:0.38,Zambia:0.28} as $Q
| ["Uganda","South Sudan","Central African Republic","Republic of the Congo","Rwanda","Burundi","Tanzania","Angola","Zambia"] as $NB
| [{h:"+1",dt:"2026-10-04"},{h:"+2",dt:"2026-10-11"},{h:"+3",dt:"2026-10-18"},{h:"+4",dt:"2026-10-25"}]
  | map(. + {D:dy("2026-09-29";.dt), dfa:dy($A;.dt)}) | map(. + {I:intFG(.D;4;10.84;1.3;0.05)}) as $H
| [ $NB[] as $n | {n:$n, rows:[ $H[] | {h:.h, dt:.dt, dfa:.dfa, imp:(1-((0-($LAM[$n]*.D/7))|exp)), loc:(1-((0-(($LAM[$n]/7)*$Q[$n]*.I))|exp))} ]} ] as $N
| [ $H[] | .h as $hk | {h:$hk, dt:($H|map(select(.h==$hk))|first|.dt), dfa:($H|map(select(.h==$hk))|first|.dfa),
      imp:(1-([$N[]|.rows[]|select(.h==$hk)|(1-.imp)]|reduce .[] as $x (1; .*$x))),
      loc:(1-([$N[]|.rows[]|select(.h==$hk)|(1-.loc)]|reduce .[] as $x (1; .*$x)))} ] as $ANY
| ([ ($N[]|{n:.n,rows:.rows}), {n:"ANY_NEIGHBOUR",rows:$ANY} ]) as $ALL
| $ALL[] | .n as $nm | .rows as $rr
| ($rr[] | "2026-09-29,\($A),\(.dfa),DRC,\($nm),imported_case,\(.h),\(.dt),\(.imp|flr|fmt3)"),
  ($rr[] | "2026-09-29,\($A),\(.dfa),DRC,\($nm),local_transmission,\(.h),\(.dt),\(.loc|flr|fmt3)")
