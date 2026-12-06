import json,sys
def yrs(r):
    return sum(r['S'][i]>=r['need'][i] and r['GM5'][i]>=r['need'][i] and r['losing_months'][i]<=2 and r['worst_month'][i]>=-10 for i in range(3))
for f in sys.argv[1:]:
    d=json.load(open(f))
    for k,v in d.items():
        if not isinstance(v,dict) or 'best' not in v: continue
        print(k, v.get('summary',{}).get('passes'), 'best3g:', [(r['cfg']['fam'],r['G'],r['WR'],r['S'],r['GM5'],r['losing_months'],r['worst_month'],yrs(r)) for r in v['best'][:1]])
