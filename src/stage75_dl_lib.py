"""
Stage 75 shared layer for the seven deep-learning designs (docs/70): the dense 26-symbol 30-minute panel, a vectorised
5-minute trade walker, pseudo-entries with full-information outcomes, post-entry checkpoints, hand features, the dense
sector-slide label, real signal events and the levers (withhold stake 2, exit at a checkpoint, alternative structures).
Training years only (data cut at 2023-12-29).
"""
import numpy as np, pandas as pd
import s13_lib as L
from stage72_report_designs import frame

PROD = ['CNQ', 'SU', 'CVE', 'IMO', 'XOM', 'CVX']
SYMS = PROD + ['XLE', 'XOP', 'OIH', 'USO', 'BNO', 'USL', 'UNG', 'VLO', 'MPC', 'PSX', 'ENB', 'TRP',
               'SPY', 'TLT', 'HYG', 'GLD', 'UUP', 'FXC', 'EWC', 'VIXY']
RELATED = ['XLE', 'XOP', 'OIH', 'USO', 'BNO', 'UNG', 'VLO', 'MPC', 'PSX', 'ENB', 'TRP', 'EWC', 'SPY', 'GLD']
GROUPS = {'producers': PROD, 'sector': ['XLE', 'XOP', 'OIH'], 'oil': ['USO', 'BNO', 'USL', 'UNG'],
          'downstream': ['VLO', 'MPC', 'PSX', 'ENB', 'TRP'], 'market': ['SPY', 'TLT', 'HYG', 'GLD', 'UUP', 'FXC', 'EWC', 'VIXY']}
K = 13                                   # 30-minute slots a session; slot k ends at 10:00 + 30 k
ACTIONS = ['A0_Z10', 'A1_stake1', 'A2_guarded', 'A3_ladder', 'A4_target26']
HOLD = 60


class Flat:
    """One symbol's 5-minute bars flattened over the CNQ calendar."""
    def __init__(self, df, cal_pos):
        df = df[df.date.isin(cal_pos)]
        self.di = df.date.map(cal_pos).values.astype(int); self.mins = (df.Datetime.dt.hour * 60 + df.Datetime.dt.minute).values
        self.o, self.h, self.l, self.c = (df[x].values.astype(float) for x in ('Open', 'High', 'Low', 'Close'))
        self.first = {}; self.last = {}
        for g, d in enumerate(self.di):
            self.first.setdefault(d, g); self.last[d] = g

    def bar_at(self, d, end_min):
        """Global index of the bar of day d that ends at or before end_min (e.g. 600 = 10:00, 960 = close)."""
        if d not in self.first:
            return None
        a, b = self.first[d], self.last[d]; m = self.mins[a:b + 1] + 5; ok = np.where(m <= end_min)[0]
        return a + int(ok[-1]) if len(ok) else a

    def walk(self, g, e=None, T=3.0, stop=10.0, be=None, hold=HOLD, stop_px=None):
        """Buy at the close of bar g (or at price e). Returns (exit_bar, price, reason)."""
        e = self.c[g] if e is None else e; d0 = self.di[g]; end_d = d0 + hold
        gl = self.last.get(end_d) or self.last[max(k for k in self.last if k <= end_d)]
        sl = stop_px if stop_px is not None else e * (1 - stop / 100); tp = e * (1 + T / 100)
        lo, hi, op = self.l[g + 1:gl + 1], self.h[g + 1:gl + 1], self.o[g + 1:gl + 1]
        if len(lo) == 0:
            return g, e, 'time'
        s1 = np.argmax(lo <= sl) if (lo <= sl).any() else 10 ** 9; t1 = np.argmax(hi >= tp) if (hi >= tp).any() else 10 ** 9
        if be is not None:
            tb = np.argmax(hi >= e * (1 + be / 100)) if (hi >= e * (1 + be / 100)).any() else 10 ** 9
            if tb < min(s1, t1):
                rest = lo[tb + 1:] <= e; s2 = tb + 1 + np.argmax(rest) if rest.any() else 10 ** 9
                if s2 < t1:
                    return g + 1 + s2, float(min(op[s2], e)), 'breakeven'
        if s1 == 10 ** 9 and t1 == 10 ** 9:
            return gl, float(self.c[gl]), 'time'
        if s1 <= t1:
            return g + 1 + s1, float(min(op[s1], sl)), 'stop'
        return g + 1 + t1, float(max(op[t1], tp)), 'target'

    def limit(self, g, px, sessions=10):
        """First bar after g within `sessions` sessions whose low reaches px: (bar, fill price) or None."""
        d0 = self.di[g]; gl = self.last.get(d0 + sessions) or self.last[max(k for k in self.last if k <= d0 + sessions)]
        lo = self.l[g + 1:gl + 1]; hit = lo <= px
        if not hit.any():
            return None
        j = int(np.argmax(hit)); return g + 1 + j, float(min(self.o[g + 1 + j], px))


