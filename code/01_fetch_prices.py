# Download Yahoo daily OHLC/adjclose for tickers; resumable.  usage: fetch_px.py tickers.txt outdir
import sys, os, time, json, urllib.request
lst, out = sys.argv[1:3]
UA = {'User-Agent': 'Mozilla/5.0'}
os.makedirs(out, exist_ok=True)
keys = [l.strip() for l in open(lst) if l.strip()]
p1, p2 = 1230768000, int(time.time())  # 2009-01-01 .. now
bad = 0
for i, k in enumerate(keys):
    fn = os.path.join(out, k.replace('/', '_') + '.json')
    if os.path.exists(fn):
        continue
    sym = k.replace('.', '-')
    url = f'https://query1.finance.yahoo.com/v8/finance/chart/{sym}?period1={p1}&period2={p2}&interval=1d&events=split,div'
    for att in range(4):
        try:
            r = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30)
            open(fn, 'wb').write(r.read()); break
        except urllib.error.HTTPError as e:
            if e.code == 404:
                open(fn, 'w').write('{}'); break
            time.sleep(3 * (att + 1))
        except Exception:
            time.sleep(2)
    else:
        bad += 1
    time.sleep(0.25)
    if i % 500 == 0:
        print(i, len(keys), bad, flush=True)
print('done', bad)
