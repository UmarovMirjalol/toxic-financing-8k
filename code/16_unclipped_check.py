import pandas as pd,numpy as np
S=pd.read_pickle('s302txt.pkl'); EX=pd.read_pickle('expivot.pkl')
P=pd.read_pickle('px.pkl'); A=P.pivot(index='date',columns='t',values='a').reindex(index=EX.index,columns=EX.columns).values
spy=A[:,list(EX.columns).index('SPY')]
S['toxic']=(S.variable|S.eline|S.prefund).astype(bool); S['serial']=S.rep>=2
i=S.i0.values; c=S.ci.values
def bh(k): 
    a0=A[i,c]; a1=A[np.minimum(i+k,len(A)-1),c]; return a1/a0-1, spy[np.minimum(i+k,len(A)-1)]/spy[i]-1
S['bh20'],S['spy20']=bh(20)
R=np.diff(A,axis=0)/A[:-1]
S['maxup']=[np.nanmax(R[a:a+20,b]) if np.isfinite(R[a:a+20,b]).any() else np.nan for a,b in zip(i,c)]
S['maxdn']=[np.nanmin(R[a:a+20,b]) if np.isfinite(R[a:a+20,b]).any() else np.nan for a,b in zip(i,c)]
X=S[(S.dq>=3)&(S.y>=2018)].dropna(subset=['bh20'])
for nm,m in [('toxic',X.toxic),('serial',X.serial),('other',~X.toxic&~X.serial)]:
    Z=X[m]; sh=-(Z.bh20-Z.spy20)
    print(f"{nm:7s} n={len(Z)} buy&hold short-minus-SPY 20d: mean={sh.mean()*100:6.1f}% median={sh.median()*100:6.1f}% win={(sh>0).mean():.2f} worst={sh.min()*100:7.0f}%  days<-50%:{(Z.maxdn<-.5).sum()} days>+50%:{(Z.maxup>.5).sum()}")
    zz=Z[(Z.maxdn>-.5)]; s2=-(zz.bh20-zz.spy20); print(f"        excl windows with a -50% day: n={len(zz)} mean={s2.mean()*100:6.1f}% median={s2.median()*100:6.1f}%")
# inspect biggest drops in toxic
Z=X[X.toxic].sort_values('maxdn').head(12); print(Z[['ticker','d','maxdn','bh20']].to_string())
