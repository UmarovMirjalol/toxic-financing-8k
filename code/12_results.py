import pandas as pd,numpy as np,json,statsmodels.api as sm
OUT='out/'
S=pd.read_pickle('s302txt.pkl'); EX=pd.read_pickle('expivot.pkl'); dates=EX.index; tick=list(EX.columns)
P=pd.read_pickle('px.pkl'); A=P.pivot(index='date',columns='t',values='a').reindex(index=dates,columns=tick).values
R=np.full(A.shape,np.nan); R[1:]=A[1:]/A[:-1]-1; R[np.abs(R)>3]=np.nan
ex=EX.values.copy(); ex[np.abs(ex)>3]=np.nan
si=tick.index('SPY'); spy=R[:,si]; T,N=R.shape
hm=S.acc.dt.hour*60+S.acc.dt.minute; S['late']=(hm>=945)&(hm<960); S['i0']=S.i0+S.late.astype(int)
res_late=int(S.late.sum())
S['toxic_orig']=(S.variable|S.eline|S.prefund).astype(bool)
S['toxic']=((S.variable_strict==1)|(S.eline_strict==1)|(S.prefund==1)); S['serial']=S.rep>=2
S['cls']=np.where(S.toxic,'toxic',np.where(S.serial,'serial','other'))
S['period']=np.where(S.y>=2018,'2018-26','2010-17')
res={}
# ---------- event level buy&hold short minus SPY
def bh(i,c,a,b):
    i=np.asarray(i); c=np.asarray(c); ia=np.minimum(i+a,T-1); ib=np.minimum(i+b,T-1)
    s=A[ib,c]/A[ia,c]-1; m=A[ib,si]/A[ia,si]-1; ok=(i+b<T)
    return np.where(ok,-(s-m),np.nan)
for H in [5,10,20,40,60]: S[f'sh{H}']=bh(S.i0,S.ci,0,H)
S['sh20d1']=bh(S.i0,S.ci,1,21)  # one-day delayed entry
def stats(v):
    v=pd.Series(v).dropna(); return dict(n=int(len(v)),mean=float(v.mean()*100),median=float(v.median()*100),win=float((v>0).mean()),t=float(v.mean()/v.std()*np.sqrt(len(v))))
L=S[S.dq>=3]
T2={}
for per in ['2010-17','2018-26']:
    for cl in ['toxic','serial','other','all']:
        Z=L[(L.period==per)&((L.cls==cl)|(cl=='all'))]; T2[f'{per}|{cl}']=stats(Z.sh20)
    for k in ['variable_strict','eline_strict','prefund','variable','eline','convert','warrant','pipe','deal','crypto']:
        Z=L[(L.period==per)&(L[k]==1)]; T2[f'{per}|class:{k}']=stats(Z.sh20)
res['T2']=T2
# counts by year
res['T1']=L.groupby('y').agg(all=('cls','size'),toxic=('toxic','sum'),serial=('serial','sum')).astype(int).reset_index().to_dict('records')
# ---------- CAR vs size bucket
def car(Z,a,b):
    out=[]
    for i,c in zip(Z.i0,Z.ci):
        blk=ex[i+a:i+b+1,c] if i+b<T else np.array([np.nan])
        out.append(np.nansum(blk) if np.isfinite(blk).sum()>=(b-a+1)*.8 else np.nan)
    return np.array(out)
T3={}
LL=L[L.period=='2018-26']
for cl in ['toxic','serial','other']:
    Z=LL[LL.cls==cl]
    for a,b in [(0,0),(1,5),(6,20),(21,60)]:
        v=pd.Series(car(Z,a,b)).dropna(); T3[f'{cl}|[{a},{b}]']=dict(mean=float(v.mean()*1e4),t=float(v.mean()/v.std()*np.sqrt(len(v))),n=int(len(v)))
res['T3']=T3
# CAR paths for figure
paths={}
for cl in ['toxic','serial','other']:
    Z=LL[LL.cls==cl]; M=[]
    for i,c in zip(Z.i0,Z.ci):
        if i+60<T and i-5>=0: M.append(np.nan_to_num(ex[i-5:i+61,c]))
    paths[cl]=list(np.cumsum(np.mean(M,0))*100)
