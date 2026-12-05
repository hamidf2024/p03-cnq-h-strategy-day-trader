"""Build the model catalogue of the research-phase page (ai-trading/project-03-research-phase.html).

Reads src/site_research_phase/catalogue.json (every model, method and check the project designed or tried),
results/experiments/goals_scorecard.json (the 2024-2026 scores) and the gate tags in
src/site_goals_page/build_goals_page.py, then rewrites the parts of the page between these markers:

    <!-- CATALOGUE-CSS:START --> ... <!-- CATALOGUE-CSS:END -->   (styles, inside <head>)
    <!-- CATALOGUE:START --> ... <!-- CATALOGUE:END -->           (summary table + catalogue)
    <!-- CATALOGUE-JS:START --> ... <!-- CATALOGUE-JS:END -->     (filters, before </body>)

Usage:  python src/site_research_phase/build_research_phase.py <page.html>   (rewrites the page in place)

When a new model is added: add its entry to catalogue.json (code, name, stage, cat, origin, idea, built, result),
score it as usual (goals_scorecard.py, build_goals_page.py TAGS), then re-run this script.
"""
import ast, json, os, re, sys
from html import escape as E

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))

CATS = [  # key, label, one-line description
    ('rules', 'Hand rules and classic systems', 'Hand-written trading rules: the owner&rsquo;s chart zones, breakouts, dips and event days.'),
    ('ml', 'Machine learning', 'Tree models and other learners that forecast the next days from CNQ, peer, oil and market data.'),
    ('dl', 'Deep learning', 'Neural networks: sequence models, transformers, autoencoders and small-data designs.'),
    ('rl', 'Reinforcement and online learning', 'Agents, planners and bandits that learn when and how much to trade from outcomes.'),
    ('math', 'Mathematics, physics and signal processing', 'Regimes, jumps, tails, path signatures, networks and filters from probability and physics.'),
    ('camp', 'Campaign and exit design', 'How a trade is run: buys per month, targets, stops, barriers, chains and ladders.'),
    ('risk', 'Risk and money management', 'Sizing, loss budgets, hedges and month floors that try to hold the &minus;10% limit.'),
    ('breadth', 'Breadth and independent sleeves', 'More than CNQ alone: baskets of refiners, oil stocks and funds, and independent sleeves.'),
    ('valid', 'Validation and checks', 'Checks that keep results honest: walk-forward training, luck tests, leak tests and audits.'),
]
CATLABEL = {k: l for k, l, _ in CATS}
SHORT = {'rules': 'Hand rules', 'ml': 'Machine learning', 'dl': 'Deep learning', 'rl': 'Reinforcement learning', 'math': 'Mathematics',
         'camp': 'Campaign &amp; exits', 'risk': 'Risk', 'breadth': 'Breadth', 'valid': 'Validation'}
ORIGINS = {'established': ('Established method', 'a known method from the literature, applied to CNQ'),
           'project': ('Project design', 'designed in this project: its own combination or variant of known parts'),
           'new': ('New method', 'a new method: no prior use found in a dated novelty search')}
STATUS = {'top12': ('Top 12 on 2024&ndash;26', 'tested once on the unseen years and ranked in the top 12 of the scoreboard'),
          'tested': ('Tested on 2024&ndash;26', 'frozen on 2020&ndash;2023, then run once on the unseen years'),
          'train': ('Training years only', 'studied on 2020&ndash;2023 only; never run on the unseen years'),
          'part': ('Part of another model', 'used inside another model rather than traded on its own'),
          'check': ('Validation check', 'a check applied to models, not a trading model')}
GATES = {'pass': 'Passed gate', 'fail': 'Gate not passed', 'pre': 'Before gates'}
PHASES = [(1, 1, 11, 'Day-trading the chart zones'), (2, 12, 14, 'Peers, oil and machine learning'),
          (3, 15, 21, 'Research lists and multi-day campaigns'), (4, 22, 35, 'Validation, exits and the freeze'),
          (5, 36, 66, 'The new-model loop'), (6, 67, 73, 'Reinforcement learning'), (7, 74, 77, 'Deep learning'),
          (8, 78, 79, 'Mathematical methods')]
