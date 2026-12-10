// 帳務記錄簿：離線用的 Service Worker
// 網頁檔：先連網路拿最新版，沒網路時用上次存的；Firebase 程式庫與字型：用存好的（網址有版本號）
// Firebase 的資料連線（googleapis）不經過這裡，由 Firestore 自己的離線快取處理
const CACHE = 'zh-v1';
const SHELL = ['./', './index.html', './firebase-config.js', './manifest.json', './icon.svg', './me/', './me/index.html', './me/manifest.json'];

self.addEventListener('install', e => {
  e.waitUntil(caches.open(CACHE).then(c => Promise.all(SHELL.map(u => c.add(u).catch(() => {})))).then(() => self.skipWaiting()));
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
const networkFirst = async (req, fallback) => {
  try {
    const res = await fetch(req);
    if (res && res.ok) (await caches.open(CACHE)).put(req, res.clone());
    return res;
  } catch (err) {
    const hit = await caches.match(req, { ignoreSearch: true }) || (fallback && await caches.match(fallback));
    if (hit) return hit;
    throw err;
  }
};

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
