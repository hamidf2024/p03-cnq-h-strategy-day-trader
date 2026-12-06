import json,glob
rows=[]
for f in ['stage20_reference.json','stage20_deep.json','stage20_rl.json','stage20_cnn.json','stage20_others.json','stage20_orderflow.json']:
    try: d=json.load(open('/home/claude/s20/out/'+f))
    except Exception as e: print('missing',f); continue
    items = d.items() if f!='stage20_orderflow.json' else [(k, v['bench']) for k,v in d.items() if isinstance(v,dict) and 'bench' in v]
    if f=='stage20_rl.json': items=[('PPO buy prob', d['bench'])]
    for k,v in items:
        if not isinstance(v,dict) or 'summary' not in v: continue
        c=(v.get('closest_to_goal4') or [None])[0]; ic=(v.get('ic') or {}).get('CNQ',{}).get('all') if v.get('ic') else None
        s=v['summary']
        if c: rows.append((f.replace('stage20_','').replace('.json',''),k,ic,s.get('passes'),s.get('best_G'),s.get('most_training_years_with_all_four_goals'),c['cfg']['fam'],c['G'],c['WR'],c['S'],c['GM5'],c['losing_months'],c['worst_month']))
for r in rows: print(' | '.join(str(x) for x in r))
