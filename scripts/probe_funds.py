# 暫時用：測試基金清單來源能不能抓、欄位長什麼樣
import json, urllib.request, io, csv
UA = {'User-Agent': 'Mozilla/5.0', 'Accept': '*/*'}
def get(u):
    r = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=90)
    return r.read(), r.headers.get('Content-Type')
for u in ['https://openapi.tdcc.com.tw/v1/opendata/3-2', 'https://openapi.tdcc.com.tw/v1/opendata/3-4']:
    try:
        b, ct = get(u); print('==', u, len(b), ct)
        j = json.loads(b.decode('utf-8-sig')); print('筆數', len(j)); print(json.dumps(j[:2], ensure_ascii=False)[:1500])
    except Exception as e:
        print('==', u, '失敗', e)
u = 'https://www.sitca.org.tw/MemberK0000/F/03/nav.csv'
try:
    b, ct = get(u); print('==', u, len(b), ct)
    for enc in ('utf-8-sig', 'cp950', 'big5hkscs'):
        try:
            t = b.decode(enc); print('編碼', enc); break
        except Exception: pass
    rows = list(csv.reader(io.StringIO(t))); print('列數', len(rows)); [print(r) for r in rows[:4]]
except Exception as e:
    print('==', u, '失敗', e)
