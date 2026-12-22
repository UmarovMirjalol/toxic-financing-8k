import pandas as pd,glob,zipfile,io
out=[]
for f in sorted(glob.glob('ftd/*.zip')):
    try:
        z=zipfile.ZipFile(f); b=z.read(z.namelist()[0])
        d=pd.read_csv(io.BytesIO(b),sep='|',dtype=str,encoding='latin1',on_bad_lines='skip')
        d.columns=[c.strip().upper() for c in d.columns]
        d=d[['SETTLEMENT DATE','SYMBOL','QUANTITY (FAILS)']]; d.columns=['sd','t','q']
        out.append(d)
    except Exception as e: print(f,e)
D=pd.concat(out); D['q']=pd.to_numeric(D.q,errors='coerce'); D=D.dropna()
D['date']=pd.to_datetime(D.sd,format='%Y%m%d',errors='coerce').dt.strftime('%Y-%m-%d'); D=D.dropna(subset=['date'])
D=D.groupby(['date','t']).q.sum().reset_index(); D.to_pickle('ftd.pkl'); print(len(D),D.date.min(),D.date.max())
