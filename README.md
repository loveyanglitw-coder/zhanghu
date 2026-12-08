# 帳務記錄簿

- 公開版：https://loveyanglitw-coder.github.io/zhanghu/ — 任何人用 Email 與密碼註冊登入，每人一份自己的帳本（Firestore `ledger/{uid}`）。
- 個人版：https://loveyanglitw-coder.github.io/zhanghu/me/ — 只限擁有者帳號（Firestore `ledgerMe/{uid}`）。

Firebase 設定在 `firebase-config.js`（專案 xinglv-trip，與旅遊規劃 App 共用）。修改 `index.html` 後執行 `./build.sh` 產生個人版 `me/`。
