# Stage 4/6 - merge the three stage outputs into one model object. One line.
#
# Executed as:
#   jq -s <body> reasoning/code/2026-10-06_spread-forecast-full_frame.json \
#                reasoning/code/2026-10-06_spread-forecast-full_hazards.json \
#                reasoning/code/2026-10-06_spread-forecast-full_horizons.json \
#     > reasoning/code/2026-10-06_spread-forecast-full_model.json
{frame:.[0],hazards:.[1],hz:.[2]}
