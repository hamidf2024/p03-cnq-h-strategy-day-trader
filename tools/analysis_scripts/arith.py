import numpy as np
from scipy import stats
from itertools import product
print("P(>=8 of 12 GM) by p")
for p in [0.55,0.6,0.65,0.667,0.7,0.72,0.75,0.78,0.8,0.85,0.9]:
    print(p, round(1-stats.binom.cdf(7,12,p),3))
print("P(no breach in 12) by q")
for q in [0.005,0.01,0.0185,0.02,0.0278,0.03,0.05,0.056,0.08,0.1]:
    print(q, round((1-q)**12,3))
print("zero-breach 95% upper bound")
for n in [12,24,34,36,42,60,100]:
    print(n, round(1-0.05**(1/n),4))
print("1 breach CP upper 95% (one-sided) and Jeffreys")
for n in [34,36,42]:
    cp=stats.beta.ppf(0.95,2,n-1); jf=stats.beta.ppf(0.95,1.5,n-1+0.5)
    print(n, round(cp,4), round(jf,4), "post mean beta(1.5,n-.5)",round(1.5/(n+1),4))
print("months with zero breaches needed to certify P(no breach/yr)>=target at 95%")
for tgt in [0.7,0.8,0.9,0.95]:
    qs=1-tgt**(1/12); n=np.log(0.05)/np.log(1-qs)
    print(tgt, round(qs,4), int(np.ceil(n)))
def ppass(g,f,l,q,N=12):
    # categories: GM (>=5), flat (0..5), losing>-10, breach
    tot=0
    for a in range(8,N+1):
        for c in range(0,3):
            b=N-a-c
            if b<0: continue
            tot+=stats.multinomial.pmf([a,b,c,0],N,[g,f,l,q])
    return tot
print("joint pass")
cases={
 "Z-like 26/8/1/1 of 36":(26/36,8/36,1/36,1/36),
 "Z, breach removed->losing":(26/36,8/36,2/36,0),
 "Z, breach removed, GM-1 (25)":(25/36,9/36,2/36,0),
 "Z, GM+1 (27)":(27/36,7/36,1/36,1/36),
 "Z, GM+1 & no breach":(27/36,7/36,2/36,0),
 "ceiling sig 28/36 all GM no breach":(28/36,6/36,2/36,0),
 "GM .80 q .01":(0.80,0.15,0.04,0.01),
 "GM .85 q 0":(0.85,0.11,0.04,0.0),
 "BJ-like GM 9/36 no breach":(9/36,25/36,2/36,0),
}
for k,v in cases.items(): print(k, round(ppass(*v),3))
# bootstrap SE of plug-in P(pass) from 36 months
rng=np.random.default_rng(0)
probs=np.array([26,8,1,1])/36
vals=[]
for _ in range(4000):
    c=rng.multinomial(36,probs)/36
    vals.append(ppass(*c))
vals=np.array(vals); print("plug-in P(pass) mean,sd,5,95pct", vals.mean().round(3), vals.std().round(3), np.percentile(vals,[5,95]).round(3))
# forward years needed to tell .62 from .56 (one-sided a=.05, power .8)
p1,p0=0.62,0.56; z=stats.norm.ppf(0.95)+stats.norm.ppf(0.8)
n=(z*np.sqrt(p1*(1-p1)+p0*(1-p0)))**2/(p1-p0)**2
print("years per arm to separate .62 vs .56:", int(n))
print("P(fail a forward year | P=.62)", 0.38, "P(>=2 of 3 years pass|.62)", round(1-stats.binom.cdf(1,3,0.62),3))
# per-trade power: mean 1% sd 3%, n=34
print("SE mean n=34 sd3:", round(0.03/np.sqrt(34),4))
# HCPI n
# GM requires both stakes: P(GM|signal)= fill*win^2
for fill in [1.0,0.9,0.6,0.39]:
    for w in [0.95,0.97]:
        g=28/36*fill*w*w
        print("fill",fill,"win",w,"GM rate",round(g,3),"P(>=8/12)",round(1-stats.binom.cdf(7,12,g),3))
