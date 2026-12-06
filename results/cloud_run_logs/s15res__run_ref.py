import json,os,sys,time
sys.path.insert(0,'/home/claude/work/p03/src')
import stage15_lib as B
t0=time.time(); b=B.Bench(); print('bench ready',round(time.time()-t0),'s',flush=True)
r=b.evaluate('REF',b.ref,reference=False)
json.dump(dict(summary=B.summarise(r),settings=r),open('/home/claude/s15res/stage15_reference.json','w'),indent=1,default=str)
print(B.summarise(r)); print('time',round(time.time()-t0))
