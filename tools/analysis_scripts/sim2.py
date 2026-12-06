import numpy as np
rng=np.random.default_rng(1)
Y=20000
def run(n,mu,sd,lock=None,floor=None,stop=15):
    r=np.clip(rng.normal(mu,sd,(Y,12,n)),-stop,None)
    c=np.cumsum(r,-1)
    active=np.ones((Y,12),bool); m=np.zeros((Y,12)); ntr=np.zeros((Y,12))
    for k in range(n):
        m=np.where(active,m+r[...,k],m); ntr+=active
        if lock is not None: active&=~(m>=lock)
        if floor is not None: active&=~(m<=floor)
    good=(m>=5).sum(1); lose=(m<0).sum(1); worst=m.min(1)
    ok=(good>=8)&(lose<=2)&(worst>=-10)
    return good.mean(),lose.mean(),ok.mean(),m.mean()*12,ntr.mean()
print("n mu sd lock floor | #>=5 #lose P(pass) annual_sum avg_trades/mo")
for n,mu,sd in [(4,1,4),(8,1,4),(12,1,4),(8,1,7),(12,1,2.5)]:
  for lock,floor in [(None,None),(5,None),(None,-6),(5,-6)]:
    g,l,p,a,t=run(n,mu,sd,lock,floor)
    print(n,mu,sd,lock,floor,"|",f"{g:5.2f} {l:5.2f} {p:6.3f} {a:6.1f} {t:5.1f}")
