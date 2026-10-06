# Stage 1/6 - frame: anchor and national-incidence trend, read from the series.
# This sandbox blocks `jq -f` and multi-line inline programs, so every stage
# below is ONE line and was executed by passing that line inline. Running the
# file with `jq -f` reproduces it exactly (jq ignores the `#` header lines).
#
# Executed as:
#   jq -R -s <body> data/processed/DRC_numerical_data_daily.csv \
#     > reasoning/code/2026-10-06_spread-forecast-full_frame.json
#
# Judgement parameters set here:
#   $C  = information cutoff (pipeline runtime contract)
#   $O  = 2026-06-08, the calibration origin of the published spillover model
#         (Chamla D et al., Lancet Infect Dis 2026-06-25) - the posterior window
#         starts where that model stopped
#   $W  = 14 days, the window whose weekly case rate defines the trend scalar
# Everything else here is mechanical: the anchor is the latest date on or before
# the cutoff carrying a cumulative confirmed-case or confirmed-death value.
#
# Output: {anchor_date, anchor_confirmed, anchor_deaths, cutoff, origin,
#          T_weeks, trend_window_start, recent_weekly, mean_weekly, trend}
def d2e: strptime("%Y-%m-%d")|mktime; def days(a;b):(((b|d2e)-(a|d2e))/86400); def cum($r;$d):[$r[]|select((.[1]<=$d) and ((.[2]//"")!=""))]|sort_by(.[1])|last|.[2]|tonumber; "2026-10-06" as $C|"2026-06-08" as $O|14 as $W|(split("\n")|map(select(length>0))[1:]|map(split(","))) as $R|([$R[]|select((.[1]<=$C) and (((.[2]//"")!="") or ((.[3]//"")!="")))|.[1]]|max) as $A|([$R[]|select(.[1]==$A)][0]) as $a|($a[2]|tonumber) as $AC|((($A|d2e)-($W*86400))|strftime("%Y-%m-%d")) as $S|{anchor_date:$A,anchor_confirmed:$AC,anchor_deaths:($a[3]|tonumber),cutoff:$C,origin:$O,T_weeks:(days($O;$C)/7),trend_window_start:$S,recent_weekly:(($AC-cum($R;$S))/($W/7)),mean_weekly:(($AC-cum($R;$O))/(days($O;$A)/7))}|.trend=(.recent_weekly/.mean_weekly)