# Distinct papers and theses reviewed per category, from the source ledgers in the project's research notes:
# docs/70 (deep learning, 199), docs/64 + docs/67 (reinforcement learning, 107 + 98, 2 shared), docs/73 (mathematics,
# 216 verified incl. 1 thesis), the general gap analysis behind docs/20 (67 papers assigned by section; those already in a
# later ledger are not counted twice) and docs/46 (5 papers). Update when a new review round is added.
PAPERS = {'rules': 6, 'ml': 14, 'dl': 199 + 1, 'rl': 107 + 98 - 2 + 1 + 1, 'math': 216 + 18 + 2,
          'camp': 1, 'risk': 3 + 1, 'breadth': 0, 'valid': 1 + 1}
PAPER_SRC = {'dl': 'docs/70 and docs/20', 'rl': 'docs/64, 67, 20 and 46', 'math': 'docs/73, 20 and 46'}

# codes on the page -> scorecard ids
SPECIAL = {'V7': ['V7_wf'], 'V7.1': ['V7.1_wf'], 'V7.1 %': ['V7.1_pct'], 'Rule OR': ['RuleOrModel'],
           'Donchian': ['Donchian_long', 'Donchian_ls'], 'BT2': ['BT73_scorecard_es'], 'BT': []}


def phase_of(stage):
    m = re.search(r'\d+', stage or '')
    if not m:
        return 0
    n = int(m.group())
    return next(p for p, a, b, _ in PHASES if a <= n <= b)


def load_tags():
    src = open(os.path.join(ROOT, 'src/site_goals_page/build_goals_page.py')).read()
    i = src.index('TAGS = {')
    j = src.index('\n}\n', i) + 2
    block = re.sub(r'#[^\n]*', '', src[src.index('{', i):j])
    return ast.literal_eval(block)


def build():
    cat = json.load(open(os.path.join(HERE, 'catalogue.json')))
    sc = json.load(open(os.path.join(ROOT, 'results/experiments/goals_scorecard.json')))['methods']
    tags = load_tags()
    byid = {m['id']: m for m in sc}
    code2ids = {}
    for m in sc:
        code = m['name'].split('.')[0] if '. ' in m['name'] else m['name']
        code2ids.setdefault(code, []).append(m['id'])
    code2ids.update(SPECIAL)
    n_ranked = sum(1 for m in sc if m.get('rank'))
    used = set()
    rows = []
    for e in cat:
        ids = code2ids.get(e['code'], []) if e['code'] else []
        ms = [byid[i] for i in ids]
        used.update(ids)
        r = dict(e)
        r['phase'] = phase_of(e['stage'])
        r['scores'] = ms
        best = min((m['rank'] for m in ms if m.get('rank')), default=None)
        r['rank'] = best
        r['gate'] = next((tags[i][2] for i in ids if i in tags and tags[i][2] == 'pass'), tags[ids[0]][2] if ids else None)
        if ms:
            r['status'] = 'top12' if best and best <= 12 else 'tested'
        elif e['cat'] == 'valid':
            r['status'] = 'check'
        elif e.get('status') == 'component' or (e.get('result') or '').startswith('Used as inputs'):
            r['status'] = 'part'
        else:
            r['status'] = 'train'
        lv = [max((m[k] for m in ms), default=0) for k in ('G_level', 'WR_level', 'S_level', 'GM_level')]
        r['levels'] = lv
        r['goals'] = sum(1 for x in lv if x) if ms else None
        rows.append(r)
    missing = set(byid) - used
    assert not missing, f'scored models missing from catalogue.json: {missing}'
    return rows, n_ranked


def chip(cls, text, title=''):
    t = f' title="{title}"' if title else ''
    return f'<span class="ct {cls}"{t}>{text}</span>'


