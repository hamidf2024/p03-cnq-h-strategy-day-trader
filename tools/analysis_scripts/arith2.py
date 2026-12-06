import numpy as np
from scipy import stats
exec(open('arith.py').read().split('print("joint pass")')[0].split('print("P(>=8 of 12 GM) by p")')[0])
def ppass(g,f,l,q,N=12):
    tot=0
    for a in range(8,N+1):
        for c in range(0,3):
            b=N-a-c
            if b<0: continue
            tot+=stats.multinomial.pmf([a,b,c,0],N,[g,f,l,q])
    return tot
d=[-2.7,-1.9,-4.2,-5.3]; c=np.cumprod([1+x/100 for x in d]); print("July21 cum", np.round((c-1)*100,2))
# gate frontier: base GM 26/36 in signal months; slide prob per month qs; gate blocks stake2 in fraction fp of normal GM months (they become flat), catches slide with prob tp (slide -> losing not breach)
base_g=26/36; base_l=1/36
print("qs fp tp -> P(pass)")
for qs in [1/36, 0.05]:
  for fp in [0,0.04,0.08,0.15,0.25]:
    row=[]
    for tp in [0,0.5,0.8,1.0]:
        g=base_g*(1-fp); q=qs*(1-tp); l=base_l+qs*tp
        f=1-g-q-l
        row.append(round(ppass(g,f,l,q),3))
    print(round(qs,3),fp,row)
# monthly power GM .72 -> .78
p0,p1=0.72,0.78; n=((1.645*np.sqrt(p0*(1-p0))+0.8416*np.sqrt(p1*(1-p1)))/(p1-p0))**2; print("months to detect GM .72->.78", int(n))
p0,p1=0.56,0.62; n=((1.645*np.sqrt(p0*(1-p0))+0.8416*np.sqrt(p1*(1-p1)))/(p1-p0))**2; print("years one-sample .56 vs .62", int(n))
# Binomial chance a 36-month window contains 0 slides when q=0.03 / 0.05
for q in [0.02,0.03,0.05]: print("P(0 slides in 36|q)",q, round((1-q)**36,3), "P(>=1 slide in 12)", round(1-(1-q)**12,3))
