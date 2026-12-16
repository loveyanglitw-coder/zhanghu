// 帳務記錄簿：離線用的 Service Worker
// 網頁檔：先連網路拿最新版，沒網路時用上次存的；Firebase 程式庫與字型：用存好的（網址有版本號）
// Firebase 的資料連線（googleapis）不經過這裡，由 Firestore 自己的離線快取處理
const CACHE = 'zh-v2';
const SHELL = ['./', './index.html', './firebase-config.js', './manifest.json', './icon.svg', './me/', './me/index.html', './me/manifest.json'];
// Firebase 程式庫一安裝就先存好，第一次在沒網路的地方打開也能載入
const FB = 'https://www.gstatic.com/firebasejs/10.12.2/';
const LIBS = ['firebase-app-compat.js', 'firebase-auth-compat.js', 'firebase-firestore-compat.js'].map(f => FB + f);
// 網路太慢（訊號很弱、連得上卻沒回應）時，等這麼久就改用存好的版本
const WAIT = 3000;

self.addEventListener('install', e => {
  e.waitUntil(caches.open(CACHE).then(async c => {
    const old = await caches.open('zh-v1');
    await Promise.all([...SHELL, ...LIBS].map(async u => {
      try { await c.add(u) } catch { const hit = await old.match(u, { ignoreSearch: true }); if (hit) await c.put(u, hit) }
    }));
  }).then(() => self.skipWaiting()));
});
self.addEventListener('activate', e => {
  e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k.startsWith('zh-') && k !== CACHE).map(k => caches.delete(k)))).then(() => self.clients.claim()));
});

const cacheFirst = async req => {
  const hit = await caches.match(req);
  if (hit) return hit;
  const res = await fetch(req);
  if (res && (res.ok || res.type === 'opaque')) (await caches.open(CACHE)).put(req, res.clone());
  return res;
};
const networkFirst = (req, fallback) => new Promise((resolve, reject) => {
  let done = false;
  const fromCache = async () => {
    if (done) return true;
    const hit = await caches.match(req, { ignoreSearch: true }) || (fallback && await caches.match(fallback));
    if (hit && !done) { done = true; resolve(hit); return true }
    return done;
  };
  // 網路先回來就用網路；連線失敗馬上改用存好的版本；網路很慢（訊號弱）等 WAIT 毫秒後也改用存好的版本
  fetch(req).then(async res => {
    if (res && res.ok) (await caches.open(CACHE)).put(req, res.clone()).catch(() => {});
    if (!done) { done = true; resolve(res) }
  }, async err => {
    if (!(await fromCache())) { done = true; reject(err) }
  });
  setTimeout(fromCache, WAIT);
});

self.addEventListener('fetch', e => {
  const req = e.request;
  if (req.method !== 'GET') return;
  const u = new URL(req.url);
  if (u.hostname === 'www.gstatic.com' || u.hostname === 'fonts.gstatic.com' || u.hostname === 'fonts.googleapis.com') {
    e.respondWith(cacheFirst(req));
    return;
  }
  if (u.origin === self.location.origin || u.hostname === 'raw.githubusercontent.com') {
    const fb = req.mode === 'navigate' ? (u.pathname.includes('/me/') ? './me/index.html' : './index.html') : null;
    e.respondWith(networkFirst(req, fb));
  }
  // 其他（Firebase 登入與資料庫連線等）不攔截
});
