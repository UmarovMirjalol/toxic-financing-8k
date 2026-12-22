import json,os,pandas as pd
from concurrent.futures import ProcessPoolExecutor
D='data/'
KEEP={'8-K','NT 10-K','NT 10-Q','SC 13D','4','10-K','10-Q'}
def parse(path):
    out=[]
    try: j=json.load(open(path))
    except Exception: return out
    r=j['filings']['recent'] if 'filings' in j else j
    tick=(j.get('tickers') or [None])[0] if 'filings' in j else None
    cik=j.get('cik') if 'filings' in j else None
    for i,f in enumerate(r.get('form',[])):
        if f in KEEP:
            out.append((cik,tick,f,r['acceptanceDateTime'][i],r['filingDate'][i],r.get('items',['']*len(r['form']))[i],r['accessionNumber'][i]))
    return out
ps=[D+'sub/'+f for f in os.listdir(D+'sub')]+[D+'subold/'+f for f in os.listdir(D+'subold')]
with ProcessPoolExecutor(4) as ex: res=list(ex.map(parse,ps,chunksize=50))
rows=[x for r in res for x in r]
F=pd.DataFrame(rows,columns=['cik','ticker','form','acc','fdate','items','accession'])
# fill cik/ticker for subold rows via accession prefix? use accession -> filer cik in sub map
F['cik_acc']=F.accession.str[:10]
F=F.drop_duplicates('accession')
F.to_pickle('filings.pkl'); print(F.shape); print(F.groupby('form').size()); print(F.fdate.str[:4].value_counts().sort_index().to_dict())