def row(r, n_ranked):
    """One model as a table row plus a hidden detail row."""
    code = E(r['code']) if r['code'] else '&middot;'
    o_lab, o_t = ORIGINS[r['origin']]
    s_lab, s_t = STATUS[r['status']]
    ph = r['phase']
    ms = sorted(r['scores'], key=lambda m: m.get('rank') or 999)
    m = ms[0] if ms else None
    dash = '<span class="na">&ndash;</span>'
    if m:
        g, wr, n = m['gross_pct_per_trade'], m['win_rate'], m['trades']
        gcell = f'<td class="num {"pos" if g >= 1 else ("neg" if g < 0 else "")}" data-s="{g:.4f}">{g:+.2f}%</td>'
        wcell = f'<td class="num" data-s="{wr:.2f}">{wr:.1f}%</td>'
        ncell = f'<td class="num" data-s="{n}">{n:,}</td>'
        rk = m.get('rank')
        rcell = (f'<td class="num" data-s="{rk}"><span class="rk{" top" if rk <= 12 else ""}">{rk}</span></td>' if rk
                 else '<td class="num" data-s="900" title="not ranked: broke the 15% loss limit or too few trades"><span class="na">n.r.</span></td>')
    else:
        gcell = wcell = ncell = f'<td class="num" data-s="-999">{dash}</td>'
        rcell = f'<td class="num" data-s="999">{dash}</td>'
    stat = chip(f's-{r["status"]}', s_lab, s_t)
    if r['gate'] == 'pass':
        stat += chip('g-pass', 'Passed gate', 'passed its pre-set checks on 2020&ndash;2023 before its run')
    if r['goals'] is not None:
        names = ['G', 'WR', 'S', 'GM']
        hit = [f'<span class="lvl">{names[i]}{v}</span>' for i, v in enumerate(r['levels']) if v]
        goals = ''.join(hit) if hit else '<span class="na">none</span>'
    else:
        goals = dash
    # detail row
    tests = []
    for x in ms:
        lab = ''
        if len(ms) > 1:
            lab = E(x['name'].split('(')[-1].rstrip(')') if '(' in x['name'] else x['name'].split(', ')[-1]) + ': '
        rk = f'rank {x["rank"]} of {n_ranked}' if x.get('rank') else 'not ranked (broke the loss limit or too few trades)'
        tests.append(f'{lab}{x["gross_pct_per_trade"]:+.2f}% a trade, {x["win_rate"]:.1f}% winners, {x["trades"]:,} trades, {rk}')
    txt = re.sub(r'^Training years only(, hypothetical prices)?: ', lambda mm: 'Hypothetical prices: ' if mm.group(1) else '', r.get('result') or '')
    txt = txt[:1].upper() + txt[1:]
    det = [f'<div><dt>What it is</dt><dd>{E(r.get("idea", ""))}</dd></div>']
    if txt:
        det.append(f'<div><dt>{"Finding" if r["status"] != "check" else "How it is used"}</dt><dd>{E(txt)}</dd></div>')
    if tests:
        det.append(f'<div><dt>2024&ndash;2026, one frozen run</dt><dd>{"; ".join(tests)}.</dd></div>')
    if r.get('built'):
        det.append(f'<div><dt>Built on</dt><dd>{E(r["built"])}</dd></div>')
    ochip = chip('o-' + r['origin'], o_lab, o_t)
    rid = 'm-' + re.sub(r'[^a-z0-9]+', '-', (r['code'] or r['name']).lower()).strip('-')
    attrs = (f'data-cat="{r["cat"]}" data-origin="{r["origin"]}" data-status="{r["status"]}" data-phase="{ph}" '
             f'data-goals="{"" if r["goals"] is None else r["goals"]}"')
    return (f'<tr class="mr" {attrs}><td class="mm" data-s="{E(r["code"] or "~" + r["name"])}">'
            f'<button type="button" class="xp" aria-expanded="false" aria-controls="{rid}" title="Show details"><span class="code c-{r["cat"]}">{code}</span>'
            f'<span class="nm"><b>{E(r["name"])}</b><small>{E(r["stage"])}{f" &middot; Phase {ph}" if ph else ""}</small></span></button></td>'
            f'<td>{ochip}</td><td class="stc">{stat}</td>'
            f'{gcell}{wcell}{ncell}{rcell}<td class="gls">{goals}</td></tr>'
            f'<tr class="md" id="{rid}" hidden><td colspan="8"><dl class="dg">{"".join(det)}</dl></td></tr>')


