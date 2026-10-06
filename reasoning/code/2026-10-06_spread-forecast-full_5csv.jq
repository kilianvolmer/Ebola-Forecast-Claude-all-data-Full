# Stage 5/6 - probabilities and the output CSV. One line; executed inline.
#
# Executed as:
#   jq -r <body> reasoning/code/2026-10-06_spread-forecast-full_model.json \
#     > forecasts/spread/2026-10-06_full.csv
#
# imported_case      P = 1 - exp(-lambda * D / 7)
# local_transmission P = 1 - exp(-(lambda/7) * q * intFG(D))
#   Poisson thinning: each importation is thinned by q = P(>=1 detected onward
#   generation | importation) and by the probability that the onward case is
#   itself reported by the horizon. P_local <= P_import always, since q <= 1 and
#   intFG(D) <= D.
# ANY_NEIGHBOUR      P = 1 - prod_i (1 - p_i), on the UNROUNDED per-neighbour
#   values, i.e. approximate independence across neighbours (residual
#   correlation after conditioning on the common national-incidence term is
#   positive, so this is a mild upper estimate).
#
# Judgement parameter P8: $QM gives q = 0.43 for South Sudan, CAR and Burundi
# (largest readiness gaps), 0.38 for the Republic of the Congo and Angola, and
# the default 0.28 for Uganda, Rwanda, Tanzania and Zambia. Base rate 3/7 = 0.43
# from Rainisch G, Shankar M, Wellman M, Merlin T, Meltzer MI, Emerg Infect Dis
# 2015;21(8): 3 of 7 Ebola introductions produced onward transmission.
# Judgement parameter P10: f3 rounds to 3 dp and floors at 0.001, which in the
# CSV means "<= 0.1 %". Both steps are monotone, so they preserve the
# non-decreasing, local <= imported and ANY_NEIGHBOUR-bound properties.
def f3:(.*1000|round) as $r|(if $r<1 then 1 else $r end) as $n|if $n>=1000 then "1.000" elif $n>=100 then "0.\($n)" elif $n>=10 then "0.0\($n)" else "0.00\($n)" end; .frame as $F|.hazards.lambda as $LM|.hz.horizons as $H|.hz.intFG as $IG|["Uganda","South Sudan","Central African Republic","Republic of the Congo","Rwanda","Burundi","Tanzania","Angola","Zambia"] as $N|{"South Sudan":0.43,"Central African Republic":0.43,"Burundi":0.43,"Republic of the Congo":0.38,"Angola":0.38} as $QM|[$N[] as $c|($H|to_entries[]) as $e|{c:$c,k:$e.key,v:"imported_case",p:(1-((0-($LM[$c]*$e.value.D/7))|exp))},{c:$c,k:$e.key,v:"local_transmission",p:(1-((0-($LM[$c]/7*($QM[$c]//0.28)*$IG[$e.key]))|exp))}] as $CE|($CE+[["imported_case","local_transmission"][] as $v|range(0;4) as $k|{c:"ANY_NEIGHBOUR",k:$k,v:$v,p:(1-([$CE[]|select(.v==$v and .k==$k)|(1-.p)]|reduce .[] as $x (1;.*$x)))}]) as $AL|(["forecast_date,anchor_date,days_from_anchor,source_countries,neighbour_country,event,horizon,horizon_date,probability"]+[($N+["ANY_NEIGHBOUR"])[] as $c|["imported_case","local_transmission"][] as $v|($H|to_entries[]) as $e|"2026-10-06,\($F.anchor_date),\($e.value.dfa),DRC,\($c),\($v),\($e.value.h),\($e.value.date),\([$AL[]|select(.c==$c and .v==$v and .k==$e.key)][0].p|f3)"])[]
