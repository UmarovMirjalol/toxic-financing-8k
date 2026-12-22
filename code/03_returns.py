import pandas as pd,numpy as np
P=pd.read_pickle('px.pkl').sort_values(['t','date'])
P['r']=P.groupby('t').a.pct_change()
P=P[(P.a>1)]
P['r']=P.r.clip(-.5,.5)
# size proxy: dollar volume rank (no shares data for all) -> tercile per day using 20d avg dollar volume
P['dv']=(P.a*P.v).groupby(P.t).transform(lambda s:s.rolling(20,min_periods=10).mean().shift(1))
P=P.dropna(subset=['r','dv'])
P['dvq']=P.groupby('date').dv.transform(lambda s: pd.qcut(s.rank(method='first'),5,labels=False))
P[['t','date','r','dvq','dv']].to_pickle('ret.pkl'); print(P.shape)
