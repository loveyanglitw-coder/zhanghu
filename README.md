# 帳務記錄簿

- 公開版：https://loveyanglitw-coder.github.io/zhanghu/ — 任何人用 Email 與密碼註冊登入，每人一份自己的帳本（Firestore `ledger/{uid}`）。
- 個人版：https://loveyanglitw-coder.github.io/zhanghu/me/ — 只限擁有者帳號（Firestore `ledgerMe/{uid}`）。

跨帳本轉帳：同一筆轉帳在兩本帳本的 `txns` 用相同文件編號各存一筆（轉出那筆有 `toBook`，轉入那筆有 `fromBook`），修改或刪除任一筆會同步另一筆。

備忘錄：存在 `ledger/{uid}/memos`（個人版 `ledgerMe/{uid}/memos`），`book` 為空表示所有帳本都看得到。

基金名稱清單：GitHub Actions（`.github/workflows/funds.yml`）每週一抓國內投信基金（投信投顧公會每日淨值 CSV，排除上市 ETF）和境外基金（集保結算所 OpenAPI 3-2）的名稱與計價幣別，寫到 `data/funds.json`，給記一筆的基金名稱搜尋用。

黃金市值：GitHub Actions（`.github/workflows/gold.yml`）週一到週五 9:41、13:41、16:41 先試臺灣銀行「黃金存摺 1 公克」牌價；台銀會擋 GitHub 主機（Challenge Validation），擋住時改用國際金價（XAU/USD × 美元匯率 ÷ 31.1035）換算每公克並打 99 折（貼近台銀回售價），寫到 `data/gold.json`。App 用「克數 × 每克價格（台銀時用本行買進價）」算黃金市值與未實現損益，並標示價格來源。

Firebase 設定在 `firebase-config.js`（專案 xinglv-trip，與旅遊規劃 App 共用）。修改 `index.html` 後執行 `./build.sh` 產生個人版 `me/`。

# 打工人歷程（dagong/）

- 公開版：https://loveyanglitw-coder.github.io/zhanghu/dagong/ — 記錄特休（依勞基法第 38 條計算）與年度薪資、年終、績效獎金。任何人用 Email 與密碼註冊登入，每人一份自己的資料（Firestore `dagong/{uid}`，整份存在一個文件裡）。
- 與帳務記錄簿共用 `firebase-config.js`（專案 xinglv-trip）與登入帳號。
- 離線：`dagong/sw.js` 快取網頁（範圍只在 dagong/），Firestore 離線快取處理資料，離線時的修改會在恢復連線後自動同步。
- 從 Claude 版搬資料：Claude 版 → 設定 → 下載備份檔或複製轉移碼 → 這裡的 ⚙ 設定 → 匯入資料。

Firestore 規則需要加上：

```
match /dagong/{uid} {
  allow read, write: if request.auth != null && request.auth.uid == uid;
}
```
