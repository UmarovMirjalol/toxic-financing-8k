import pandas as pd,numpy as np
F=pd.read_pickle('filings2.pkl'); EX=pd.read_pickle('expivot.pkl'); DQ=pd.read_pickle('dvqpivot.pkl')
cols={c:i for i,c in enumerate(EX.columns)}; ex=np.clip(EX.values,-.5,.5); dq=DQ.values
K=F[(F.form=='8-K')&F.ticker.isin(cols)].copy(); K['ci']=K.ticker.map(cols)
S=K[K['items'].str.contains('3.02',regex=False,na=False)].copy()
S['dq']=dq[S.i0.values-1,S.ci.values]; S=S.drop_duplicates(['ticker','i0']); S['y']=S.acc.dt.year
def cs(i0,ci,a,b):
    blk=ex[i0+a:i0+b+1,ci]; return np.nansum(blk) if np.isfinite(blk).sum()>=(b-a+1)*0.8 else np.nan
for a,b in [(1,1),(1,5),(6,20),(21,60),(61,120)]:
    S[f'r{a}_{b}']=[cs(i,c,a,b) for i,c in zip(S.i0,S.ci)]
S['conv']=S['items'].str.contains('2.03',regex=False)
S['n12']=S.groupby('ticker').i0.transform(lambda s: [((s<x)&(s>=x-252)).sum() for x in s])
L=S[S.dq>=3]
c=[x for x in S.columns if x.startswith('r')and '_' in x]
print((L.groupby('conv')[c].mean()*1e4).round(0))
L=L.assign(rep=np.minimum(L.n12,3)); print((L.groupby('rep')[c].agg('mean')*1e4).round(0), L.rep.value_counts())
print('--- dq==4 by rep'); M=S[S.dq==4].assign(rep=lambda d:np.minimum(d.n12,3)); print((M.groupby('rep')[c].mean()*1e4).round(0), M.rep.value_counts().sort_index().values)
print('--- rep>=2, dq>=3 by period'); L2=L[L.rep>=2]; print((L2.groupby(L2.y>=2018)[c].mean()*1e4).round(0), L2.groupby(L2.y>=2018).size().values)
print((L2.groupby('y').r6_20.median()*1e4).round(0).to_dict())
S.to_pickle('s302.pkl')
