import json,os,re,pandas as pd,numpy as np
D='data/'
S=pd.read_pickle('s302txt.pkl'); S['toxic']=(S.variable|S.eline|S.prefund).astype(bool)
S=S[(S.dq>=3)&(S.y>=2018)].copy(); S['cikn']=S.cik.astype(int)
want=set(S.cikn); FORMS={'25','25-NSE','15-12B','15-12G','15-15D','15-12B/A','25/A'}
rows=[]
for sub in ['sub','subold']:
    for f in os.listdir(D+sub):
        m=re.search(r'(\d+)',f); c=int(m.group(1))
        if c not in want: continue
        try: j=json.load(open(D+sub+'/'+f))
        except Exception: continue
        r=j['filings']['recent'] if 'filings' in j else j
        for i,fm in enumerate(r.get('form',[])):
            if fm in FORMS: rows.append((c,fm,r['filingDate'][i]))
X=pd.DataFrame(rows,columns=['cikn','form','fd']).drop_duplicates(); X['fd']=pd.to_datetime(X.fd)
print(X.form.value_counts())
EX=pd.read_pickle('expivot.pkl'); dates=pd.to_datetime(EX.index)
S['d0']=dates[S.i0.values]; S['d20']=dates[np.minimum(S.i0.values+20,len(dates)-1)]; S['d60']=dates[np.minimum(S.i0.values+60,len(dates)-1)]
M=S.merge(X,on='cikn',how='left')
for w in ['d20','d60']:
    hit=M[(M.fd>M.d0)&(M.fd<=M[w])].groupby('accession').size()
    S[f'del_{w}']=S.accession.isin(hit.index)
print(S.groupby('toxic')[['del_d20','del_d60']].agg(['sum','mean']))
print('events with missing 20d return:',S.groupby('toxic').sh20.apply(lambda s:s.isna().sum()) if 'sh20' in S else '')
S.to_pickle('s302del.pkl')