def summary(rows):
    head = ('<thead><tr><th>Category</th><th class="num">Models and tests</th><th class="num">Established</th>'
            '<th class="num">Project design</th><th class="num">New method</th><th class="num">Passed or Top 12</th>'
            '<th class="num">Papers and theses reviewed</th></tr></thead>')
    body, tot = [], [0] * 6
    for k, lab, _ in CATS:
        rs = [r for r in rows if r['cat'] == k]
        v = [len(rs), sum(r['origin'] == 'established' for r in rs), sum(r['origin'] == 'project' for r in rs),
             sum(r['origin'] == 'new' for r in rs), sum(1 for r in rs if r['gate'] == 'pass' or (r['rank'] and r['rank'] <= 12)),
             PAPERS[k]]
        tot = [a + b for a, b in zip(tot, v)]
        top = ', '.join(r['code'] for r in rs if r['gate'] == 'pass' or (r['rank'] and r['rank'] <= 12))
        body.append(f'<tr><td><a class="cl" href="#cat-{k}"><span class="dot c-{k}"></span>{lab}</a></td>'
                    + ''.join(f'<td class="num">{x}</td>' for x in v[:4])
                    + f'<td class="num"{f" title={chr(34)}{top}{chr(34)}" if top else ""}>{v[4]}</td><td class="num">{v[5]}</td></tr>')
    body.append('<tr class="tot"><td>All categories</td>' + ''.join(f'<td class="num">{x}</td>' for x in tot) + '</tr>')
    return f'<div class="table-scroll"><table class="catsum">{head}<tbody>{"".join(body)}</tbody></table></div>', tot


def html(rows, n_ranked):
    table, tot = summary(rows)
    tops = sorted([r for r in rows if r['gate'] == 'pass' or (r['rank'] and r['rank'] <= 12)], key=lambda r: (r['rank'] or 99))
    toplist = ', '.join(f'{E(r["code"])}' for r in tops)
    out = [f'''<section id="catsum">
    <h2>Models by category</h2>
    <p class="sub">Every model, method and check designed or tried in the research phase, counted by category. <b>Established</b>: a known method applied to CNQ. <b>Project design</b>: this project&rsquo;s own combination or variant of known parts. <b>New method</b>: no earlier use found in a dated novelty search. <b>Passed or Top 12</b>: passed its pre-set training checks (N, P) or ranks in the top 12 of the scoreboard on 2024&ndash;2026 ({toplist}).</p>
    <div class="card">{table}
    <p class="fn">Papers and theses reviewed: distinct sources in each review&rsquo;s ledger (deep learning: docs/70; reinforcement learning: docs/64 and 67; mathematics: docs/73; all fields: the gap analysis behind docs/20 and the field review in docs/46), each counted once, in the category it informed. Theses are few (one, in the mathematics review). Hover a Passed-or-Top-12 number to see the models.</p></div>
  </section>

  <section id="catalogue">
    <h2>Progress of every model</h2>
    <p class="sub">All {len(rows)} models, methods and checks in {len(CATS)} categories. Figures are from each model&rsquo;s one frozen run on 2024&ndash;2026 (models never run there show a dash). Click a model for what it is, what it found and what it was built on; click a column heading to sort. Goals reached: G profit a trade, WR win rate, S steady months, GM monthly profit (level 1&ndash;3). Rank is the scoreboard rank among the {n_ranked} ranked models.</p>
    <div class="cfilters" role="group" aria-label="Filter the catalogue">
      <div class="catbtns"><button type="button" data-f="cat" data-v="" aria-pressed="true">All <b>{len(rows)}</b></button>''']
    for k, lab, _ in CATS:
        n = sum(r['cat'] == k for r in rows)
        out.append(f'<button type="button" data-f="cat" data-v="{k}" aria-pressed="false"><span class="dot c-{k}"></span>{SHORT[k]} <b>{n}</b></button>')
    out.append('</div><div class="sels">')
    out.append('<label>Origin<select data-f="origin"><option value="">All</option>' + ''.join(f'<option value="{k}">{v[0]}</option>' for k, v in ORIGINS.items()) + '</select></label>')
    out.append('<label>Result<select data-f="status"><option value="">All</option>' + ''.join(f'<option value="{k}">{v[0]}</option>' for k, v in STATUS.items()) + '</select></label>')
    out.append('<label>Phase<select data-f="phase"><option value="">All</option>' + ''.join(f'<option value="{p}">Phase {p} &middot; {E(t)}</option>' for p, a, b, t in PHASES) + '</select></label>')
    out.append('<label>Goals reached<select data-f="goals"><option value="">All</option><option value="3">Three goals</option><option value="2">Two goals</option><option value="1">One goal</option><option value="0">None</option></select></label>')
    out.append('<label class="q">Search<input type="search" data-f="q" placeholder="name, idea or method"></label></div>')
    out.append(f'<p class="ccount" aria-live="polite">Showing <b>{len(rows)}</b> of {len(rows)}</p></div>')
    th = lambda t, cls='', key='': (f'<th class="{cls}"' + (f' aria-sort="none"><button type="button" class="sb" data-k="{key}">{t}</button></th>' if key else f'>{t}</th>'))
    out.append('<div class="table-scroll ptw"><table class="prog"><thead><tr>' + th('Model', 'mm', 'mm') + th('Origin') + th('Result')
               + th('Profit / trade', 'num', 'g') + th('Win rate', 'num', 'w') + th('Trades', 'num', 'n') + th('Rank', 'num', 'r')
               + th('Goals reached') + '</tr></thead>')
    for k, lab, desc in CATS:
        rs = [r for r in rows if r['cat'] == k]
        rs.sort(key=lambda r: (r['phase'] or 99, int(re.search(r'\d+', r['stage']).group()) if re.search(r'\d+', r['stage']) else 999))
        tested = sum(1 for r in rs if r['scores'])
        out.append(f'<tbody class="cgroup c-{k}" id="cat-{k}" data-cat="{k}"><tr class="gh"><th colspan="8" scope="colgroup">'
                   f'<div class="ghi"><span class="dot"></span>{lab}<span class="cn">{len(rs)}</span><span class="gd">{desc} {tested} run on 2024&ndash;2026.</span></div></th></tr>'
                   + ''.join(row(r, n_ranked) for r in rs) + '</tbody>')
    out.append('</table></div>')
    out.append('<p class="cempty" hidden>No entry matches these filters.</p></section>')
    return '\n'.join(out), tot


