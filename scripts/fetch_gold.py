# 從臺灣銀行黃金牌價頁抓「黃金存摺 1 公克」新台幣牌價，產生 data/gold.json（給帳務記錄簿算黃金市值用）
# sell = 本行賣出（你買進的價格）、buy = 本行買進（你回售的價格，拿來算市值）
import json, re, html, datetime, urllib.request, os

URL = 'https://rate.bot.com.tw/gold?Lang=zh-TW'
req = urllib.request.Request(URL, headers={'User-Agent': 'Mozilla/5.0', 'Accept-Language': 'zh-TW'})
raw = urllib.request.urlopen(req, timeout=60).read().decode('utf-8', 'ignore')

text = re.sub(r'<script.*?</script>|<style.*?</style>', ' ', raw, flags=re.S | re.I)
text = html.unescape(re.sub(r'<[^>]+>', ' ', text))
text = re.sub(r'\s+', ' ', text)

start = text.find('黃金存摺')
if start < 0:
    i = text.find('公克')
    print('頁面長度', len(raw), '標題', re.findall(r'<title>(.*?)</title>', raw, re.S)[:1])
    print('公克附近：', text[max(0, i - 300):i + 300] if i >= 0 else text[:600])
    raise SystemExit('頁面找不到「黃金存摺」')
seg = text[start:]
m = re.search(r'1\s*公克(.{0,200})', seg)
if not m:
    raise SystemExit('找不到 1 公克牌價')
nums = [float(x.replace(',', '')) for x in re.findall(r'\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d{4,6}(?:\.\d+)?', m.group(1))]
nums = [n for n in nums if 500 <= n <= 100000]
if len(nums) < 2:
    raise SystemExit(f'牌價數字不足：{m.group(0)[:120]}')
sell, buy = nums[0], nums[1]
if sell < buy:
    sell, buy = buy, sell
if (sell - buy) / sell > 0.1:
    raise SystemExit(f'買賣價差異常：{sell} / {buy}')

t = re.search(r'掛牌時間\s*[:：]?\s*(\d{4})/(\d{1,2})/(\d{1,2})\s+(\d{1,2}:\d{2})', text)
now = datetime.datetime.utcnow() + datetime.timedelta(hours=8)
date = f'{t.group(1)}-{int(t.group(2)):02d}-{int(t.group(3)):02d}' if t else now.date().isoformat()
time = t.group(4) if t else ''

out = {'date': date, 'time': time, 'sell': sell, 'buy': buy, 'unit': '1 公克', 'currency': 'TWD',
       'src': '臺灣銀行黃金存摺牌價', 'updated': now.strftime('%Y-%m-%d %H:%M')}
os.makedirs('data', exist_ok=True)
old = None
try:
    old = json.load(open('data/gold.json', encoding='utf-8'))
except Exception:
    pass
if old and all(old.get(k) == out[k] for k in ('date', 'time', 'sell', 'buy')):
    print('牌價沒變', out)
    raise SystemExit(0)
with open('data/gold.json', 'w', encoding='utf-8') as f:
    json.dump(out, f, ensure_ascii=False, separators=(',', ':'))
print('黃金存摺', out)
