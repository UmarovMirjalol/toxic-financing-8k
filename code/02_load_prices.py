import json,os,numpy as np,pandas as pd,datetime as dt
from concurrent.futures import ProcessPoolExecutor
D='data/pxl/'
def one(fn):
    try:
        r=json.load(open(D+fn))['chart']['result'][0]
        q=r['indicators']['quote'][0]; a=r['indicators']['adjclose'][0]['adjclose']
        df=pd.DataFrame({'ts':r['timestamp'],'o':q['open'],'c':q['close'],'a':a,'v':q['volume']})
        df['date']=pd.to_datetime(df.ts,unit='s').dt.tz_localize('UTC').dt.tz_convert('America/New_York').dt.date.astype(str)
        df['t']=fn[:-5]; df=df.dropna(subset=['c','a'])
        df['f']=df.a/df.c; df['ao']=df.o*df.f
        return df[['t','date','ao','a','v']]
    except Exception: return None
fs=sorted(os.listdir(D))
with ProcessPoolExecutor(4) as ex: dfs=[d for d in ex.map(one,fs,chunksize=50) if d is not None]
P=pd.concat(dfs); P.to_pickle('px.pkl'); print(P.shape, P.t.nunique(), P.date.min(), P.date.max())
