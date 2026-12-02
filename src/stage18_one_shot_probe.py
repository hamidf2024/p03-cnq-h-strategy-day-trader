"""Stage 18 probe (2026-12-02): model X, one trade a month built for goal 4 (-10% floor). Training years only;
settings chosen and scored on the same years (upper bound). Run: S13_CUTOFF=2023-12-29 python3 src/stage18_one_shot_probe.py"""
import numpy as np, pandas as pd, json, stage15_lib as B, stage17_three_engine as W, stage16_anchor as A, stage13_peer_fusion as P
b=B.Bench(); dt=A.Data(['CNQ','XLE','USO']); W.STOCKS=['CNQ']
E=W.Engines(b,dt); rk=E.ranks['CNQ']
r5=P.trailing_rank(b.ref5['CNQ'].dropna())
sigs={'calendar':None,'macro20':rk['macro'],'ensemble':rk['ensemble'],'oil':rk['oil'],'macro5':r5}
tp=b.tapes['CNQ']; valid=b.valid['CNQ']; end=tp.days[-62]
days=[d for d in tp.days if d.year in (2021,2022,2023) and valid.get(d,False) and d<=end and d>=pd.Timestamp('2021-03-01')]
avail={2021:10,2022:12,2023:12}
res=[]
for name,sg in sigs.items():
    for q in ([0] if sg is None else [0.5,0.7]):
        months={}
        for d in days:
            m=(d.year,d.month)
            if m in months: continue
            if sg is not None:
                v=sg.get(d,np.nan)
                if np.isnan(v) or v<q: continue
            months[m]=d
        for T in (5.0,5.5,6.0):
            for s in (6.0,7.0,8.0,9.0,9.5):
                for h in (20,40,60):
                    rows=[]
                    for m,d in months.items():
                        e,xd,px,why=b.buy('CNQ',d,len(tp.bars[d][0])-1,T,s,h); rows.append((d.year,d.month,(px/e-1)*100))
                    t=pd.DataFrame(rows,columns=['y','m','r'])
                    G=t.r.mean(); WR=(t.r>0).mean()*100; ok=0; per=[]
                    for y in (2021,2022,2023):
                        ty=t[t.y==y]; need=int(np.ceil(8/12*avail[y])); S=(ty.r>1).sum(); GM=(ty.r>=5).sum(); neg=(ty.r<0).sum(); w=ty.r.min()
                        good=S>=need and GM>=need and neg<=2 and w>=-10; ok+=good; per.append((int(S),int(GM),int(neg),round(w,1)))
                    res.append((ok,round(G,2),round(WR,1),name,q,T,s,h,len(t),per))
res.sort(key=lambda x:(-x[0],-x[1]))
for r in res[:15]: print(r)
print('settings',len(res),'years-passing counts',pd.Series([r[0] for r in res]).value_counts().to_dict())
print('--- trade-off: months traded vs hit rate (T 5.5, stop 9, 60 sessions)')
for r in res:
    if r[5]==5.5 and r[6]==9.0 and r[7]==60: print(r[3], r[4], 'months traded', r[8], 'of 34 | win', r[2], '| G', r[1], '| per year (S, GM, losing, worst)', r[9])
json.dump([list(map(lambda v: v if not hasattr(v,'item') else v.item(), r[:9]))+[r[9]] for r in res], open(''+__import__('os').environ.get('S13_OUT','results/experiments')+'/stage18_one_shot_probe.json','w'), default=float)