class Data:
    def __init__(self, bench, related=True):
        self.bench = bench; self.cal = list(bench.b.tapes['CNQ'].days); self.pos = {d: i for i, d in enumerate(self.cal)}
        T = len(self.cal); J = len(SYMS); self.J = {s: j for j, s in enumerate(SYMS)}
        P = np.full((T, K, J), np.nan); self.flat = {}
        for s in SYMS:
            df = L.load_5min(s); df = df[df.date.isin(self.pos)]
            slot = ((df.Datetime.dt.hour * 60 + df.Datetime.dt.minute - 570) // 30).clip(0, K - 1)
            last = df.assign(slot=slot).groupby(['date', 'slot']).Close.last()
            for (d, k), v in last.items():
                P[self.pos[d], k, self.J[s]] = v
            if s in PROD or (related and s in RELATED):
                self.flat[s] = Flat(df, self.pos)
        P = pd.DataFrame(P.reshape(T * K, J)).ffill().bfill().values.reshape(T, K, J)
        self.P = P.reshape(T * K, J); self.T = T
        r = np.vstack([np.zeros((1, J)), np.diff(np.log(self.P), axis=0)]).reshape(T, K, J)
        sd = np.full_like(r, np.nan)
        for d in range(21, T):
            sd[d] = r[d - 20:d].std(axis=0)
        self.z30 = np.clip(np.nan_to_num(r / np.where(sd > 1e-9, sd, np.nan)), -8, 8).reshape(T * K, J).astype(np.float32)
        dc = P[:, -1, :]; dr = np.vstack([np.zeros((1, J)), np.diff(np.log(dc), axis=0)]); self.dr = dr
        dsd = pd.DataFrame(dr).rolling(20, min_periods=10).std().shift(1).values; self.dsd = dsd
        self.dz = np.clip(np.nan_to_num(dr / np.where(dsd > 1e-9, dsd, np.nan)), -8, 8).astype(np.float32)
        self.dc = dc

    # ------------------------------------------------------------- grid helpers
    def t(self, d, k):
        return d * K + k

    def px(self, s, t):
        return self.P[t, self.J[s]]

    def peers(self, s):
        return [p for p in PROD if p != s] if s in PROD else PROD

    # ------------------------------------------------------------- dense slide label (peer median further fall >= 2.5 sd by session 6)
    def slide_label(self, s, t):
        d = t // K; js = [self.J[p] for p in self.peers(s)]
        if d + 6 >= self.T:
            return np.nan
        base = self.P[t, js]; fut = self.dc[d + 1:d + 7, js] / base - 1; med = np.median(fut, axis=1).min()
        sd = np.nanmedian(self.dsd[d, js]) if np.isfinite(self.dsd[d, js]).any() else 0.02
        return float(med <= -2.5 * sd)

    def further_fall(self, s, t, peer_median=False):
        d = t // K
        if d + 6 >= self.T:
            return np.nan
        if peer_median:
            js = [self.J[p] for p in self.peers(s)]; fut = self.dc[d + 1:d + 7, js] / self.P[t, js] - 1; return float(-min(0, np.median(fut, axis=1).min()) * 100)
        j = self.J[s]; return float(-min(0, (self.dc[d + 1:d + 7, j] / self.P[t, j] - 1).min()) * 100)

    # ------------------------------------------------------------- hand features (30) at a checkpoint
    def feats(self, s, t, t0, e1):
        d = t // K; j = self.J[s]; P = self.P
        def ret(sym, back_days):
            jj = self.J[sym]; return float(P[t, jj] / self.dc[max(0, d - back_days), jj] - 1) * 100
        js = [self.J[p] for p in self.peers(s)]
        pmed = lambda b: float(np.median(P[t, js] / self.dc[max(0, d - b), js] - 1) * 100)
        since0 = float(P[t, j] / P[t0, j] - 1) * 100; since_e = float(P[t, j] / e1 - 1) * 100
        lo = float(P[t0:t + 1, j].min() / e1 - 1) * 100 if t >= t0 else 0.0
        brd = float(sum((P[t, jj] / P[t0, jj] - 1) <= -0.03 for jj in js))
        xs = self.dsd[d, self.J['XLE']] if np.isfinite(self.dsd[d, self.J['XLE']]) else 0.015
        ss = self.dsd[d, j] if np.isfinite(self.dsd[d, j]) else 0.02
        hi20 = float(self.dc[max(0, d - 20):d + 1, j].max()); day = P[d * K:t + 1, j]
        loc = float((P[t, j] - day.min()) / (day.max() - day.min() + 1e-9))
        lh = lambda sym: float(P[t, self.J[sym]] / P[max(0, t - 2), self.J[sym]] - 1) * 100
        f = [since0, since_e, lo, ret(s, 1), ret(s, 2), ret(s, 5), pmed(1), pmed(2), pmed(5), ret('XLE', 1), ret('XLE', 2), ret('XLE', 5),
             ret('XOP', 2), ret('USO', 1), ret('USO', 2), ret('BNO', 2), ret('OIH', 2), ret('SPY', 1), ret('SPY', 2), ret('HYG', 2),
             ret('VIXY', 2), ret('UUP', 2), brd, ret('XLE', 2) / (xs * 100 * np.sqrt(2)), ss * 100, xs * 100,
             float(P[t, j] / hi20 - 1) * 100, lh(s), lh('XLE'), loc, (t % K) / 12, float(d - t0 // K)]
        return np.nan_to_num(np.array(f, dtype=np.float32))

    def stream(self, t, slots=2 * K):
        a = self.z30[max(0, t - slots + 1):t + 1]
        return np.vstack([np.zeros((slots - len(a), a.shape[1]), np.float32), a]) if len(a) < slots else a

    def daily_ctx(self, t, days=20):
        d = t // K; a = self.dz[max(0, d - days):d]
        return np.vstack([np.zeros((days - len(a), a.shape[1]), np.float32), a]) if len(a) < days else a


# ------------------------------------------------------------- an entry (real signal or pseudo) and its counterfactual outcomes
class Entry:
    """Stakes of one signal on stock s at day index i (pattern close+next1000 or next1000+next1300), with every lever's outcome."""
    def __init__(self, D, s, i, pattern='close+next1000', signal_day=None):
        self.D, self.s, self.i, self.pattern = D, s, i, pattern; self.sd = signal_day if signal_day is not None else D.cal[i]
        F = D.flat[s]; self.F = F
        if pattern == 'close+next1000':
            self.g1 = F.bar_at(i, 960); self.g2 = F.bar_at(i + 1, 600); self.t2dec = D.t(i + 1, 0)
        else:
            self.g1 = F.bar_at(i + 1, 600); self.g2 = F.bar_at(i + 1, 780); self.t2dec = D.t(i + 1, 6)
        self.ok = self.g1 is not None and self.g2 is not None
        if not self.ok:
            return
        self.t0 = D.t(i, K - 1); self.e1 = F.c[self.g1]; self.e2 = F.c[self.g2]
        self._w = {}

    def w(self, key, g, **kw):
        if key not in self._w:
            self._w[key] = (g,) + self.F.walk(g, **kw)
        return self._w[key]

    def stakes(self, action='A0_Z10'):
        """List of (entry_bar, exit_bar, entry_price, exit_price, reason) for an action."""
        F = self.F; out = []
        if action == 'A2_guarded':
            g, x, p, r = self.w('g1be', self.g1, be=1.5); return [(g, x, F.c[g], p, r)]
        T = 2.6 if action == 'A4_target26' else 3.0
        g, x, p, r = self.w(f'g1T{T}', self.g1, T=T); out.append((g, x, F.c[g], p, r))
        if action == 'A1_stake1':
            return out
        g, x, p, r = self.w(f'g2T{T}', self.g2, T=T); out.append((g, x, F.c[g], p, r))
        if action == 'A3_ladder':
            for dp in (3.0, 6.0):
                f = F.limit(self.g1, self.e1 * (1 - dp / 100), 10)
                if f:
                    g, x, p, r = self.w(f'dip{dp}', f[0], e=f[1]); out.append((g, x, f[1], p, r))
        return out

    def total(self, action='A0_Z10'):
        return float(sum((p / e - 1) * 100 for g, x, e, p, r in self.stakes(action)))

    def checkpoints(self, mode='c2c3'):
        """Decision times after both stakes are in: c2 = session-1 close, c3 = session-2 close; 'bar' adds every 30-minute
        slot of session 2 and the morning of session 3."""
        D, i = self.D, self.i
        if mode == 'c2':
            return [D.t(i + 1, K - 1)]
        if mode == 'c2c3':
            return [D.t(i + 1, K - 1), D.t(i + 2, K - 1)]
        return [D.t(i + 1, K - 1)] + [D.t(i + 2, k) for k in range(K)] + [D.t(i + 3, k) for k in range(6)]

    def trades(self, action='A0_Z10', withhold=False, exit_t=None):
        """Trade rows after levers: withhold stake 2; exit every stake still open at checkpoint exit_t (at its 30-minute close)."""
        D, F = self.D, self.F; rows = []
        st = self.stakes(action)
        if withhold and len(st) > 1:
            st = [st[0]] + st[2:]
        for g, x, e, p, r in st:
            if exit_t is not None:
                d_e, m_e = F.di[x], F.mins[x] + 5; d_c, m_c = exit_t // K, 600 + 30 * (exit_t % K)
                if (F.di[g], F.mins[g] + 5) > (d_c, m_c):
                    continue                                            # not yet bought at the exit decision
                if (d_e, m_e) > (d_c, m_c):
                    p, r, x = D.px(self.s, exit_t), 'model_exit', None
            xd = D.cal[F.di[x]] if x is not None else D.cal[exit_t // K]
            rows.append(dict(stock=self.s, signal_day=self.sd, entry_date=D.cal[F.di[g]], entry_time=f'{(F.mins[g] + 5) // 60:02d}:{(F.mins[g] + 5) % 60:02d}',
                             exit_date=xd, entry_price=e, ret=(p / e - 1) * 100, reason=r))
        return rows

    def open_at(self, t):
        """Is stake 1 still open at checkpoint t (Z10)?"""
        g, x, p, r = self.w('g1T3.0', self.g1, T=3.0); F = self.F
        return (F.di[x], F.mins[x] + 5) > (t // K, 600 + 30 * (t % K))

    def hazard_label(self, t, horizon=6):
        """Competing-risk label for stake 1 after checkpoint t: (type 0 target / 1 stop / 2 censored, session index 0..5)."""
        g, x, p, r = self.w('g1T3.0', self.g1, T=3.0); k = self.F.di[x] - t // K
        if r in ('target', 'stop') and k <= horizon:
            return (0 if r == 'target' else 1), max(0, k - 1)
        return 2, horizon - 1


def real_events(D, bench, pattern='close+next1000', stocks=PROD):
    out = []
    for s in stocks:
        tape = bench.b.tapes[s]
        for sd in bench.sig[s][0]:
            if sd not in D.pos or D.pos[sd] + 64 >= D.T:
                continue
            e = Entry(D, s, D.pos[sd], pattern, sd)
            if e.ok:
                out.append(e)
    return out


def pseudo_entries(D, stocks=PROD, start=25, stride=1):
    out = []
    for s in stocks:
        for i in range(start, D.T - 64, stride):
            e = Entry(D, s, i)
            if e.ok:
                out.append(e)
    return out


def good_dip_threshold(scores_good, b):
    s = np.asarray([x for x in scores_good if np.isfinite(x)])
    return float(np.quantile(s, 1 - b)) if len(s) else np.inf


REFITS = [pd.Timestamp(x) for x in ('2021-01-01', '2021-07-01', '2022-01-01', '2022-07-01', '2023-01-01', '2023-07-01')]


def refit_for(day):
    ok = [r for r in REFITS if r <= pd.Timestamp(day)]
    return ok[-1] if ok else None


def resolved_before(D, e, cutoff, lag=9):
    """Entry e's dense labels and Z10 month outcome are known before cutoff (labels need about 8 sessions)."""
    ci = int(np.searchsorted(np.array(D.cal, dtype='datetime64[ns]'), np.datetime64(pd.Timestamp(cutoff))))
    return e.i + lag < ci
