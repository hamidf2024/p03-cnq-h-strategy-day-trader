"""
Model AU (Stage 50): a cross-asset attention transformer trained on the exit itself. Training years only.

Field: transformers (owner, 2026-12-03: "check field by field ... design and develop transformers"). Stage 20 tried
time-series transformers (PatchTST, TFT) on 5- and 20-session returns of CNQ alone; none beat the tree model. AU is
different in two ways:
  1. Tokens are STOCKS, not time steps. On each day the group's stocks (the six oil producers for CNQ; the five
     added symbols for the refiners) form a set of tokens; each token is that stock's 108 causal inputs (the model R
     inputs, standardised with the training fold's median and spread) plus a learned stock embedding. Two
     self-attention layers let every stock's forecast use the state of the others (an "iTransformer over assets").
  2. The target is the trade itself: 1 if a buy at the close reaches +3% before falling 10% within 20 sessions
     (triple-barrier label), else 0; loss = binary cross-entropy over the tokens with a finished label.
  Walk-forward by year (2021, 2022, 2023): each fold trains only on rows whose label ended before the year starts;
  the last 15% of training dates are held out for early stopping; three seeds averaged. Out-of-fold probability ->
  trailing rank, exactly as model R's forecast is used.
Engines (fixed before any result; both already defined):
  AT  model AT's best setting (Stage 49): two slots, breakeven 1.5%, refiners any strong day, +5% lock.
  AQ  model AQ's best setting (Stage 45): CNQ model Z campaign + one buy a month in each refiner, 15% stop.
Family (8): forecast transformer / average of the transformer's and the existing forecast's ranks  x  engine AT / AQ
  x  target 3% / 3.5%.
Gates as Stage 49 (A-F; trials: ledger + loop AH-AT (256) + AU (8)).
Modes: S13_STOCKS=ENB,TRP,VLO,MPC,PSX ... export (transformer and reference ranks of the added stocks, validity,
  5-minute paths: scratch only) | default run with S50_ADDED ... select
"""
import json, os, pickle, sys
import numpy as np, pandas as pd
import torch, torch.nn as nn
import s13_lib as L, stage13_peer_fusion as P, stage20_lib as TL, gate_f as GF
import stage25_adaptive_exits as S25
from stage24_accounting import monthly

REFINERS = ['VLO', 'MPC', 'PSX']; ADDED5 = ['ENB', 'TRP', 'VLO', 'MPC', 'PSX']
FAMILY = [dict(source=sc, engine=e, T=T) for sc in ('tf', 'avg') for e in ('AT', 'AQ') for T in (3.0, 3.5)]
LOOP_TRIALS = 256
LAB_T, LAB_ST, LAB_H = 3.0, 10.0, 20
torch.set_num_threads(2)


class AssetTransformer(nn.Module):
    def __init__(self, n_feat, n_stock, d=32, heads=4, layers=2, drop=0.2):
        super().__init__()
        self.inp = nn.Sequential(nn.Linear(n_feat, d), nn.GELU(), nn.Dropout(drop))
        self.emb = nn.Embedding(n_stock, d)
        enc = nn.TransformerEncoderLayer(d, heads, 2 * d, drop, batch_first=True, norm_first=True)
        self.enc = nn.TransformerEncoder(enc, layers)
        self.out = nn.Linear(d, 1)

    def forward(self, x, pad):               # x [B, S, F], pad [B, S] True = missing token
        h = self.inp(x) + self.emb.weight.unsqueeze(0)
        return self.out(self.enc(h, src_key_padding_mask=pad)).squeeze(-1)


def tensors(p, feats, stocks, dates, mu, sd):
    sub = p[p.date.isin(dates)].set_index(['date', 'stock'])
    X = np.zeros((len(dates), len(stocks), len(feats)), np.float32); Y = np.full((len(dates), len(stocks)), np.nan, np.float32)
    pad = np.ones((len(dates), len(stocks)), bool)
    for j, s in enumerate(stocks):
        q = sub.xs(s, level='stock').reindex(dates)
        v = q.valid.fillna(False).values.astype(bool)
        x = np.clip((q[feats].values.astype(np.float32) - mu) / sd, -5, 5); x[np.isnan(x)] = 0
        X[:, j] = x; Y[:, j] = q.tb.values; pad[:, j] = ~v
    return torch.tensor(X), torch.tensor(Y), torch.tensor(pad)


