import numpy as np
from functools import lru_cache
# categories GM, flat, lose(>-10), breach
prof={'Z':np.array([26,8,1,1])/36,'safe':np.array([0,0.94,0.06,0.0]),'guard':np.array([25,9,2,0])/36}
def solve(menu):
    @lru_cache(None)
    def V(r,h,k):  # r months left, h GM still needed, k losing tokens left (breach => fail)
        if k<0: return 0.0
        if r==0: return 1.0 if h<=0 else 0.0
        if h>r: return 0.0
        best=0
        for a in menu:
            p=prof[a]
            v=p[0]*V(r-1,max(h-1,0),k)+p[1]*V(r-1,h,k)+p[2]*V(r-1,h,k-1)+p[3]*0
            best=max(best,v)
        return best
    return V(12,8,2)
for m in [('Z',),('Z','safe'),('guard',),('guard','safe')]:
    print(m, round(solve(m),3))
