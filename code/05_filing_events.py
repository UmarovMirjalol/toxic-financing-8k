import pandas as pd,numpy as np,json,os,re
D='data/'
F=pd.read_pickle('filings.pkl')
# cik for subold rows from accession? use filename-less approach: map accession->cik from sub rows not possible; rebuild cik map from subold filenames
cmap={}
for f in os.listdir(D+'subold'):
    m=re.match(r'CIK(\d+)-',f)
    if m:
        try:
            j=json.load(open(D+'subold/'+f))
            for a in j.get('accessionNumber',[]): cmap[a]=int(m.group(1))
        except Exception: pass
F['cik']=F.cik.fillna(F.accession.map(cmap))
tk={}
for f in os.listdir(D+'sub'):
    try:
        j=json.load(open(D+'sub/'+f)); 
        if j.get('tickers'): tk[int(j['cik'])]=j['tickers'][0]
    except Exception: pass
F['ticker']=F.cik.map(lambda c: tk.get(int(c)) if pd.notna(c) else None)
F=F.dropna(subset=['ticker'])
F['acc']=pd.to_datetime(F.acc.str[:19]).dt.tz_localize('UTC').dt.tz_convert('America/New_York').dt.tz_localize(None)
F=F[(F.acc>='2010-01-01')]
R=pd.read_pickle('ret.pkl'); R['bm']=R.groupby(['date','dvq']).r.transform('mean'); R['ex']=R.r-R.bm
dates=np.array(sorted(R.date.unique())); 
d=F.acc.dt.normalize(); after=(F.acc.dt.hour+F.acc.dt.minute/60>=16)
F['d']=d.dt.strftime('%Y-%m-%d')
pos=np.searchsorted(dates,F.d.values)  # first trading date >= d
same=(pos<len(dates))&(dates[np.minimum(pos,len(dates)-1)]==F.d.values)
pos=np.where(same&after.values,pos+1,pos)
F=F[pos<len(dates)-61].copy(); F['i0']=pos[pos<len(dates)-61]
F.to_pickle('filings2.pkl')
EX=R.pivot(index='date',columns='t',values='ex').reindex(dates)
EX.to_pickle('expivot.pkl'); DQ=R.pivot(index='date',columns='t',values='dvq').reindex(dates); DQ.to_pickle('dvqpivot.pkl')
print(F.shape, F.form.value_counts().to_dict())
