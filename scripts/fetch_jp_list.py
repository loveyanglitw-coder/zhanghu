# 從日本交易所（JPX）下載東證上市公司一覽，產生 data/jp.json（日股代號與名稱，給記帳時搜尋用）
import json, datetime, urllib.request, io
import pandas as pd

URL = 'https://www.jpx.co.jp/markets/statistics-equities/misc/tvdivq0000001vg2-att/data_j.xls'
req = urllib.request.Request(URL, headers={'User-Agent': 'Mozilla/5.0'})
raw = urllib.request.urlopen(req, timeout=60).read()
df = pd.read_excel(io.BytesIO(raw), dtype=str)
code_col = [c for c in df.columns if 'コード' in c][0]
name_col = [c for c in df.columns if '銘柄名' in c][0]
mkt_col = [c for c in df.columns if '市場' in c][0]
keep = ('プライム', 'スタンダード', 'グロース', 'ETF', 'ETN', 'REIT')
rows = []
for _, r in df.iterrows():
    code, name, mkt = str(r[code_col]).strip(), str(r[name_col]).strip(), str(r[mkt_col])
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