res['paths']=paths
# ---------- portfolios
def port(Z,H=20,delay=0,cap=None):
    W=np.zeros((T,N)); opens=np.zeros(T)
    for i,c in zip(Z.i0,Z.ci):
        s=i+1+delay; W[s:min(s+H,T),c]+=1; 
        if s<T: opens[s]+=1
    W=np.where(np.isfinite(R),W,0); n=W.sum(1)
    w=W/np.maximum(n, cap if cap else 1)[:,None]
    stk=np.nansum(w*np.nan_to_num(R),1); expo=w.sum(1)
    p=pd.Series(expo*spy-stk,index=dates); act=pd.Series(n>0,index=dates)
    return p[act],pd.Series(expo,index=dates)[act],pd.Series(n,index=dates)[act]
def perf(p,expo,H=20,cost=20,borrow=0.10):
    net=p-expo*(2*cost/1e4/H+borrow/252)
    cum=(1+net).cumprod(); 
    return dict(ann=float(net.mean()*252*100),vol=float(net.std()*np.sqrt(252)*100),sr=float(net.mean()/net.std()*np.sqrt(252)),
                mdd=float((cum/cum.cummax()-1).min()*100),days=int(len(net)),t=float(net.mean()/net.std()*np.sqrt(len(net)))),net
T5={}; nets={}
base=L[(L.toxic)&(L.y>=2018)]
for cap in [None,10]:
    p,e,n=port(base,cap=cap)
    for cost,b in [(0,0),(20,.10),(20,.30),(30,1.0)]:
        r,net=perf(p,e,cost=cost,borrow=b); T5[f'cap{cap}|c{cost}|b{int(b*100)}']=r
        if cost==20 and b==.10: nets[f'cap{cap}']=net
    T5[f'cap{cap}|avgN']=float(n.mean()); T5[f'cap{cap}|avgexpo']=float(e.mean())
    T5[f'cap{cap}|byyear']=p.groupby(p.index.str[:4]).agg(lambda x:x.mean()*252*100).round(1).to_dict()
# breakeven borrow (cap None) at cost 20
p,e,n=port(base); g=(p-e*2*20/1e4/20).mean(); T5['breakeven_borrow']=float(g/(e.mean()/252))
res['T5']=T5
# robustness grid (cap10, cost20, borrow10)
T6={}
def rob(nm,Z,H=20,delay=0):
    p,e,n=port(Z,H=H,delay=delay,cap=10); r,_=perf(p,e,H=H); r['avgN']=float(n.mean()); T6[nm]=r
for H in [5,10,40,60]: rob(f'hold {H}d',base,H=H)
rob('entry delayed 1 day',base,delay=1)
rob('liquidity dq>=2',S[(S.toxic)&(S.y>=2018)&(S.dq>=2)])
rob('liquidity dq>=4',S[(S.toxic)&(S.y>=2018)&(S.dq>=4)])
rob('ex crypto mentions',base[base.crypto==0])
rob('variable only',L[(L.variable_strict==1)&(L.y>=2018)]); rob('equity line only',L[(L.eline_strict==1)&(L.y>=2018)]); rob('pre-funded only',L[(L.prefund==1)&(L.y>=2018)])
rob('2018-2022',base[base.y<=2022]); rob('2023-2026',base[base.y>=2023])
rob('non-toxic serial',L[(L.cls=='serial')&(L.y>=2018)]); rob('non-toxic non-serial (placebo)',L[(L.cls=='other')&(L.y>=2018)])
rob('original pre-specified patterns',L[(L.y>=2018)&L.toxic_orig])
rob('toxic 2010-17',L[(L.toxic)&(L.y<=2017)])
res['T6']=T6
# ---------- factor regression (cap10 net)
ff=pd.read_csv('ff/F-F_Research_Data_5_Factors_2x3_daily.csv',skiprows=3,index_col=0); ff=ff[pd.to_numeric(ff.index,errors='coerce').notna()]
mo=pd.read_csv('ff/F-F_Momentum_Factor_daily.csv',skiprows=13,index_col=0); mo=mo[pd.to_numeric(mo.index,errors='coerce').notna()]
ff=ff.join(mo).astype(float)/100; ff.index=pd.to_datetime(ff.index.astype(str).str.strip(),format='%Y%m%d').strftime('%Y-%m-%d'); ff.columns=[c.strip() for c in ff.columns]
for k,net in nets.items():
    d=pd.concat([net.rename('y'),ff],axis=1,join='inner')
    X=sm.add_constant(d[['Mkt-RF','SMB','HML','RMW','CMA','Mom']]); m=sm.OLS(d.y,X).fit(cov_type='HAC',cov_kwds={'maxlags':20})
    res[f'FF_{k}']=dict(alpha_ann=float(m.params['const']*252*100),t=float(m.tvalues['const']),betas={c:float(m.params[c]) for c in X.columns[1:]},tb={c:float(m.tvalues[c]) for c in X.columns[1:]},r2=float(m.rsquared),n=int(len(d)))
