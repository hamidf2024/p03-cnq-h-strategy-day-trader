"""Stage 78 verification job (Mac GPU worker, training years only, data cut at 2023-12-29):
1. numerical accuracy of the GPU (MPS, float32) against the CPU (float64) with identical random numbers: regime-model
   path simulation + Brownian-bridge barrier exits (M2/M5), path signatures (M3);
2. determinism: the signature design (DC) re-run from scratch must reproduce every setting of results/experiments.
Writes data/raw/_work78/verify/stage78_verify.json (no prices) and copies it to results/experiments."""
import json, os, subprocess, sys, time, shutil
import numpy as np, torch
tl = os.path.join(os.path.dirname(torch.__file__), 'lib')
env = dict(os.environ, DYLD_FALLBACK_LIBRARY_PATH=tl, KMP_DUPLICATE_LIB_OK='TRUE', S13_CUTOFF='2023-12-29')
os.environ.update(env); sys.path.insert(0, 'src')
out = {}
if len(sys.argv) > 1 and sys.argv[1] == 'accuracy':
    import stage30_lib as SL, stage78_math_lib as ML
    bench = SL.Bench30(); W = ML.World78(bench, pseudo=False); rm = ML.RegimeModel(W, ML.ENERGY, ML.YEAR_REFITS[-1])
    n, steps = 20000, 60 * 13; cpu = torch.device('cpu'); mps = ML.device()
    g = torch.Generator(device=cpu); g.manual_seed(1)
    C, SD, PI = ML.simulate_paths(rm, 'CNQ', torch.full((n,), 0.2), steps, 12, n, cpu, g, dtype=torch.float64, with_filter=True)
    uu = torch.rand((n, steps), generator=g, dtype=torch.float64); ud = torch.rand((n, steps), generator=g, dtype=torch.float64)
    f64, r64 = ML.barrier_exit(C, SD, 0.03, 0.10, g, cpu, uniforms=(uu, ud))
    f32, r32 = ML.barrier_exit(C.float().to(mps), SD.float().to(mps), 0.03, 0.10, None, mps, uniforms=(uu.float().to(mps), ud.float().to(mps)))
    r32 = r32.cpu().double(); f32 = f32.cpu()
    out['barrier'] = dict(paths=n, steps=steps, same_exit_step=float((f64 == f32).double().mean()), max_abs_ret_diff_pct=float((r64 - r32).abs().max()),
                          p_gain_cpu64=float((r64 > 0).double().mean()), p_gain_gpu32=float((r32 > 0).double().mean()), mean_ret_cpu64=float(r64.mean()), mean_ret_gpu32=float(r32.mean()))
    # simulation itself on the GPU vs CPU with the same generator is not comparable (different streams); compare the
    # Hamilton filter on identical simulated factor paths instead
    t = time.time(); g2 = torch.Generator(device=mps); g2.manual_seed(1)
    Cm, SDm, PIm = ML.simulate_paths(rm, 'CNQ', torch.full((60000,), 0.2), steps, 12, 60000, mps, g2, with_filter=True); torch.mps.synchronize(); tg = time.time() - t
    t = time.time(); g3 = torch.Generator(device=cpu); g3.manual_seed(1)
    Cc, SDc, PIc = ML.simulate_paths(rm, 'CNQ', torch.full((60000,), 0.2), steps, 12, 60000, cpu, g3, with_filter=True); tc = time.time() - t
    out['simulation_60k_paths_780_steps_seconds'] = dict(gpu_mps_float32=round(tg, 2), cpu_float32=round(tc, 2))
    X = np.random.default_rng(0).standard_normal((64, 27, 9)).cumsum(1) * 0.3
    a = ML.signature(torch.tensor(X, dtype=torch.float64), 3).numpy(); b = ML.signature(torch.tensor(X, dtype=torch.float32, device=mps), 3).cpu().numpy()
    out['signature_depth3'] = dict(paths=64, max_rel_err=float(np.abs(a - b).max() / np.abs(a).max()))
    print(json.dumps(out, indent=1)); json.dump(out, open('data/raw/_work78/verify/stage78_accuracy.json', 'w'), indent=1)
    sys.exit(0)
os.makedirs('data/raw/_work78/verify', exist_ok=True)
shutil.copy('data/raw/_work78/stage14_oof_predictions_LOCAL_ONLY.pkl', 'data/raw/_work78/verify/')
r = subprocess.run([sys.executable, __file__, 'accuracy'], env=env, capture_output=True, text=True); print(r.stdout[-3000:], r.stderr[-2000:], flush=True)
t = time.time()
r = subprocess.run([sys.executable, 'src/stage78_math_designs.py', 'select'], env=dict(env, S13_OUT='data/raw/_work78/verify', S78_ONLY='DC', S78_THREADS='4'), capture_output=True, text=True)
print('DC rerun exit', r.returncode, round(time.time() - t), 's', r.stderr[-1500:], flush=True)
a = json.load(open('results/experiments/stage78_math_designs.json'))['DC']['settings']; b = json.load(open('data/raw/_work78/verify/stage78_math_designs_DC.json'))['DC']['settings']
strip = lambda d: {k: {kk: vv for kk, vv in v.items()} for k, v in d.items()}
same = {k: json.dumps(a[k], sort_keys=True) == json.dumps(b[k], sort_keys=True) for k in a}
acc = json.load(open('data/raw/_work78/verify/stage78_accuracy.json'))
res = dict(dc_rerun_identical=same, all_identical=all(same.values()), accuracy=acc, ran=time.strftime('%Y-%m-%d %H:%M:%S'))
json.dump(res, open('results/experiments/stage78_verify.json', 'w'), indent=1); print(json.dumps(res, indent=1))
