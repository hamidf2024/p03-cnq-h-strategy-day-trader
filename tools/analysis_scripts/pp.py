from math import comb, factorial
def ppass(c, n=12):
    tot=sum(c); p=[x/tot for x in c]  # p5, flat, lose, breach
    s=0
    for n5 in range(8,n+1):
        for nl in range(0,3):
            nf=n-n5-nl
            if nf<0: continue
            s+=factorial(n)/(factorial(n5)*factorial(nf)*factorial(nl))*p[0]**n5*p[1]**nf*p[2]**nl
    return s
print('Z 26/8/1/1', ppass([26,8,1,1]))
print('Z 26/8/0/2', ppass([26,8,0,2]))
print('Z 26/8/2/0', ppass([26,8,2,0]))
# structural floor at -5% per stake: 16 of 53 winners sold -> roughly 30% of +5 months become losing/flat
for fp in [0.0,0.04,0.08,0.15,0.30]:
    m=26*(1-fp); print('fp',fp,'catch all', round(ppass([m,8+26*fp,2,0]),3), 'catch none (2 breach)', round(ppass([m,8+26*fp,0,2]),3))
# fp months become losing (sold at -5% each stake = -10%) 
for fp in [0.15,0.30]:
    m=26*(1-fp); print('fp->losing',fp, round(ppass([m,8,2+26*fp,0]),3))
# one stake only months (one-stake profile: never +5)
print('ceiling 28 of 36 all +5', ppass([28,8,0,0]))
# binomial P(>=8 of 12) at various p
from math import comb
for p in [0.6,0.667,0.72,0.75,0.78]:
    print(p, round(sum(comb(12,k)*p**k*(1-p)**(12-k) for k in range(8,13)),3))
