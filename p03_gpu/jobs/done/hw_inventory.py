"""Stage 78 prep: hardware and backend inventory of the owner's Mac (no data read)."""
import json, os, platform, subprocess, sys, time
def sh(c):
    try: return subprocess.run(c, shell=True, capture_output=True, text=True, timeout=30).stdout.strip()
    except Exception as e: return str(e)
info = dict(
  macos=sh('sw_vers'), chip=sh('sysctl -n machdep.cpu.brand_string'), model=sh('sysctl -n hw.model'),
  ncpu=sh('sysctl -n hw.ncpu'), perf_cores=sh('sysctl -n hw.perflevel0.physicalcpu'), eff_cores=sh('sysctl -n hw.perflevel1.physicalcpu'),
  mem_bytes=sh('sysctl -n hw.memsize'), gpu=sh("system_profiler SPDisplaysDataType | egrep 'Chipset|Total Number of Cores|Metal'"),
  python=sys.version, platform=platform.platform())
import numpy as np, torch, pandas, sklearn
info.update(numpy=np.__version__, torch=torch.__version__, pandas=pandas.__version__, sklearn=sklearn.__version__,
            mps=torch.backends.mps.is_available(), mps_built=torch.backends.mps.is_built(), torch_threads=torch.get_num_threads())
try: np.show_config(mode='dicts'); info['blas']=str(np.show_config(mode='dicts').get('Build Dependencies',{}).get('blas'))
except Exception as e: info['blas']=str(e)
dev = torch.device('mps')
# precision support
for dt in ('float16','bfloat16','float32','float64'):
    try: torch.ones(4, dtype=getattr(torch, dt), device=dev).sum().item(); info['mps_'+dt]='ok'
    except Exception as e: info['mps_'+dt]='FAIL: '+str(e)[:80]
# op checks
ops = {}
x = torch.randn(512, 512, device=dev)
for name, f in {'linalg.cholesky': lambda: torch.linalg.cholesky(x@x.T+512*torch.eye(512,device=dev)),
                'linalg.eigh': lambda: torch.linalg.eigh(x@x.T), 'linalg.svd': lambda: torch.linalg.svd(x),
                'linalg.solve': lambda: torch.linalg.solve(x@x.T+torch.eye(512,device=dev), x),
                'cumsum': lambda: x.cumsum(0), 'logcumsumexp': lambda: x.logcumsumexp(0), 'cummax': lambda: x.cummax(0),
                'sort': lambda: x.sort(0), 'quantile': lambda: torch.quantile(x[:100], 0.9, dim=0), 'searchsorted': lambda: torch.searchsorted(x.sort(1)[0], x[:, :3].contiguous()),
                'fft': lambda: torch.fft.rfft(x, dim=0), 'scatter_add': lambda: torch.zeros(512,device=dev).scatter_add(0, torch.randint(0,512,(512,),device=dev), x[0]),
                'lgamma': lambda: torch.lgamma(x.abs()+1), 'cdist': lambda: torch.cdist(x, x), 'matrix_exp': lambda: torch.linalg.matrix_exp(x[:64,:64]/64)}.items():
    import warnings
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter('always')
        try: f(); torch.mps.synchronize(); ops[name] = 'ok' + (' (warn: ' + str(w[0].message)[:60] + ')' if w else '')
        except Exception as e: ops[name] = 'FAIL: ' + str(e)[:90]
info['mps_ops'] = ops
# timings: matmul, monte-carlo path sim, float32 accuracy vs float64 cpu
def tm(f, dv, n=5):
    f(); (torch.mps.synchronize() if dv=='mps' else None); t=time.perf_counter()
    for _ in range(n): f()
    (torch.mps.synchronize() if dv=='mps' else None); return (time.perf_counter()-t)/n
res = {}
for dv in ('cpu', 'mps'):
    a = torch.randn(4096, 4096, device=dv)
    res[f'matmul4096_{dv}'] = tm(lambda: a@a, dv)
    z = torch.randn(200000, 390, device=dv)  # 200k paths x 390 steps (5 sessions of 78 bars)
    res[f'mc_paths_cumsum_cummin_{dv}'] = tm(lambda: (z*0.002).cumsum(1).cummin(1)[0][:, -1].mean(), dv, 3)
res = {k: round(v, 4) for k, v in res.items()}
zc = torch.randn(200000, 390, dtype=torch.float64); ref = (zc*0.002).cumsum(1).cummin(1)[0][:, -1].mean().item()
got = (zc.float().to('mps')*0.002).cumsum(1).cummin(1)[0][:, -1].mean().item()
res['mc_float32_mps_vs_float64_cpu_rel_err'] = abs(got-ref)/abs(ref)
info['timings_s'] = res
print(json.dumps(info, indent=1, default=str)); json.dump(info, open(os.path.expanduser("~/Documents/p03_gpu/results/hw_inventory.json"),"w"), indent=1, default=str)