def fit_predict(p, feats, stocks, train_dates, test_dates, seed):
    torch.manual_seed(seed); np.random.seed(seed)
    tr = p[p.date.isin(train_dates)]; mu = np.nanmedian(tr[feats].values.astype(float), axis=0).astype(np.float32)
    sd = (np.nanpercentile(tr[feats].values.astype(float), 75, axis=0) - np.nanpercentile(tr[feats].values.astype(float), 25, axis=0)).astype(np.float32)
    sd[~np.isfinite(sd) | (sd == 0)] = 1; mu[~np.isfinite(mu)] = 0
    n_val = max(20, int(0.15 * len(train_dates))); fit_d, val_d = train_dates[:-n_val], train_dates[-n_val:]
    Xf, Yf, Pf = tensors(p, feats, stocks, fit_d, mu, sd); Xv, Yv, Pv = tensors(p, feats, stocks, val_d, mu, sd)
    net = AssetTransformer(len(feats), len(stocks)); opt = torch.optim.AdamW(net.parameters(), lr=1e-3, weight_decay=1e-2)
    lossf = nn.BCEWithLogitsLoss(reduction='none')

    def loss_of(X, Y, Pm):
        z = net(X, Pm); m = ~torch.isnan(Y) & ~Pm
        return (lossf(z, torch.nan_to_num(Y)) * m).sum() / m.sum().clamp(min=1)
    best, state, bad = 1e9, None, 0
    for ep in range(40):
        net.train(); perm = torch.randperm(len(Xf))
        for i in range(0, len(perm), 64):
            b_ = perm[i:i + 64]; opt.zero_grad(); l_ = loss_of(Xf[b_], Yf[b_], Pf[b_]); l_.backward(); opt.step()
        net.eval()
        with torch.no_grad():
            v = float(loss_of(Xv, Yv, Pv))
        if v < best - 1e-4:
            best, state, bad = v, {k: t.clone() for k, t in net.state_dict().items()}, 0
        else:
            bad += 1
            if bad >= 6:
                break
    net.load_state_dict(state); net.eval()
    Xt, Yt, Pt = tensors(p, feats, stocks, test_dates, mu, sd)
    with torch.no_grad():
        prob = torch.sigmoid(net(Xt, Pt)).numpy()
    return prob, Pt.numpy()


def oof_transformer(b):
    import stage28_triple_barrier as T28
    rows = [T28.tb_labels(b.tapes[s], LAB_T, LAB_ST, LAB_H).assign(stock=s) for s in L.STOCKS]
    lab = pd.concat(rows)[['date', 'stock', 'tb', 'tb_end']]
    p = b.p14.merge(lab, on=['date', 'stock'], how='left'); cal = b.cal; out = {s: [] for s in L.STOCKS}; stocks = list(L.STOCKS)
    ic = {}
    for y in P.VAL_YEARS:
        days = cal[cal.year == y]; pos = cal.get_indexer([days[0]])[0]; last = cal[pos - LAB_H - 1]
        trd = pd.DatetimeIndex(sorted(p[(p.date <= last) & p.tb.notna() & p.valid].date.unique()))
        probs = np.mean([fit_predict(p, b.feats, stocks, trd, days, sd)[0] for sd in (0, 1, 2)], axis=0)
        for j, s in enumerate(stocks):
            out[s].append(pd.Series(probs[:, j], index=days))
        print(f'  fold {y}: trained on {len(trd)} days', flush=True)
    sc = {s: pd.concat(v).sort_index() for s, v in out.items()}
    for s in stocks:
        q = p[p.stock == s].set_index('date'); z = sc[s]; m = q.tb.reindex(z.index).notna()
        ic[s] = dict(tb=round(float(z[m].corr(q.tb.reindex(z.index)[m], method='spearman')), 3),
                     fwd20=round(float(z.corr(q.fwd20.reindex(z.index), method='spearman')), 3))
    return sc, ic


