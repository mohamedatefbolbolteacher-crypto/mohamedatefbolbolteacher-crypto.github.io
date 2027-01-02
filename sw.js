/* دار بلبل — service worker
   - الصفحة الأساسية والمساعد بيشتغلوا أوفلاين بعد أول زيارة
   - أي لينك خارجي بيعدي للشبكة على طول ومش بيتعامل هنا
   - كل نسخة جديدة ليها اسم كاش جديد، والقديم بيتشال، والتحديث بيوصل من غير تعليق
*/
const VERSION = 'db-20270102-131612';
const CACHE = 'dar-bolbol-' + VERSION;
const SHELL = [
  '/',
  '/index.html',
  '/manifest.webmanifest',
  '/icon-192.png',
  '/icon-512.png',
  '/apple-touch-icon.png',
  '/404.html',
  '/assets/style.v15.css',
  '/assets/webp/hero-teacher-880-72-e8bf0fa280.webp',
  '/assets/webp/logo-dar-bolbol-1100-72-ed6a6fe13c.webp'
];

self.addEventListener('install', (e) => {
  e.waitUntil((async () => {
    const c = await caches.open(CACHE);
    for (const u of SHELL) {
      try { await c.add(new Request(u, { cache: 'reload' })); } catch (err) { /* مش حرج */ }
    }
    await self.skipWaiting();
  })());
});

self.addEventListener('activate', (e) => {
  e.waitUntil((async () => {
    const keys = await caches.keys();
    await Promise.all(keys.filter(k => k.startsWith('dar-bolbol-') && k !== CACHE).map(k => caches.delete(k)));
    await self.clients.claim();
  })());
});

self.addEventListener('fetch', (event) => {
  const req = event.request;
  if (req.method !== 'GET') return;
  let url;
  try { url = new URL(req.url); } catch (e) { return; }

  // أي حاجة مش على نفس الموقع (درايف، يوتيوب، خطوط جوجل) بتعدي للشبكة زي ما هي
  if (url.origin !== self.location.origin) return;

  // فتح صفحة (تنقل): شبكة الأول، ولو مفيش نت نرجّع الصفحة المخزّنة
  if (req.mode === 'navigate') {
    event.respondWith((async () => {
      try {
        const fresh = await fetch(req);
        const c = await caches.open(CACHE);
        c.put('/index.html', fresh.clone());
        return fresh;
      } catch (err) {
        const c = await caches.open(CACHE);
        return (await c.match('/index.html')) || (await c.match('/')) || Response.error();
      }
    })());
    return;
  }

  // الأخبار: شبكة الأول دايماً عشان الملف يتقرا fresh
  if (url.pathname.indexOf('/data/') === 0) {
    event.respondWith((async () => {
      try {
        const fresh = await fetch(req, { cache: 'no-store' });
        const c = await caches.open(CACHE);
        c.put(req, fresh.clone());
        return fresh;
      } catch (err) {
        const c = await caches.open(CACHE);
        return (await c.match(req)) || Response.error();
      }
    })());
    return;
  }

  // ملفات الموقع: نرجّع الكاش فورًا وبنحدّثه في الخلفية (stale-while-revalidate)
  event.respondWith((async () => {
    const c = await caches.open(CACHE);
    const hit = await c.match(req);
    const net = fetch(req).then((res) => {
      if (res && res.status === 200 && res.type === 'basic') c.put(req, res.clone());
      return res;
    }).catch(() => null);
    if (hit) return hit;
    const res = await net;
    return res || Response.error();
  })());
});

self.addEventListener('message', (e) => {
  if (e.data === 'skip-waiting') self.skipWaiting();
});
