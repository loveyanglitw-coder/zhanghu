# 產生 data/gold.json：黃金每公克新台幣價格，給帳務記錄簿算黃金市值用
# 1. 先試臺灣銀行「黃金存摺 1 公克」牌價（sell=本行賣出、buy=本行買進，市值用 buy）
# 2. 台銀擋掉 GitHub 主機時，改用國際金價（XAU/USD）× 美元匯率 ÷ 31.1035 換算每公克
#    sell=換算價；buy=換算價打 99 折（貼近台銀回售價，市值用 buy）
import json, re, html, datetime, urllib.request, os, csv, io

UA = {'User-Agent': 'Mozilla/5.0', 'Accept-Language': 'zh-TW'}
get = lambda u: urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60).read().decode('utf-8', 'ignore')
now = datetime.datetime.utcnow() + datetime.timedelta(hours=8)
OZ = 31.1034768


def bot():
    raw = get('https://rate.bot.com.tw/gold?Lang=zh-TW')
    text = re.sub(r'<script.*?</script>|<style.*?</style>', ' ', raw, flags=re.S | re.I)
    text = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', text)))
    start = text.find('黃金存摺')
    if start < 0:
        raise ValueError('台銀頁面沒有牌價（' + ''.join(re.findall(r'<title>(.*?)</title>', raw, re.S)[:1]).strip() + '）')
    m = re.search(r'1\s*公克(.{0,200})', text[start:])
    nums = [float(x.replace(',', '')) for x in re.findall(r'\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d{4,6}(?:\.\d+)?', m.group(1) if m else '')]
    nums = [n for n in nums if 500 <= n <= 100000]
    if len(nums) < 2:
        raise ValueError('台銀牌價數字不足')
    sell, buy = max(nums[:2]), min(nums[:2])
    if (sell - buy) / sell > 0.1:
        raise ValueError(f'台銀買賣價差異常 {sell}/{buy}')
    t = re.search(r'掛牌時間\s*[:：]?\s*(\d{4})/(\d{1,2})/(\d{1,2})\s+(\d{1,2}:\d{2})', text)
    date = f'{t.group(1)}-{int(t.group(2)):02d}-{int(t.group(3)):02d}' if t else now.date().isoformat()
    return {'date': date, 'time': t.group(4) if t else '', 'sell': sell, 'buy': buy, 'src': '臺灣銀行黃金存摺牌價'}


def stooq(sym):
    rows = list(csv.DictReader(io.StringIO(get(f'https://stooq.com/q/l/?s={sym}&f=sd2t2c&h&e=csv'))))
    r = rows[0]
    c = float(r['Close'])
    return c, r.get('Date', ''), r.get('Time', '')


def yahoo(sym):
    j = json.loads(get(f'https://query1.finance.yahoo.com/v8/finance/chart/{sym}?range=1d&interval=1d'))
    m = j['chart']['result'][0]['meta']
    ts = datetime.datetime.utcfromtimestamp(m['regularMarketTime']) + datetime.timedelta(hours=8)
    return float(m['regularMarketPrice']), ts.date().isoformat(), ts.strftime('%H:%M')


def intl():
    errs = []
    for name, fx in (('stooq', lambda: (stooq('xauusd'), stooq('usdtwd'))), ('yahoo', lambda: (yahoo('GC%3DF'), yahoo('TWD%3DX')))):
        try:
            (xau, d, tm), (usd, _, _) = fx()
            if not (500 < xau < 20000 and 20 < usd < 50):
                raise ValueError(f'數字異常 {xau} {usd}')
            g = round(xau * usd / OZ, 1)
            return {'date': d or now.date().isoformat(), 'time': tm[:5] if tm else '', 'sell': g, 'buy': round(g * 0.99, 1), 'disc': 0.99,
                    'src': f'國際金價換算（XAU/USD {xau:g} × 匯率 {usd:g} ÷ 31.1035）', 'intl': True}
        except Exception as e:
            errs.append(f'{name}: {e}')
    raise SystemExit('國際金價也抓不到：' + '；'.join(errs))


try:
    out = bot()
except Exception as e:
    print('台銀失敗，改用國際金價：', e)
    out = intl()
out.update({'unit': '1 公克', 'currency': 'TWD', 'updated': now.strftime('%Y-%m-%d %H:%M')})

os.makedirs('data', exist_ok=True)
try:
    old = json.load(open('data/gold.json', encoding='utf-8'))
except Exception:
    old = None
if old and all(old.get(k) == out.get(k) for k in ('date', 'time', 'sell', 'buy', 'src')):
    print('牌價沒變', out)
    raise SystemExit(0)
with open('data/gold.json', 'w', encoding='utf-8') as f:
    json.dump(out, f, ensure_ascii=False, separators=(',', ':'))
print('黃金', out)
