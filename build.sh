#!/bin/sh
# 產生個人版 me/：跟公開版同一份程式，只多了版本設定
set -e
mkdir -p me
sed -e 's#<link rel="manifest" href="manifest.json">#<link rel="manifest" href="manifest.json"><link rel="icon" href="../icon.svg">#' \
    -e 's#<script src="firebase-config.js"></script>#<script src="../firebase-config.js"></script><script>window.APP_EDITION="personal";window.OWNER_EMAILS=["loveyanglitw@gmail.com"];</script>#' \
    index.html > me/index.html
cat > me/manifest.json <<'J'
{"name":"帳務記錄簿・個人版","short_name":"帳務個人版","start_url":"./","scope":"./","display":"standalone","background_color":"#ffffff","theme_color":"#0f5c4d","icons":[{"src":"../icon.svg","sizes":"any","type":"image/svg+xml","purpose":"any"}]}
J
