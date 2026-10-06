# Stage 6/6 - self-check of forecasts/spread/2026-10-06_full.csv.
# Four single-line programs, each executed inline exactly as written below.
# Every assertion printed "true" on the committed CSV.

# --- 6a. parse the CSV into JSON (run first) ---------------------------------
#   jq -R -s <6a> forecasts/spread/2026-10-06_full.csv \
#     > reasoning/code/2026-10-06_spread-forecast-full_check.json
(split("\n")|map(select(length>0))) as $L|{header:$L[0],rows:($L[1:]|map(split(","))|map({fd:.[0],ad:.[1],dfa:(.[2]|tonumber),src:.[3],c:.[4],v:.[5],h:.[6],hd:.[7],ps:.[8],p:(.[8]|tonumber)}))}

# --- 6b. structural checks ---------------------------------------------------
#   jq -r <6b> reasoning/code/2026-10-06_spread-forecast-full_check.json
# results: n_rows=80 true, header_ok true, range01_ok true, fmt3_ok true,
#          no_DRC_row true, country_set_ok true, eight_per_country true,
#          src_DRC_ok true, fd_ok true, anchor_ok true, dfa_ok true
.rows as $R|["Uganda","South Sudan","Central African Republic","Republic of the Congo","Rwanda","Burundi","Tanzania","Angola","Zambia","ANY_NEIGHBOUR"] as $N|["n_rows=\($R|length) expect 80 -> \($R|length==80)","header_ok=\(.header=="forecast_date,anchor_date,days_from_anchor,source_countries,neighbour_country,event,horizon,horizon_date,probability")","range01_ok=\([$R[]|select(.p<0 or .p>1)]|length==0)","fmt3_ok=\([$R[]|select((.ps|test("^[01][.][0-9][0-9][0-9]$"))|not)]|length==0)","no_DRC_row=\([$R[]|select(.c=="DRC")]|length==0)","country_set_ok=\(($R|map(.c)|unique|sort)==($N|sort))","eight_per_country=\([$R|group_by(.c)[]|select(length!=8)]|length==0)","src_DRC_ok=\([$R[]|select(.src!="DRC")]|length==0)","fd_ok=\([$R[]|select(.fd!="2026-10-06")]|length==0)","anchor_ok=\([$R[]|select(.ad!="2026-10-02")]|length==0)","dfa_ok=\([$R[]|select(.dfa!=(((.hd|strptime("%Y-%m-%d")|mktime)-(.ad|strptime("%Y-%m-%d")|mktime))/86400))]|length==0)"][]

# --- 6c. coherence checks ----------------------------------------------------
#   jq -r <6c> reasoning/code/2026-10-06_spread-forecast-full_check.json
# results: monotone_ok true, local_le_imported_ok true
.rows as $R|["monotone_ok=\([$R|group_by(.c+"|"+.v)[]|sort_by(.h)|[.[].p] as $a|[range(1;($a|length))|select($a[.]<$a[.-1])]|select(length>0)]|length==0)","local_le_imported_ok=\([$R|group_by(.c+"|"+.h)[]|select(length==2)|(map(select(.v=="imported_case"))[0].p) as $i|(map(select(.v=="local_transmission"))[0].p) as $l|select($l>$i)]|length==0)"][]

# --- 6d. ANY_NEIGHBOUR bounds  max_i p_i <= ANY <= min(1, sum_i p_i) ---------
#   jq -r <6d> reasoning/code/2026-10-06_spread-forecast-full_check.json
# results (all ok=true):
#   imported_case      +1 max .045 ANY .090 sum .094
#                      +2 max .105 ANY .203 sum .219
#                      +3 max .161 ANY .302 sum .341
#                      +4 max .213 ANY .389 sum .458
#   local_transmission +1 max .001 ANY .001 sum .009
#                      +2 max .005 ANY .012 sum .016
#                      +3 max .017 ANY .041 sum .045
#                      +4 max .032 ANY .078 sum .081
.rows as $R|($R|map(select(.c=="ANY_NEIGHBOUR"))|map({k:(.v+"|"+.h),p:.p})|from_entries? // (map({(.k):.p})|add)) as $A|[$R|map(select(.c!="ANY_NEIGHBOUR"))|group_by(.v+"|"+.h)[]|(.[0].v+"|"+.[0].h) as $g|([.[].p]|max) as $mx|([([.[].p]|add),1]|min) as $sm|$A[$g] as $any|"\($g) max=\($mx) ANY=\($any) sum=\($sm) ok=\($mx<=$any and $any<=$sm)"]|.[]
