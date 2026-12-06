import os, pandas as pd, torch
f = 'data/raw/peers/CNQ_5min_sip_20200727_to_20261123.csv'
df = pd.read_csv(f, usecols=['Datetime'])
print('project folder readable:', os.getcwd(), '| CNQ rows', len(df), '| last', df.Datetime.iloc[-1])
import s13_lib
print('project code importable: s13_lib ok | cores', os.cpu_count(), '| mps', torch.backends.mps.is_available())