# ---------- regression with controls (adds toxic to earlier spec)
import statsmodels.formula.api as smf
K=pd.read_pickle('feat.pkl'); K=K[K.dq>=3].replace([np.inf,-np.inf],np.nan)
K=K.merge(S[['ticker','i0','toxic']].drop_duplicates(['ticker','i0']),on=['ticker','i0'],how='left'); K['toxic']=K.toxic.fillna(False).astype(int)
K['iss']=K.iss.clip(-1,2); K['serial']=(K.is302&(K.n302>=2)&(K.toxic==0)).astype(int); K['p302']=K.is302.astype(int)
K['lnk']=np.log1p(K.n8k); K['ftdh']=(K.ftd>=10).astype(int); K['y20']*=1e4; K['mo']=K.dt.dt.strftime('%Y%m')
D=K[K.dt.dt.year>=2018].dropna(subset=['y20','mom','rev','ldv','iss','r0'])
m=smf.ols('y20 ~ p302 + serial + toxic + mom + rev + ldv + iss + lnk + ftdh + r0',D).fit(cov_type='cluster',cov_kwds={'groups':D.mo})
res['REG']=dict(n=int(m.nobs),params={k:float(v) for k,v in m.params.items()},t={k:float(v) for k,v in m.tvalues.items()},r2=float(m.rsquared))

# ---------- capacity: position = min(K/max(N,10), 5% of 20d ADV)
DVp=pd.read_pickle('ret.pkl').pivot(index='date',columns='t',values='dv').reindex(index=dates,columns=tick).values
adv=np.array([DVp[i,c] for i,c in zip(base.i0,base.ci)])
res['ADV']=dict(median=float(np.nanmedian(adv)),p25=float(np.nanpercentile(adv,25)),p75=float(np.nanpercentile(adv,75)),n=int(np.isfinite(adv).sum()))
CAPR={}
for K in [1e6,2.5e6,5e6,1e7,2.5e7,5e7,1e8]:
    W=np.zeros((T,N)); L5=np.zeros((T,N))
    for (i,c),a in zip(zip(base.i0,base.ci),adv):
        W[i+1:min(i+21,T),c]+=1; L5[i+1:min(i+21,T),c]=np.where(np.isfinite(a),0.05*a,0)
    W=np.where(np.isfinite(R),W,0); n=W.sum(1)
    dol=np.minimum(W*(K/np.maximum(n,10))[:,None],L5*(W>0))
    w=dol/K; expo=w.sum(1); act=n>0
    p=pd.Series(expo*spy-np.nansum(w*np.nan_to_num(R),1),index=dates)[act]; e=pd.Series(expo,index=dates)[act]
    r_,_=perf(p,e); r_['avgexpo']=float(e.mean()); r_['avg_dollars']=float(e.mean()*K); CAPR[f'{K/1e6:g}m']=r_
res['CAPACITY']=CAPR
res['late_events_shifted']=res_late
json.dump(res,open(OUT+'results.json','w'),indent=1)
nets['capNone'].to_csv(OUT+'daily_net_uncapped.csv'); nets['cap10'].to_csv(OUT+'daily_net_cap10.csv')
S[['ticker','cik','accession','acc','d','i0','dq','y','cls','toxic_orig','variable_strict','eline_strict','variable','eline','prefund','convert','warrant','pipe','deal','crypto','n12','sh20']].to_csv(OUT+'events.csv',index=False)
print(json.dumps(res['CAPACITY'],indent=0)); print(res['ADV'],res['late_events_shifted']); print({k:(round(v['n']),round(v['mean'],1),round(v['median'],1),round(v['win'],2)) for k,v in res['T2'].items() if '2018' in k}); print({k:(round(v['sr'],2),round(v['ann'],1)) for k,v in res['T5'].items() if isinstance(v,dict) and 'sr' in v}); print({k:(round(v['sr'],2),round(v['ann'],1)) for k,v in res['T6'].items()}); print(res['FF_cap10']); print(res['FF_capNone']); print(res['REG'])
