import requests,time,json,pandas as pd
H={'User-Agent':'academic-research-script contact@example.org'}
terms=['"pre-funded warrant"','"equity line"','"committed equity facility"','"standby equity purchase"']
rows=[]
for t in terms:
    for y in range(2018,2027):
        for q in [('01-01','06-30'),('07-01','12-31')]:
            frm=0
            while True:
                u='https://efts.sec.gov/LATEST/search-index'
                p={'q':t,'forms':'8-K','dateRange':'custom','startdt':f'{y}-{q[0]}','enddt':f'{y}-{q[1]}','from':frm}
                for k in range(4):
                    try:
                        r=requests.get(u,params=p,headers=H,timeout=40)
                        if r.ok: break
                    except Exception: pass
                    time.sleep(2)
                j=r.json()['hits']; hs=j['hits']
                for h in hs:
                    s=h['_source']; rows.append((t,s['adsh'],s['ciks'][0],s['file_date'],','.join(s.get('items') or []),s['display_names'][0]))
                frm+=100; time.sleep(0.15)
                if frm>=min(j['total']['value'],10000) or not hs: break
        print(t,y,len(rows),flush=True)
D=pd.DataFrame(rows,columns=['term','adsh','cik','fdate','items','name']).drop_duplicates(['term','adsh'])
D.to_pickle('efts.pkl'); print(len(D))
