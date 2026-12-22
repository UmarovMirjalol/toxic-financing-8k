import pandas as pd,numpy as np,json,glob
F=pd.read_pickle('filings2.pkl'); EX=pd.read_pickle('expivot.pkl'); DQ=pd.read_pickle('dvqpivot.pkl')
dates=EX.index; cols={c:i for i,c in enumerate(EX.columns)}; ex=np.clip(EX.values,-.15,.15); dq=DQ.values
R=pd.read_pickle('ret.pkl'); RP=R.pivot(index='date',columns='t',values='r').reindex(index=dates,columns=EX.columns); rr=RP.values
DV=R.pivot(index='date',columns='t',values='dv').reindex(index=dates,columns=EX.columns).values
# FTD days matrix
FT=pd.read_pickle('ftd.pkl'); FT=FT[FT.t.isin(cols)&(FT.q>0)]
fm=np.zeros(ex.shape,dtype=np.int8); di={d:i for i,d in enumerate(dates)}
ii=FT.date.map(di); m=ii.notna(); fm[ii[m].astype(int).values,FT.t[m].map(cols).values]=1
cf=np.vstack([np.zeros((1,fm.shape[1])),np.cumsum(fm,0)])
K=F[(F.form=='8-K')&F.ticker.isin(cols)].copy(); K['ci']=K.ticker.map(cols)
K=K[~K['items'].str.contains('2.02',regex=False,na=False)]
K['is302']=K['items'].str.contains('3.02',regex=False,na=False)
K=K.sort_values('acc').groupby(['ticker','i0']).agg(ci=('ci','first'),cik=('cik','first'),is302=('is302','max'),acc=('acc','first')).reset_index()
K=K[(K.i0>=260)&(K.i0<len(dates)-21)]
# count prior 3.02 and 8-K in past 252 days
def past(g,col):
    i=g.i0.values; v=g[col].values.astype(int); cs=np.cumsum(v)
    j=np.searchsorted(i,i-252,side='left'); return cs-v-(np.r_[0,cs][j])
K=K.sort_values(['ticker','i0'])
K['n302']=K.groupby('ticker',group_keys=False).apply(lambda g:pd.Series(past(g,'is302'),index=g.index))
K['one']=1; K['n8k']=K.groupby('ticker',group_keys=False).apply(lambda g:pd.Series(past(g,'one'),index=g.index))
i=K.i0.values; c=K.ci.values
K['dq']=dq[i-1,c]
def csum(M,a,b):
    out=np.full(len(i),np.nan)
    for k in range(len(i)):
        blk=M[i[k]+a:i[k]+b+1,c[k]]
        if np.isfinite(blk).sum()>=(b-a+1)*.8: out[k]=np.nansum(blk)
    return out
K['y20']=csum(ex,1,20); K['y60']=csum(ex,1,60)
K['mom']=csum(np.log1p(np.clip(rr,-.9,5)),-250,-21); K['rev']=csum(np.log1p(np.clip(rr,-.9,5)),-20,-1); K['r0']=csum(ex,0,0)
K['ldv']=np.log(np.array([np.nanmean(DV[a-20:a,b]) for a,b in zip(i,c)]))
K['ftd']=(cf[i-20,c]-cf[i-40,c])  # fail days in [-40,-21]
# share growth from frames
fr=[]
for f in glob.glob('frames/*.json'):
    j=json.load(open(f)); d=pd.DataFrame(j['data'])[['cik','end','val']]; fr.append(d)
FR=pd.concat(fr).drop_duplicates(['cik','end']); FR['end']=pd.to_datetime(FR.end); FR=FR.sort_values('end')
K['cikn']=K.cik.astype(int); K['dt']=pd.to_datetime(dates[i])
K=K.sort_values('dt')
a=pd.merge_asof(K,FR.rename(columns={'end':'e1','val':'sh1'}),left_on=pd.to_datetime(K.dt)-pd.Timedelta(days=45),right_on='e1',left_by='cikn',right_by='cik',direction='backward',tolerance=pd.Timedelta(days=120))
K['dt2']=K.dt-pd.Timedelta(days=45+365)
b=pd.merge_asof(K.sort_values('dt2'),FR.rename(columns={'end':'e0','val':'sh0'}),left_on='dt2',right_on='e0',left_by='cikn',right_by='cik',direction='backward',tolerance=pd.Timedelta(days=120))
K=K.reset_index(drop=True); K['sh1']=a.sh1.values; K['sh0']=b.set_index(K.sort_values('dt2').index).sort_index().sh0.values
K['iss']=np.log(K.sh1/K.sh0)
K.drop(columns=['one','cik_x','cik_y'],errors='ignore').to_pickle('feat.pkl')
print(len(K), K[['iss','ftd','mom','ldv']].describe().T)