CSS = '''<style>
:root{--k-rules:#8a5a00;--kb-rules:#fbefd2;--k-ml:#1d4ed8;--kb-ml:#e3ebff;--k-dl:#6d28d9;--kb-dl:#efe7ff;--k-rl:#0f766e;--kb-rl:#d8f2ec;
--k-math:#be123c;--kb-math:#ffe4ea;--k-camp:#3f6212;--kb-camp:#e6f3cf;--k-risk:#c2410c;--kb-risk:#ffe8d8;--k-breadth:#a21caf;--kb-breadth:#fae6fd;--k-valid:#475569;--kb-valid:#e7ecf2}
@media (prefers-color-scheme:dark){:root{--k-rules:#f2c25a;--kb-rules:#3a2e12;--k-ml:#93b4ff;--kb-ml:#1b2a4b;--k-dl:#c6abff;--kb-dl:#2d2150;--k-rl:#6fdccb;--kb-rl:#123a35;
--k-math:#ff93aa;--kb-math:#4a1925;--k-camp:#b8df7e;--kb-camp:#25340f;--k-risk:#ffad7d;--kb-risk:#46240f;--k-breadth:#f0a8ff;--kb-breadth:#3e1544;--k-valid:#b9c4d2;--kb-valid:#28313d}}
.c-rules{--k:var(--k-rules);--kb:var(--kb-rules)}.c-ml{--k:var(--k-ml);--kb:var(--kb-ml)}.c-dl{--k:var(--k-dl);--kb:var(--kb-dl)}.c-rl{--k:var(--k-rl);--kb:var(--kb-rl)}
.c-math{--k:var(--k-math);--kb:var(--kb-math)}.c-camp{--k:var(--k-camp);--kb:var(--kb-camp)}.c-risk{--k:var(--k-risk);--kb:var(--kb-risk)}.c-breadth{--k:var(--k-breadth);--kb:var(--kb-breadth)}.c-valid{--k:var(--k-valid);--kb:var(--kb-valid)}
.dot{display:inline-block;width:10px;height:10px;border-radius:50%;background:var(--k);margin-right:7px;flex:none}
.catsum{min-width:720px}.catsum td,.catsum th{font-size:14px}.catsum th.num{white-space:normal;max-width:110px;line-height:1.25}
.catsum a.cl{display:inline-flex;align-items:center;text-decoration:none;color:var(--ink);font-weight:600}
.catsum tr.tot td{font-weight:700;border-top:2px solid var(--line)}
.fn{font-size:13px;color:var(--muted);margin:12px 0 0}
.cfilters{position:sticky;top:0;z-index:5;background:var(--bg);padding:10px 0 8px;border-bottom:1px solid var(--line);margin-bottom:8px}
.catbtns{display:flex;gap:6px;flex-wrap:wrap}
.catbtns button{font:inherit;font-size:13px;display:inline-flex;align-items:center;padding:5px 11px;border-radius:999px;border:1px solid var(--line);background:var(--surface);color:var(--ink);cursor:pointer}
.catbtns button b{margin-left:6px;color:var(--muted);font-weight:600}
.catbtns button[aria-pressed="true"]{border-color:var(--ink);box-shadow:inset 0 0 0 1px var(--ink)}
.sels{display:flex;gap:10px;flex-wrap:wrap;margin-top:8px;align-items:end}
.sels label{display:flex;flex-direction:column;font-size:11.5px;letter-spacing:.05em;text-transform:uppercase;color:var(--muted);font-weight:600;gap:3px}
.sels select,.sels input{font:inherit;font-size:13.5px;text-transform:none;letter-spacing:0;font-weight:400;padding:5px 8px;border-radius:8px;border:1px solid var(--line);background:var(--surface);color:var(--ink);max-width:100%}
.sels label.q{flex:1 1 180px}.sels input{width:100%;box-sizing:border-box}
.ccount{font-size:13px;color:var(--muted);margin:8px 0 0}
.ptw{border:1px solid var(--line);border-radius:12px;background:var(--surface)}
.prog{width:100%;min-width:880px;border-collapse:separate;border-spacing:0;font-size:14px}
.prog thead th{position:sticky;top:0;z-index:2;background:var(--surface);text-align:left;font-size:11.5px;letter-spacing:.06em;text-transform:uppercase;color:var(--muted);font-weight:600;padding:10px 12px;border-bottom:2px solid var(--line);white-space:nowrap}
.prog th.num,.prog td.num{text-align:right;font-variant-numeric:tabular-nums}
.prog .sb{font:inherit;letter-spacing:inherit;text-transform:inherit;color:inherit;background:none;border:0;padding:0;cursor:pointer}
.prog .sb::after{content:" ↕";opacity:.45}.prog th[aria-sort="ascending"] .sb::after{content:" ↑";opacity:1}.prog th[aria-sort="descending"] .sb::after{content:" ↓";opacity:1}
.prog td{padding:9px 12px;border-bottom:1px solid var(--line);vertical-align:middle}
.prog tbody[hidden]{display:none}
.prog tr.gh th{text-align:left;padding:16px 12px 9px;background:var(--kb);color:var(--ink);font-size:15px;font-weight:700;border-bottom:1px solid var(--line);letter-spacing:0;text-transform:none}
.prog tr.gh .ghi{position:sticky;left:12px;max-width:calc(100vw - 60px)}
.prog tr.gh .dot{width:11px;height:11px;vertical-align:0}
.prog tr.gh .cn{margin-left:8px;font-size:12px;font-weight:700;padding:1px 8px;border-radius:999px;background:var(--surface);color:var(--k)}
.prog tr.gh .gd{display:block;font-weight:400;font-size:13px;color:var(--muted);margin-top:3px}
.prog tr.mr td:first-child{box-shadow:inset 3px 0 0 var(--k)}
.prog tr.mr:hover td{background:var(--bg)}
.prog tr.mr.open td{background:var(--bg);border-bottom-color:transparent}
.prog td.mm{min-width:250px}
.prog .xp{display:flex;align-items:center;gap:10px;width:100%;font:inherit;text-align:left;color:inherit;background:none;border:0;padding:0;cursor:pointer}
.prog .xp::before{content:"";flex:none;width:7px;height:7px;border-right:2px solid var(--muted);border-bottom:2px solid var(--muted);transform:rotate(-45deg);transition:transform .15s;margin-right:2px}.prog tr.open .xp::before{transform:rotate(45deg)}
.prog .code{flex:none;min-width:34px;text-align:center;font-size:12px;font-weight:700;padding:2px 6px;border-radius:6px;background:var(--kb);color:var(--k)}
.prog .nm b{display:block;font-weight:600;line-height:1.3}.prog .nm small{display:block;color:var(--muted);font-size:12px;margin-top:1px}
.prog td.stc .ct{margin:1px 4px 1px 0}
.prog td.pos{color:var(--good);font-weight:600}.prog td.neg{color:var(--bad)}
.prog .rk{display:inline-block;min-width:26px;text-align:center;font-weight:600}.prog .rk.top{padding:1px 6px;border-radius:999px;background:var(--good-soft);color:var(--good)}
.prog .na{color:var(--muted)}
.prog .lvl{display:inline-block;font-size:11.5px;font-weight:700;padding:1px 6px;margin:1px 3px 1px 0;border-radius:5px;background:var(--good-soft);color:var(--good)}
.prog tr.md td{background:var(--bg);padding:2px 12px 14px 15px;box-shadow:inset 3px 0 0 var(--k)}
.prog .dg{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px 24px;margin:0;max-width:1000px;position:sticky;left:15px}
.prog .dg dt{font-size:11.5px;letter-spacing:.05em;text-transform:uppercase;color:var(--muted);font-weight:600}
.prog .dg dd{margin:2px 0 0;font-size:13.5px;line-height:1.5}
.ct{display:inline-block;font-size:11.5px;font-weight:600;line-height:1.5;padding:1px 8px;border-radius:999px;white-space:nowrap;background:var(--line);color:var(--muted)}
.ct{display:inline-block;font-size:11.5px;font-weight:600;line-height:1.5;padding:1px 8px;border-radius:999px;white-space:nowrap;background:var(--line);color:var(--muted)}
.ct[class*=" c-"]{background:var(--kb);color:var(--k)}
.ct.o-new{background:var(--accent);color:var(--bg)}.ct.o-project{background:var(--accent-soft);color:var(--accent)}.ct.o-established{background:transparent;color:var(--muted);box-shadow:inset 0 0 0 1px var(--line)}
.ct.s-top12{background:var(--good-soft);color:var(--good)}.ct.s-tested{background:var(--warn-soft);color:var(--warn)}
.ct.g-pass{background:var(--good);color:var(--bg)}.ct.gl.on{background:var(--good-soft);color:var(--good)}
.cempty{color:var(--muted)}
.phases a.cat{font-size:13px;margin-top:4px}
@media (max-width:700px){.prog .dg{grid-template-columns:1fr;max-width:calc(100vw - 70px)}.prog td.mm{min-width:180px;max-width:180px;position:sticky;left:0;z-index:1;background:var(--surface)}.prog tr.mr.open td.mm{background:var(--bg)}.prog thead th.mm{position:sticky;left:0;z-index:3}.prog .code{min-width:30px}}
@media (max-width:600px){.cfilters{position:static}.sels label{flex:1 1 45%}}
</style>'''

