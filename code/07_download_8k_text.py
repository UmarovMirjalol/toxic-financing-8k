import pandas as pd,requests,re,os,time,threading,html
from concurrent.futures import ThreadPoolExecutor
S=pd.read_pickle('s302.pkl'); S=S[S.dq>=2]
H={'User-Agent':'academic-research-script contact@example.org'}
lock=threading.Lock(); last=[0.0]
def get(row):
    out=f"txt/{row.accession}.txt"
    if os.path.exists(out): return
    with lock:
        w=0.13-(time.time()-last[0])
        if w>0: time.sleep(w)
        last[0]=time.time()
    url=f"https://www.sec.gov/Archives/edgar/data/{int(row.cik)}/{row.accession.replace('-','')}/{row.accession}.txt"
    try:
        r=requests.get(url,headers=H,stream=True,timeout=30); buf=b''
        for ch in r.iter_content(65536):
            buf+=ch
            if len(buf)>2_000_000: break
        r.close()
        if r.status_code!=200: return
        t=buf.decode('latin1')
        t=re.sub(r'<DOCUMENT>\s*<TYPE>(GRAPHIC|ZIP|EXCEL|XML|JSON|PDF)[\s\S]*?</DOCUMENT>','',t)
        t=re.sub(r'begin 644[\s\S]*?\nend','',t)
        t=html.unescape(re.sub(r'<[^>]+>',' ',t)); t=re.sub(r'\s+',' ',t)
        open(out,'w').write(t[:400000])
    except Exception as e: pass
with ThreadPoolExecutor(4) as ex: list(ex.map(get,[r for r in S.itertuples()]))
print('done',len(os.listdir('txt')))
