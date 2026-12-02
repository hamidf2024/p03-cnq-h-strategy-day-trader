"""
Model AM (Stage 41): model Z's two-lot campaign with one pooled stop for the month. Training years only.

Model Z buys CNQ twice on the first strong day of a month (at the close and at 10:00 the next session), each lot with a
+3% target and its own 15% stop. Its months of +5% are the best of the project, but one month in 2021 lost 30% (both
lots stopped), which breaks goal 4's -10% floor and drags 2021's profit per trade to about zero. Model AI held the
floor with a monthly loss budget but traded one lot at a time and found too few winners.

AM keeps Z's two lots and adds AI's budget, but as ONE stop shared by the open lots, checked on every 5-minute bar:
    (closed lots of the campaign) + (open lots marked at the bar's low)  <=  -budget   ->  sell every open lot
The exit price p solves sum(p / e_i - 1) = -(budget + closed) / 100 over the open lots (or the bar's open, if price
gaps below p). A lot that reaches its target is sold, and its profit widens the room left for the other lot.
Each lot keeps its own hard stop of 15% (it binds only when one lot is open and the budget room is above 15%).
Campaigns are one per month (model Z's signal days), so the pooled stop is also the month's loss limit.

Pre-registered family (16): budget 10% / 8% x second lot always / only when its entry price is at or above the first
lot's ("add on strength") x target 3% / 2.5% x time limit 60 / 30 sessions.
Trials: the ledger total plus every family of the loop so far (AH 24, AI 24, AJ 16, AK 16, AL 24) plus AM's 16.
"""
import json, sys
import numpy as np, pandas as pd
import stage20_lib as TL
import stage30_lib as SL
import stage25_adaptive_exits as S25

FAMILY = [dict(budget=bg, add=ad, T=T, hold=h) for bg in (10.0, 8.0) for ad in ('always', 'strength') for T in (3.0, 2.5) for h in (60, 30)]
LOOP_TRIALS = 24 + 24 + 16 + 16 + 24
HARD = 15.0


def pooled(tape, sd, cfg, buys):
    """One campaign from signal day sd. Returns a list of trade dicts."""
    i0 = tape.pos[sd]; plan = []
    for off, when in S25.BUYS[buys]:
        if i0 + off >= len(tape.days) - 1:
            return []
        d = tape.days[i0 + off]; plan.append((tape.pos[d], tape.bar_index(d, when)))
    plan = sorted(set(plan)); T = cfg['T'] / 100
    lots, out, closed = [], [], 0.0                    # lots: dicts with e, entry day, open flag
    start_j, start_b = plan[0]; last = min(plan[-1][0] + cfg['hold'], len(tape.days) - 1)
    nxt = 0

    def exits(op, d, b, o, h, l, c, j):
        nonlocal closed
        room = cfg['budget'] + closed
        # pooled stop first (a bar touching both counts as the stop), then each lot's hard stop, then targets
        p = (len(op) - room / 100) / sum(1 / x['e'] for x in op) if room < HARD * len(op) else -np.inf
        if l[b] <= p:
            px = min(o[b], p)
            for x in op:
                x.update(open=False, xd=d, px=px, why='pooled stop'); closed += (px / x['e'] - 1) * 100
            return
        for x in op:
            sl = x['e'] * (1 - min(HARD, room) / 100)
            if l[b] <= sl:
                px = min(o[b], sl); x.update(open=False, xd=d, px=px, why='stop'); closed += (px / x['e'] - 1) * 100
            elif h[b] >= x['e'] * (1 + T):
                px = max(o[b], x['e'] * (1 + T)); x.update(open=False, xd=d, px=px, why='target'); closed += (px / x['e'] - 1) * 100
        for x in lots:                              # time limit: the last bar of the lot's last session
            if x['open'] and j >= x['hold_to'] and b == len(o) - 1:
                x.update(open=False, xd=d, px=float(c[b]), why='time'); closed += (x['px'] / x['e'] - 1) * 100

    for j in range(start_j, last + 1):
        d = tape.days[j]; mins, o, h, l, c = tape.bars[d]
        for b in range(len(o)):
            op = [x for x in lots if x['open']]
            if op:
                exits(op, d, b, o, h, l, c, j)
            # entries happen at the close of their bar, after the open lots were checked on it
            if nxt < len(plan) and (j, b) == plan[nxt]:
                e = float(c[b]); nxt += 1
                if not (lots and cfg['add'] == 'strength' and e < lots[0]['e']):
                    lots.append(dict(e=e, ed=d, open=True, hold_to=min(j + cfg['hold'], len(tape.days) - 1), mins=mins[b] + 5))
        if nxt >= len(plan) and lots and not any(x['open'] for x in lots):
            break
    for x in lots:
        if x['open']:
            d = tape.days[last]; x.update(open=False, xd=d, px=float(tape.bars[d][4][-1]), why='time')
        out.append(dict(signal_day=sd, entry_date=x['ed'], entry_time=f"{x['mins'] // 60:02d}:{x['mins'] % 60:02d}", exit_date=x['xd'],
                        entry_price=x['e'], exit_price=x['px'], ret=(x['px'] / x['e'] - 1) * 100, reason=x['why']))
    return out


def make_factory(bench):
    b = bench.b

    def make(cfg, s, buys):
        tape = b.tapes[s]; rows = []
        for sd in bench.sig[s][0]:
            if sd in tape.pos:
                rows += pooled(tape, sd, cfg, buys)
        t = pd.DataFrame(rows, columns=['signal_day', 'entry_date', 'entry_time', 'exit_date', 'entry_price', 'exit_price', 'ret', 'reason'])
        if len(t):
            t['signal_day'] = pd.to_datetime(t.signal_day); t['entry_date'] = pd.to_datetime(t.entry_date)
        return t, bench.sig[s][1]
    return make


def check_against_Z(bench):
    """With budget 30 (pooled stop never tighter than two 15% stops), target 3%, hold 60, add always, AM must equal model Z."""
    m = make_factory(bench); t, _ = m(dict(budget=30.0, add='always', T=3.0, hold=60), 'CNQ', 'close+next1000'); z = bench.tz['CNQ']
    return dict(n_AM=int(len(t)), n_Z=int(len(z)), G_AM=round(float(t.ret.mean()), 4), G_Z=round(float(z.ret.mean()), 4),
                max_abs_ret_diff=round(float(np.abs(np.sort(t.ret.values) - np.sort(z.ret.values)).max()), 6) if len(t) == len(z) else None)


def select():
    bench = SL.Bench30(); chk = check_against_Z(bench); print('replication of model Z:', chk, flush=True)
    m = make_factory(bench)
    out = bench.evaluate('AM', FAMILY, m, LOOP_TRIALS + len(FAMILY), kind='change')
    out['replication_of_Z'] = chk; out['n_trials_note'] = 'ledger total + loop families AH-AL (104) + AM (16)'
    for k, r in out['settings'].items():
        t, _ = m(json.loads(k), 'CNQ', 'close+next1000'); r['per_month'] = round(len(t) / 32, 2); r['exits'] = t.reason.value_counts().to_dict()
    TL.save('stage41_pooled_stop.json', out)


if __name__ == '__main__':
    {'select': select}.get(sys.argv[1] if len(sys.argv) > 1 else '', lambda: print(__doc__))()
