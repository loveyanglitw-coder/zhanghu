# 產生 data/funds.json：國內投信基金 + 境外基金的名稱清單，給帳務記錄簿的「基金名稱」搜尋用
# 國內：投信投顧公會每日淨值（金管會開放資料 dataset 11109）；境外：集保結算所 OpenAPI 3-2 境外基金基本資料
import json, csv, io, re, datetime, urllib.request, os

UA = {'User-Agent': 'Mozilla/5.0', 'Accept': '*/*'}
get = lambda u: urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=120).read()
now = datetime.datetime.utcnow() + datetime.timedelta(hours=8)
CUR = {'新台幣': 'TWD', '台幣': 'TWD', '新臺幣': 'TWD', '美元': 'USD', '歐元': 'EUR', '日圓': 'JPY', '日幣': 'JPY', '人民幣': 'CNY', '澳幣': 'AUD',
       '南非幣': 'ZAR', '英鎊': 'GBP', '紐幣': 'NZD', '紐西蘭幣': 'NZD', '港幣': 'HKD', '加幣': 'CAD', '加拿大幣': 'CAD', '新加坡幣': 'SGD', '瑞士法郎': 'CHF'}
clean = lambda s: re.sub(r'\s+', ' ', str(s or '').replace('\ufeff', '')).strip()
key = lambda r, name: next((v for k, v in r.items() if k.replace('\ufeff', '').strip() == name), '')

out, seen, n = [], set(), {'國內': 0, '境外': 0}

# 國內基金（排除在交易所上市買賣的 ETF，那些請用「股票」記）
try:
    t = get('https://www.sitca.org.tw/MemberK0000/F/03/nav.csv').decode('utf-8-sig', 'ignore')
    for r in csv.DictReader(io.StringIO(t)):
        nm, cur, cert = clean(key(r, '基金名稱')), clean(key(r, '幣別')).upper() or 'TWD', clean(key(r, '受益憑證代號'))
        if not nm or 'ETF' in nm.upper() or re.match(r'^\d', cert):
            continue
        if nm in seen:
            continue
        seen.add(nm); out.append([nm, cur, 0]); n['國內'] += 1
except Exception as e:
    print('國內基金抓不到：', e)

# 境外基金
try:
    for r in json.loads(get('https://openapi.tdcc.com.tw/v1/opendata/3-2').decode('utf-8-sig')):
        nm = clean(key(r, '基金名稱'))
        if not nm or nm in seen:
            continue
        c = clean(key(r, '計價幣別'))
        seen.add(nm); out.append([nm, CUR.get(c, c.upper()[:3] if c.isascii() else c), 1]); n['境外'] += 1
except Exception as e:
    print('境外基金抓不到：', e)

if len(out) < 1000:
    raise SystemExit(f'基金數量太少（{n}），不更新')
out.sort(key=lambda x: (x[2], x[0]))
os.makedirs('data', exist_ok=True)
json.dump({'date': now.date().isoformat(), 'n': n, 'f': out}, open('data/funds.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print('基金清單', n, '共', len(out), '檔')
