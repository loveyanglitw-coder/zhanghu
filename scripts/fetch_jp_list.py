# 從日本交易所（JPX）下載東證上市公司一覽，產生 data/jp.json（日股代號與名稱，給記帳時搜尋用）
import json, datetime, urllib.request, urllib.parse, io, re, unicodedata
import pandas as pd

PAGE = 'https://www.jpx.co.jp/markets/statistics-equities/misc/01.html'
UA = {'User-Agent': 'Mozilla/5.0'}
get = lambda u: urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60).read()
# 檔名可能改成 .xls 或 .xlsx，從頁面找出目前的連結
html = get(PAGE).decode('utf-8', 'ignore')
m = re.search(r'href="([^"]*data_j\.xlsx?)"', html)
if not m:
    raise SystemExit('找不到 data_j 下載連結')
URL = urllib.parse.urljoin(PAGE, m.group(1))
print('下載', URL)
raw = get(URL)
df = pd.read_excel(io.BytesIO(raw), dtype=str)
code_col = [c for c in df.columns if 'コード' in c][0]
name_col = [c for c in df.columns if '銘柄名' in c][0]
mkt_col = [c for c in df.columns if '市場' in c][0]
keep = ('プライム', 'スタンダード', 'グロース', 'ETF', 'ETN', 'REIT')
rows = []
for _, r in df.iterrows():
    code, name, mkt = str(r[code_col]).strip(), unicodedata.normalize('NFKC', str(r[name_col])).strip(), str(r[mkt_col])
    if not code or code == 'nan' or not any(k in mkt for k in keep):
        continue
    kind = 'ETF' if ('ETF' in mkt or 'ETN' in mkt) else 'REIT' if 'REIT' in mkt else ''
    rows.append([code.upper() + '.T', name, kind])
rows.sort()
if len(rows) < 3000:
    raise SystemExit(f'筆數異常：{len(rows)}')
out = {'updated': datetime.date.today().isoformat(), 'source': 'JPX 東証上場銘柄一覧', 'list': rows}
with open('data/jp.json', 'w', encoding='utf-8') as f:
    json.dump(out, f, ensure_ascii=False, separators=(',', ':'))
print('日股', len(rows), '檔')
