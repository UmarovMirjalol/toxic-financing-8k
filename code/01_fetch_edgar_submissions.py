# usage: fetch.py listfile url_template outdir   (rate-limited, resumable)
import sys,os,time,urllib.request
lst,tmpl,out=sys.argv[1:4]; rate=float(sys.argv[4]) if len(sys.argv)>4 else 8
UA={'User-Agent':'academic-research-script contact@example.org','Accept-Encoding':'identity'}
keys=[l.strip() for l in open(lst) if l.strip()]
os.makedirs(out,exist_ok=True); last=0; bad=0
for i,k in enumerate(keys):
    fn=os.path.join(out,k.replace('/','_')+'.json')
    if os.path.exists(fn): continue
    url=tmpl.format(k=k,cik10=k.zfill(10) if k.isdigit() else k)
    for att in range(4):
        dt=time.time()-last
        if dt<1/rate: time.sleep(1/rate-dt)
        last=time.time()
        try:
            r=urllib.request.urlopen(urllib.request.Request(url,headers=UA),timeout=30)
            open(fn,'wb').write(r.read()); break
        except urllib.error.HTTPError as e:
            if e.code==404: open(fn,'w').write('{}'); break
            if e.code==429: time.sleep(5*(att+1))
            else: time.sleep(1)
        except Exception: time.sleep(2)
    else: bad+=1
    if i%500==0: print(i,len(keys),bad,flush=True)
print('done',bad)
