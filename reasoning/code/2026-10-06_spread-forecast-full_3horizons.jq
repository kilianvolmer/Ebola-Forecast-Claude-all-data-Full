# Stage 3/6 - horizons and the onward-generation delay integral. One line.
#
# Executed as:
#   jq <body> reasoning/code/2026-10-06_spread-forecast-full_frame.json \
#     > reasoning/code/2026-10-06_spread-forecast-full_horizons.json
#
# dfa = anchor_date -> horizon_date  (recorded in the CSV as days_from_anchor)
# D   = cutoff      -> horizon_date  (the exposure window, because the event is
#       "reported AFTER the information cutoff and by horizon_date"; the
#       detection lag cancels out of a fixed-length reporting window)
#
# Judgement parameter P9: G, the delay from the REPORT of an importation to the
# REPORT of its first onward-generation case, modelled as a shifted Weibull with
# shift 4 d, scale 10.84, shape 1.3 (mean ~14 d, sd ~7.8 d). intFG is the
# integral of its CDF over [0, D], by composite Simpson with 2000 panels; it is
# what turns a Poisson importation hazard into a local-transmission hazard.
def d2e: strptime("%Y-%m-%d")|mktime; def dd(a;b):(((b|d2e)-(a|d2e))/86400); def FG($u;$s;$c;$k): if $u<=$s then 0 else 1-((0-pow((($u-$s)/$c);$k))|exp) end; def I($D;$s;$c;$k;$n): ($D/$n) as $h|[range(0;$n+1) as $i|(if ($i==0 or $i==$n) then 1 elif ($i%2==1) then 4 else 2 end)*FG(($i*$h);$s;$c;$k)]|(add*$h/3); . as $F|["2026-10-11","2026-10-18","2026-10-25","2026-11-01"] as $HD|4 as $s|10.84 as $c|1.3 as $k|2000 as $n|{horizons:[$HD|to_entries[]|{h:"+\(.key+1)",date:.value,dfa:dd($F.anchor_date;.value),D:dd($F.cutoff;.value)}]}|.intFG=[.horizons[]|I(.D;$s;$c;$k;$n)]