def export():
    assert set(L.STOCKS) == set(ADDED5)
    import stage15_lib as S15
    b = S15.Bench(); sc, ic = oof_transformer(b); out = dict(ic=ic)
    for s in ADDED5:
        r_tf = P.trailing_rank(sc[s]); r_ref = b.rank((s, 'REF'), b.ref[s])
        out[s] = dict(rank_tf=r_tf, rank_ref=r_ref, rank_avg=((r_tf + r_ref.reindex(r_tf.index)) / 2), valid=b.valid[s], tape=b.tapes[s], end=b.end[s])
    pickle.dump(out, open(os.environ['S50_OUT'], 'wb')); print('transformer IC (added):', ic, flush=True)


def select():
    import stage30_lib as SL, stage49_two_slot as AT, stage25b as B
    bench = SL.Bench30(); b = bench.b; end = b.end['CNQ']; first0 = bench.sig['CNQ'][1]
    add = pickle.load(open(os.environ['S50_ADDED'], 'rb')); sc, ic = oof_transformer(b)
    r_tf = P.trailing_rank(sc['CNQ']); r_ref = b.rank(('CNQ', 'REF'), b.ref['CNQ']); ranks = dict(tf=r_tf, avg=(r_tf + r_ref.reindex(r_tf.index)) / 2)
    print('transformer IC (oil group):', ic, '| added:', add['ic'], flush=True)
    led = json.load(open('results/experiments/stage22_validation.json')); n_trials = led['trials_total'] + LOOP_TRIALS + len(FAMILY)
    out = dict(family=FAMILY, references=bench.refs, Z_G=bench.ZG, n_trials=n_trials, transformer_ic=dict(oil_group=ic, added=add['ic']), settings={}); mats = {}
    first = max(first0, r_tf.dropna().index[0])

    def trades(cfg, buys, drop=None):
        rk = ranks[cfg['source']]; b._rank_cache[('CNQ', 'REF')] = rk            # the CNQ forecast used by the engines
        added = {s: dict(rank=add[s]['rank_' + cfg['source']], valid=add[s]['valid'], tape=add[s]['tape'], end=add[s]['end']) for s in REFINERS}
        if cfg['engine'] == 'AT':
            mk = AT.make_engine(bench, added); t = mk(dict(B=1.5, start='any', T=cfg['T'], lock=True), 'close' if buys == 'base' else 'next1000', drop)
        else:
            zc = dict(target='fix3' if cfg['T'] == 3.0 else 'fix3p5', stop='fix15', be=False, decay=False)
            S25.TARGETS['fix3p5'] = (0.0, 3.5, 3.5)
            allow = (bench.ages['CNQ'] >= 20).to_dict()
            days = {}
            for d, v in rk.items():
                if not np.isnan(v) and v >= 0.5 and b.valid['CNQ'].get(d, False) and d <= end and d in b.tapes['CNQ'].pos and allow.get(d, False):
                    days.setdefault((d.year, d.month), d)
            bz = 'close+next1000' if buys == 'base' else 'next1000+next1300'
            parts = [B.campaign(b.tapes['CNQ'], list(days.values()), zc, bench.atr['CNQ'], bz).assign(stock='CNQ')]
            for s in REFINERS:
                if s == drop:
                    continue
                a = added[s]; ds = {}
                for d, v in a['rank'].items():
                    if not np.isnan(v) and v >= 0.5 and a['valid'].get(d, False) and d <= a['end'] and d in a['tape'].pos:
                        ds.setdefault((d.year, d.month), d)
                ts = B.campaign(a['tape'], list(ds.values()), zc, S25.atr20(a['tape']), bz)
                ts = ts.sort_values(['signal_day', 'entry_date', 'entry_time']).groupby('signal_day', as_index=False).head(1)
                parts.append(ts.assign(stock=s))
            t = pd.concat(parts, ignore_index=True)
        t = t[(t.entry_date >= first) & (t.entry_date <= end)].reset_index(drop=True)
        b._rank_cache[('CNQ', 'REF')] = r_ref
        return t

    for cfg in FAMILY:
        key = json.dumps(cfg, sort_keys=True); t = trades(cfg, 'base')
        row, per = S25.score(b, t, first); mm = monthly(t, first, end); mats[key] = mm.set_index('month').sum_gross_pct
        row['p_year'] = GF.p_year_passes(mm); row['dsr'] = GF.deflated_sharpe(mm.sum_gross_pct.values, n_trials, bench.var_sr)
        ta = t[t.stock != 'CNQ']; byy = ta.groupby(ta.entry_date.dt.year).ret.mean()
        row['per_month'] = round(len(t) / 32, 2); row['by_stock'] = {s: dict(n=int(len(g)), G=round(float(g.ret.mean()), 3), WR=round(float((g.ret > 0).mean() * 100), 1)) for s, g in t.groupby('stock')}
        row['refiners_G_by_year'] = {int(y): round(float(v), 2) for y, v in byy.items()}
        loo = {s: GF.p_year_passes(monthly(trades(cfg, 'base', s), first, end))['p_all_four'] for s in REFINERS}; row['leave_one_out_p4'] = loo
        tsh = trades(cfg, 'shift'); rsh, psh = S25.score(b, tsh, first); row['shift'] = dict(G=rsh['G'], l1_years=S25.l1_years(psh))
        A = bool(all(p['S'] >= p['need'] + 1 and p['GM5'] >= p['need'] + 1 and p['neg'] <= 2 and p['worst'] >= -10 for p in per.values()) and row['G'] >= 1.25 and row['WR'] >= 55)
        row['gate'] = dict(A=A, B=bool(len(byy) == 3 and all(v >= 1.0 for v in byy.values)), C=bool(min(loo.values()) > bench.refs['Z']),
                           D=bool(S25.l1_years(psh) == 3 and (rsh['G'] or 0) >= 1.0), E=bool(row['p_year']['p_all_four'] > bench.refs['Z']))
        out['settings'][key] = row
        print(f"AU {key:52s} | n {row['n']} ({row['per_month']}/mo) G {row['G']:5.2f} WR {row['WR']:5.1f} S {row['S']} GM {row['GM5']} neg {row['losing_months']} worst {row['worst_month']} "
              f"| P4 {row['p_year']['p_all_four']} | {row['by_stock']} | {''.join(k for k, v in row['gate'].items() if v) or '-'}", flush=True)
    mat = pd.DataFrame(mats).fillna(0); out['pbo'] = GF.pbo(mat, 4, 'mean'); out['reality_check'] = GF.reality_check(mat)
    for k, r in out['settings'].items():
        r['gate']['F'] = bool(r['p_year']['p_all_four'] > bench.ref_p and out['pbo']['pbo'] <= 0.05 and (r['dsr']['dsr'] or 0) >= 0.95)
    rows = list(out['settings'].items())
    out['summary'] = dict(passes=sum(all(r['gate'].values()) for _, r in rows), gate_A=sum(r['gate']['A'] for _, r in rows), gate_E=sum(r['gate']['E'] for _, r in rows),
                          floor_all_years=sum(min(r['worst_month']) >= -10 for _, r in rows), best_p4=max(r['p_year']['p_all_four'] for _, r in rows),
                          Z_p4=bench.refs['Z'], pbo=out['pbo']['pbo'], first_day=str(first.date()))
    print('PBO', out['pbo'], '| RC', out['reality_check']); print('SUMMARY', out['summary'], flush=True)
    TL.save('stage50_cross_asset_transformer.json', out)


if __name__ == '__main__':
    {'export': export, 'select': select}.get(sys.argv[1] if len(sys.argv) > 1 else '', lambda: print(__doc__))()
