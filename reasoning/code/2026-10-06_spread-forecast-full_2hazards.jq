# Stage 2/6 - hazards: published prior -> Gamma-Poisson posterior -> per-neighbour
# weekly importation hazard. One line; executed inline (see stage 1 header).
#
# Executed as:
#   jq <body> reasoning/code/2026-10-06_spread-forecast-full_frame.json \
#     > reasoning/code/2026-10-06_spread-forecast-full_hazards.json
#
# Judgement parameters set here:
#   $P12 (P1) published 12-week importation probabilities, Chamla D, Belizaire MRD,
#        Co IF, Jinadu K, Mamadu I, Atagbaza AO, Janabi MY, Lancet Infect Dis,
#        2026-06-25, doi:10.1016/S1473-3099(26)00320-8; in-repo at
#        data/web_research/flexible_summary.json.
#   $EV  (P2) importation events realized in (origin, cutoff], from
#        data/spread-summaries/spread_summary.json: Uganda 1 (2026-06-21), all
#        other neighbours 0.
#   $A   (P3) Gamma(shape=0.5, rate=1/lambda0) diffuse Jeffreys-style prior.
#   $M   (P5) front multipliers for the four modelled neighbours.
#   $SS  (P6) CAR and Republic of the Congo as scalings of the South Sudan hazard
#        (the published model did not cover them).
#   $BI  (P7) Tanzania / Angola / Zambia as fractions of the Burundi hazard, so
#        that the WHO Priority-1B > Priority-2 ordering holds by construction.
# Mechanics: lambda0 = -ln(1-P12)/12 ; lambda_post = (shape+events)/(1/lambda0+T)
#            lambda  = lambda_post * trend * multiplier
. as $F | {"Uganda":0.942,"South Sudan":0.693,"Rwanda":0.086,"Burundi":0.020} as $P12 | {"Uganda":1,"South Sudan":0,"Rwanda":0,"Burundi":0} as $EV | 0.5 as $A | {"Uganda":1.05,"South Sudan":1.75,"Rwanda":2.40,"Burundi":2.00} as $M | {"Central African Republic":0.60,"Republic of the Congo":0.42} as $SS | {"Tanzania":0.82,"Angola":0.69,"Zambia":0.55} as $BI | ($P12|to_entries|map({key:.key,value:((0-((1-.value)|log))/12)})|from_entries) as $L0 | ($L0|to_entries|map({key:.key,value:(($A+$EV[.key])/((1/.value)+$F.T_weeks))})|from_entries) as $LP | ($LP["South Sudan"]*$F.trend*$M["South Sudan"]) as $S | ($LP["Burundi"]*$F.trend*$M["Burundi"]) as $B | {lambda0:$L0,lambda_post:$LP,lambda:{"Uganda":($LP["Uganda"]*$F.trend*$M["Uganda"]),"South Sudan":$S,"Central African Republic":($SS["Central African Republic"]*$S),"Republic of the Congo":($SS["Republic of the Congo"]*$S),"Rwanda":($LP["Rwanda"]*$F.trend*$M["Rwanda"]),"Burundi":$B,"Tanzania":($BI["Tanzania"]*$B),"Angola":($BI["Angola"]*$B),"Zambia":($BI["Zambia"]*$B)}} | .lambda_total=([.lambda[]]|add)
