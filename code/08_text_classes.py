# PRE-SPECIFIED text classes (written before looking at returns), 2026-12-15
import pandas as pd,numpy as np,re,os
S=pd.read_pickle('s302.pkl'); S=S[S.dq>=2].copy()
P={
 'variable': r'(lowest|average)\s+(daily\s+)?(volume[- ]weighted average price|vwap|trading price|closing (bid )?price)[^.]{0,200}(conver|purchase price)|(conver|purchase price)[^.]{0,200}(\d{2}(\.\d+)?\s*%|percent)\s+of\s+the\s+(lowest|average)|variable conversion|alternate conversion price',
 'convert':  r'convertible (promissory )?note|convertible debenture|senior secured convertible|convertible preferred',
 'eline':    r'equity line|committed equity facility|standby equity purchase|equity purchase agreement|lincoln park|yorkville|white lion|keystone capital|b\. riley principal',
 'crypto':   r'bitcoin|ethereum|digital asset treasury|solana|cryptocurrenc',
 'pipe':     r'private placement|securities purchase agreement',
 'deal':     r'(merger|acquisition|acquire)[^.]{0,120}(consideration|issued)',
 'warrant':  r'warrants? to purchase',
 'prefund':  r'pre-funded warrant',
}
STRICT=r'equity line|committed equity (facility|purchase agreement)|standby equity purchase|lincoln park capital|yorkville advisors|white lion capital|keystone capital partners|b\. riley principal capital'
VSTRICT=r'(conver|purchase price)[^.]{0,250}(\d{2}(\.\d+)?\s*%|percent)\s+of\s+the\s+(lowest|lower of)|lowest\s+(daily\s+)?(volume[- ]weighted average price|vwap|trading price|closing (bid )?price)[^.]{0,250}(conver|purchase price)|variable conversion price|alternate conversion price'
rows=[]
for r in S.itertuples():
    f=f"txt/{r.accession}.txt"
    if not os.path.exists(f): continue
    t=open(f).read().lower()
    m=re.search(r'(?<![\w/])8-k(/a)?\s+1\s',t[:30000])
    if m: t=t[m.start():]   # drop SEC header (filer names, former names, addresses)
    d={k:int(bool(re.search(v,t))) for k,v in P.items()}
    d['eline_strict']=int(bool(re.search(STRICT,t)))  # added after false-positive audit
    d['variable_strict']=int(bool(re.search(VSTRICT,t)))  # added after false-positive audit
    rows.append({'accession':r.accession,**d})
T=pd.DataFrame(rows); S=S.merge(T,on='accession')
S['rep']=np.minimum(S.n12,3); S['r']=(S.r1_5+S.r6_20)*1e4
S.to_pickle('s302txt.pkl')
import sys
print('coverage',len(S)); print(S[list(P)].mean().round(3))
for k in []:
    g=S.groupby([S.y>=2018,k]).r.agg(['size','mean','median']).round(0); print(k); print(g)