JS = '''<script>
(function(){
  var root=document.getElementById('catalogue'); if(!root) return;
  var f={cat:'',origin:'',status:'',phase:'',goals:'',q:''};
  var cards=[].slice.call(root.querySelectorAll('tr.mr')), groups=[].slice.call(root.querySelectorAll('tbody.cgroup'));
  var count=root.querySelector('.ccount b'), empty=root.querySelector('.cempty');
  cards.forEach(function(c){ c._d=c.nextElementSibling; c._q=(c.textContent+' '+c._d.textContent).toLowerCase(); });
  function toggle(c,open){ c.classList.toggle('open',open); c._d.hidden=!open; c.querySelector('.xp').setAttribute('aria-expanded',open?'true':'false'); }
  cards.forEach(function(c){ c.querySelector('.xp').addEventListener('click',function(){ toggle(c,!c.classList.contains('open')); }); });
  var sortState={};
  root.querySelectorAll('.prog thead .sb').forEach(function(b){
    b.addEventListener('click',function(){
      var k=b.dataset.k, th=b.parentNode, idx=[].indexOf.call(th.parentNode.children,th);
      var dir=sortState.k===k&&sortState.d==='ascending'?'descending':'ascending';
      if(sortState.k!==k&&k!=='mm'&&k!=='r') dir='descending';
      sortState={k:k,d:dir};
      root.querySelectorAll('.prog thead th').forEach(function(x){ if(x.hasAttribute('aria-sort')) x.setAttribute('aria-sort','none'); });
      th.setAttribute('aria-sort',dir);
      groups.forEach(function(g){
        var rs=[].slice.call(g.querySelectorAll('tr.mr'));
        rs.sort(function(a,b2){
          var x=a.children[idx].dataset.s, y=b2.children[idx].dataset.s;
          var nx=parseFloat(x), ny=parseFloat(y), c=(isNaN(nx)||isNaN(ny))?String(x).localeCompare(String(y),undefined,{numeric:true}):nx-ny;
          if(k!=='mm'&&k!=='r'){ var ax=a.dataset.status==='train'||a.dataset.status==='part'||a.dataset.status==='check', bx=b2.dataset.status==='train'||b2.dataset.status==='part'||b2.dataset.status==='check'; if(ax!==bx) return ax?1:-1; }
          return dir==='ascending'?c:-c;
        });
        rs.forEach(function(r){ g.appendChild(r); g.appendChild(r._d); });
      });
    });
  });
  function apply(){
    var n=0;
    cards.forEach(function(c){
      var ok=(!f.cat||c.dataset.cat===f.cat)&&(!f.origin||c.dataset.origin===f.origin)&&(!f.status||c.dataset.status===f.status)
        &&(!f.phase||c.dataset.phase===f.phase)&&(!f.goals||c.dataset.goals===f.goals)&&(!f.q||c._q.indexOf(f.q)>=0);
      c.hidden=!ok; if(!ok){ c._d.hidden=true; } else { c._d.hidden=!c.classList.contains('open'); n++; }
    });
    groups.forEach(function(g){ g.hidden=!g.querySelector('tr.mr:not([hidden])'); });
    count.textContent=n; empty.hidden=n>0;
  }
  root.querySelectorAll('.catbtns button').forEach(function(b){
    b.addEventListener('click',function(){
      f.cat=b.dataset.v;
      root.querySelectorAll('.catbtns button').forEach(function(x){x.setAttribute('aria-pressed',x===b?'true':'false');});
      apply();
    });
  });
  root.querySelectorAll('.sels select').forEach(function(s){ s.addEventListener('change',function(){ f[s.dataset.f]=s.value; apply(); }); });
  var q=root.querySelector('.sels input'); q.addEventListener('input',function(){ f.q=q.value.trim().toLowerCase(); apply(); });
  window.catFilter=function(key,val){
    var s=root.querySelector('select[data-f="'+key+'"]'); if(s){ s.value=val; f[key]=val; }
    if(key==='cat'){ f.cat=val; root.querySelectorAll('.catbtns button').forEach(function(x){x.setAttribute('aria-pressed',x.dataset.v===val?'true':'false');}); }
    apply(); root.scrollIntoView({behavior:'smooth'});
  };
  document.querySelectorAll('a[data-phase]').forEach(function(a){
    a.addEventListener('click',function(e){ e.preventDefault(); window.catFilter('phase',a.dataset.phase); });
  });
  document.querySelectorAll('#catsum a.cl').forEach(function(a){
    a.addEventListener('click',function(e){ e.preventDefault(); window.catFilter('cat',a.getAttribute('href').slice(5)); });
  });
  // open a collapsed stage list when one of its anchors is targeted
  function openTarget(){ var t=location.hash&&document.getElementById(location.hash.slice(1)); if(!t) return; var d=t.closest('details'); if(d&&!d.open){ d.open=true; t.scrollIntoView(); } }
  window.addEventListener('hashchange',openTarget); openTarget();
})();
</script>'''


def replace(page, name, content):
    a, b = f'<!-- {name}:START -->', f'<!-- {name}:END -->'
    i, j = page.index(a), page.index(b)
    return page[:i + len(a)] + '\n' + content + '\n' + page[j:]


if __name__ == '__main__':
    path = sys.argv[1]
    rows, n_ranked = build()
    body, tot = html(rows, n_ranked)
    page = open(path).read()
    page = replace(page, 'CATALOGUE-CSS', CSS)
    page = replace(page, 'CATALOGUE', body)
    page = replace(page, 'CATALOGUE-JS', JS)
    open(path, 'w').write(page)
    print(f'{len(rows)} entries; totals {tot}')
