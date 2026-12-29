# 產生 data/fx.json：穩穩存 market.json 沒有的外幣匯率（目前是人民幣），給帳務記錄簿算外幣市值用
# 每個值是「1 單位外幣 = 多少台幣」；先試 stooq，再試 Yahoo
import json, csv, io, datetime, urllib.request, os

UA = {'User-Agent': 'Mozilla/5.0'}
get = lambda u: urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60).read().decode('utf-8', 'ignore')
now = datetime.datetime.utcnow() + datetime.timedelta(hours=8)
WANT = {'CNY': (3, 6)}   # 合理範圍，超出就當作抓錯


def stooq(c):
    r = list(csv.DictReader(io.StringIO(get(f'https://stooq.com/q/l/?s={c.lower()}twd&f=sd2t2c&h&e=csv'))))[0]
    return float(r['Close']), r.get('Date', '')


def yahoo(c):
    m = json.loads(get(f'https://query1.finance.yahoo.com/v8/finance/chart/{c}TWD%3DX?range=1d&interval=1d'))['chart']['result'][0]['meta']
    d = (datetime.datetime.utcfromtimestamp(m['regularMarketTime']) + datetime.timedelta(hours=8)).date().isoformat()
    return float(m['regularMarketPrice']), d


out = {}
dates = []
for c, (lo, hi) in WANT.items():
    errs = []
    for f in (stooq, yahoo):
        try:
            v, d = f(c)
            if not lo < v < hi:
                raise ValueError(f'數字異常 {v}')
            out[c] = round(v, 4)
            dates.append(d or now.date().isoformat())
            break
        except Exception as e:
            errs.append(f'{f.__name__}: {e}')
    if c not in out:
        print(c, '抓不到：', '；'.join(errs))
if not out:
    raise SystemExit('匯率全部抓不到')
out.update({'date': max(dates), 'src': '國際匯率（stooq / Yahoo）', 'updated': now.strftime('%Y-%m-%d %H:%M')})
os.makedirs('data', exist_ok=True)
try:
    old = json.load(open('data/fx.json', encoding='utf-8'))
except Exception:
    old = {}
if all(old.get(k) == out.get(k) for k in list(WANT) + ['date']):
    print('匯率沒變', out)
    raise SystemExit(0)
json.dump(out, open('data/fx.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print('匯率', out)
