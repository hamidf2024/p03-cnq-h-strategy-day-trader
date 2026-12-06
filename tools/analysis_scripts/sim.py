import numpy as np
rng=np.random.default_rng(0)
Y=20000
def sim(n,mu,sd,stop=None,dist='norm'):
    # monthly sum of n trade returns (%), per-trade mean mu, sd sd; optional floor at -stop per trade
    r=rng.normal(mu,sd,(Y,12,n))
    if stop: r=np.maximum(r,-stop)
    m=r.sum(-1)
    good=(m>=5).sum(1); lose=(m<0).sum(1); worst=m.min(1)
    ok=(good>=8)&(lose<=2)&(worst>=-10)
    return good.mean(),lose.mean(),ok.mean(), m.mean()/m.std()
print("n  mu  sd | avg#>=5% avg#losing P(year passes) monthlySR")
for n in [2,4,8,12,20]:
  for mu,sd in [(1,7),(1,4),(1.5,7),(1,2.5)]:
    g,l,p,s=sim(n,mu,sd)
    print(f"{n:2d} {mu:.1f} {sd:.1f} | {g:5.2f} {l:5.2f} {p:6.3f} {s:5.2f}")
