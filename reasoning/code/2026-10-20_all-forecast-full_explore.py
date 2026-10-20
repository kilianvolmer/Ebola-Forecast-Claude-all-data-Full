import csv, datetime as dt, math
P="/home/user/Ebola-Forecast-Claude-all-data-Full/data/processed/DRC_numerical_data_daily.csv"
rows=list(csv.DictReader(open(P)))
def f(v):
    try: return int(v)
    except: return None
dates=[dt.date.fromisoformat(r["date"]) for r in rows]
cases={dt.date.fromisoformat(r["date"]):f(r["national_cumulative_confirmed_cases"]) for r in rows}
deaths={dt.date.fromisoformat(r["date"]):f(r["national_cumulative_confirmed_deaths"]) for r in rows}
rec={dt.date.fromisoformat(r["date"]):f(r["national_cumulative_recovered_cases"]) for r in rows}
iso={dt.date.fromisoformat(r["date"]):f(r["national_suspected_cases_in_isolation"]) for r in rows}
print("first,last:",dates[0],dates[-1],"n rows",len(rows))
# missing dates
allv=[d for d in dates]
gaps=[]
d=dates[0]
while d<=dates[-1]:
    if d not in cases: gaps.append(d)
    d+=dt.timedelta(1)
print("absent rows:",gaps)
print("rows present but null cases:",[d.isoformat() for d in dates if cases[d] is None])
print()
print("date dow cum_cases d_cases cum_deaths d_deaths iso")
prev=None
for d in dates:
    if d< dt.date(2026,8,20): continue
    dc = (cases[d]-cases[prev]) if (prev and cases[d] is not None and cases[prev] is not None) else None
    dd = (deaths[d]-deaths[prev]) if (prev and deaths[d] is not None and deaths[prev] is not None) else None
    gap = (d-prev).days if prev else None
    print(d, d.strftime("%a"), cases[d], dc, "(gap %s)"%gap, deaths[d], dd, iso[d])
    if cases[d] is not None: prev=d
