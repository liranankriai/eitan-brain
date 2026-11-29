// שומר את קבצי האפליקציה בטלפון כדי שתעבוד גם בלי אינטרנט.
// כשמעדכנים שאלות, מעלים את מספר הגרסה כאן.
const CACHE = 'eitan-v3';
const FILES = ['./', 'index.html', 'questions.js', 'manifest.json', 'icon-192.png', 'icon-512.png', 'icon-180.png'];

self.addEventListener('install', e => {
  e.waitUntil(caches.open(CACHE).then(c => c.addAll(FILES)));
  self.skipWaiting();
});

self.addEventListener('activate', e => {
  e.waitUntil(caches.keys().then(keys => Promise.all(keys.filter(k => k !== CACHE).map(k => caches.delete(k)))));
  self.clients.claim();
});

// קודם מנסים מהאינטרנט (כדי לקבל עדכונים), ואם אין חיבור משתמשים בעותק השמור
self.addEventListener('fetch', e => {
  if (e.request.method !== 'GET') return;
  e.respondWith(
    fetch(e.request).then(res => {
      const copy = res.clone();
      caches.open(CACHE).then(c => c.put(e.request, copy)).catch(() => {});
      return res;
    }).catch(() => caches.match(e.request))
  );
});
