# =====================================================================
# 2026-09-29_spread-forecast-full_validate.jq
#
# Self-check for forecasts/spread/2026-09-29_full.csv.
#
# RUN AS (inline, for the same sandbox reason as the model file):
#   cd /home/user/Ebola-Forecast-Claude-all-data-Full
#   jq -n -R -r <PROGRAM BODY BELOW, VERBATIM> \
#      forecasts/spread/2026-09-29_full.csv
#
# Checks: exact header; 80 data rows; the nine-neighbour set plus
# ANY_NEIGHBOUR; 8 rows per country; DRC never a neighbour_country;
# source_countries always DRC; forecast_date / anchor_date /
# days_from_anchor / horizon_date consistency; probabilities in [0,1];
# probabilities written with exactly three decimals; non-decreasing
# +1 -> +4 for every neighbour x event; local_transmission <=
# imported_case at every neighbour x horizon; and
# max_i p_i <= ANY <= min(1, sum_i p_i) per event x horizon.
#
# RESULT OF THE RUN THAT ACCOMPANIED THIS FORECAST: every check passed
# (n_rows 80, all *_bad counters 0, all *_violations lists empty, all
# any_bounds ok:true).
# =====================================================================

# ============================ PROGRAM BODY ===========================
[inputs] as $L
| ($L[0]) as $hdr
| ($L[1:] | map(select(length>0)) | map(split(",")) ) as $rows
| ($rows | map({fd:.[0], ad:.[1], dfa:(.[2]|tonumber), sc:.[3], nb:.[4], ev:.[5], h:.[6], hd:.[7], ps:.[8], p:(.[8]|tonumber)})) as $R
| ["Angola","Burundi","Central African Republic","Republic of the Congo","Rwanda","South Sudan","Tanzania","Uganda","Zambia"] as $NB9
| ($R | map(select(.nb!="ANY_NEIGHBOUR")) | map(.nb) | unique) as $seen
| {
  header_ok: ($hdr == "forecast_date,anchor_date,days_from_anchor,source_countries,neighbour_country,event,horizon,horizon_date,probability"),
  n_rows: ($R|length),
  neighbour_set_ok: ($seen == ($NB9|sort)),
  rows_per_country_bad: ($R | group_by(.nb) | map({k:(.[0].nb), n:length}) | map(select(.n != 8))),
  drc_as_neighbour: ($R | map(select(.nb=="DRC")) | length),
  source_bad: ($R | map(select(.sc != "DRC")) | length),
  fd_bad: ($R | map(select(.fd != "2026-09-29")) | length),
  ad_bad: ($R | map(select(.ad != "2026-09-26")) | length),
  dfa_bad: ($R | map(select(({"+1":8,"+2":15,"+3":22,"+4":29}[.h]) != .dfa)) | length),
  hd_bad: ($R | map(select(({"+1":"2026-10-04","+2":"2026-10-11","+3":"2026-10-18","+4":"2026-10-25"}[.h]) != .hd)) | length),
  range_bad: ($R | map(select(.p < 0 or .p > 1)) | length),
  three_dp_bad: ($R | map(select((.ps|test("^[01][.][0-9][0-9][0-9]$")|not))) | length),
  monotone_bad: ($R | group_by([.nb, .ev]) | map({k:([.[0].nb, .[0].ev]), v:([ (sort_by(.h) | .[] | .p) ])}) | map(select((.v[1] < .v[0]) or (.v[2] < .v[1]) or (.v[3] < .v[2])))),
  local_gt_import: ($R | group_by([.nb, .h]) | map({k:([.[0].nb, .[0].h]), imp:(map(select(.ev=="imported_case")) | first | .p), loc:(map(select(.ev=="local_transmission")) | first | .p)}) | map(select(.loc > .imp))),
  any_bounds: ([ ["imported_case","local_transmission"][] as $e | ["+1","+2","+3","+4"][] as $h
      | ($R | map(select(.ev==$e and .h==$h and .nb!="ANY_NEIGHBOUR")) | map(.p)) as $ps
      | ($R | map(select(.ev==$e and .h==$h and .nb=="ANY_NEIGHBOUR")) | first | .p) as $a
      | {e:$e, h:$h, max:($ps|max), any:$a, sum:((($ps|add)*1000|round)/1000), ok:((($ps|max) <= $a) and ($a <= ([1,($ps|add)]|min)))} ])
} | tostring
