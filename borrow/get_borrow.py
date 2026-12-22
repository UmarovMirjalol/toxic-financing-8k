# Запуск на своём компьютере:  python get_borrow.py
# Нужен Python 3 и пакет requests (pip install requests).
# Скачивает историю ставок займа IBKR с iborrowdesk.com для тикеров из toxic_events.csv
# и сохраняет borrow_raw.csv. Пришли этот файл обратно.
import csv, json, time, requests
tick = sorted({r['ticker'] for r in csv.DictReader(open('toxic_events.csv'))})
H = {'User-Agent': 'Mozilla/5.0', 'Accept': 'application/json'}
out = open('borrow_raw.csv', 'w', newline=''); w = csv.writer(out)
w.writerow(['ticker', 'time', 'fee', 'rebate', 'available'])
for i, t in enumerate(tick):
    try:
        r = requests.get(f'https://iborrowdesk.com/api/ticker/{t}', headers=H, timeout=30)
        if r.ok:
            j = r.json()
            for k in ('daily', 'real_time'):
                for d in j.get(k, []) or []:
                    w.writerow([t, d.get('time') or d.get('date'), d.get('fee'), d.get('rebate'), d.get('available')])
        print(i + 1, len(tick), t, r.status_code)
    except Exception as e:
        print(t, 'error', e)
    time.sleep(1.0)
out.close(); print('done -> borrow_raw.csv')
