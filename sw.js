/* Intervals service worker.
   Bump VERSION whenever the app shell changes (index.html, icons, this file), and keep APP_VERSION in index.html in step.
   A new VERSION makes a new shell cache; the old one is deleted on activate. */
const VERSION = "1.7.8";
const PRECACHE = ["./", "index.html", "icon.svg", "icon-192.png", "icon-512.png", "icon-maskable-512.png", "apple-touch-icon.png", "badge-96.png", "maplibre-gl.js", "maplibre-gl.css"];
const FONTS = "https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@62..125,400..900&display=swap";
const SHELL = "intervals-shell-" + VERSION, RUNTIME = "intervals-runtime", TILES = "intervals-tiles", TILE_CAP = 300;
const MOVES = "intervals-moves";   // move demonstrations (moves/*.webp, moves/*.mp4): cached the first time they are fetched, kept across versions

self.addEventListener("install", (e) => {
  // Fonts are best effort: a failed stylesheet fetch must not block the install.
  // The new worker waits until the page asks it to take over (see the "skipWaiting" message).
  e.waitUntil(Promise.all([
    caches.open(SHELL).then((c) => c.addAll(PRECACHE)),
    caches.open(RUNTIME).then((c) => c.add(new Request(FONTS, { mode: "no-cors" })).catch(() => {}))
  ]));
});
self.addEventListener("activate", (e) => {
  // Only this app's own shell caches are touched. Other apps share this origin.
  e.waitUntil(caches.keys()
    .then((ks) => Promise.all(ks.filter((k) => k.startsWith("intervals-shell-") && k !== SHELL).map((k) => caches.delete(k))))
    .then(() => self.clients.claim()));
});
self.addEventListener("message", (e) => { if (e.data === "skipWaiting") self.skipWaiting(); });

const put = (cache, req, res) => { if (res && (res.ok || res.type === "opaque")) cache.put(req, res.clone()); return res; };

self.addEventListener("fetch", (e) => {
  const req = e.request;
  if (req.method !== "GET") return;
  const url = new URL(req.url);
  if (url.origin === location.origin) {
    // Only requests inside this app's folder are ours.
    if (!url.pathname.startsWith(new URL("./", location.href).pathname)) return;
    // The manifest is never served from cache, so install identity changes reach the phone.
    if (url.pathname.endsWith("/manifest.webmanifest")) return e.respondWith(fetch(req, { cache: "no-cache" }));
    // Move demonstrations: cache first in their own cache, filled on first fetch. A video asks for byte ranges, so a cached copy is sliced to answer them.
    if (url.pathname.startsWith(new URL("moves/", location.href).pathname)) return e.respondWith(moveReply(req));
    // App shell: cache first, so the app opens with no signal. Navigations fall back to the cached index.html.
    e.respondWith(caches.open(SHELL).then((c) => c.match(req, { ignoreSearch: true }).then((hit) =>
      hit || fetch(req).catch(() => req.mode === "navigate" ? c.match("index.html") : Response.error()))));
  } else if (url.hostname === "tiles.openfreemap.org") {
    // Map tiles: network first, with a small capped copy so a route reopens offline. Never the shell cache.
    e.respondWith(caches.open(TILES).then((c) => fetch(req).then((r) => {
      if (r && r.ok) { c.put(req, r.clone()).then(() => c.keys()).then((ks) => Promise.all(ks.slice(0, Math.max(0, ks.length - TILE_CAP)).map((k) => c.delete(k)))).catch(() => {}); }
      return r;
    }).catch(() => c.match(req).then((hit) => hit || Response.error()))));
  } else if (/^fonts\.(googleapis|gstatic)\.com$/.test(url.hostname)) {
    // Fonts: serve the cached copy, refresh it in the background.
    e.respondWith(caches.open(RUNTIME).then((c) => c.match(req).then((hit) => {
      const net = fetch(req).then((r) => put(c, req, r)).catch(() => hit);
      return hit || net;
    })));
  }
});

function moveReply(req) {
  return caches.open(MOVES).then((c) => c.match(req.url).then((hit) => {
    const range = req.headers.get("range");
    if (hit) {
      if (!range) return hit;
      return hit.arrayBuffer().then((buf) => {
        const m = /bytes=(\d*)-(\d*)/.exec(range) || [], a = m[1] ? +m[1] : 0, b = m[2] ? Math.min(+m[2], buf.byteLength - 1) : buf.byteLength - 1;
        if (a >= buf.byteLength || a > b) return new Response(null, { status: 416, headers: { "Content-Range": "bytes */" + buf.byteLength } });
        return new Response(buf.slice(a, b + 1), { status: 206, headers: { "Content-Type": hit.headers.get("Content-Type") || "video/mp4", "Content-Range": "bytes " + a + "-" + b + "/" + buf.byteLength, "Content-Length": String(b - a + 1) } });
      });
    }
    // Not cached yet: go to the network. A whole-file answer is kept; a partial one is not (the page prefetches whole files).
    return fetch(req).then((r) => { if (r && r.status === 200 && !range) c.put(req.url, r.clone()); return r; }).catch(() => Response.error());
  }));
}

/* The lock-screen card's Pause and Skip buttons are handed to the page, which acts and re-posts the card.
   Tapping the card itself returns to the running workout. */
self.addEventListener("notificationclick", (e) => {
  const scope = new URL("./", location.href).href, act = e.action;
  e.waitUntil(self.clients.matchAll({ type: "window", includeUncontrolled: true }).then((list) => {
    const mine = list.filter((c) => c.url.startsWith(scope));
    if (act === "toggle" || act === "skip") { mine.forEach((c) => c.postMessage({ type: "intervals-action", action: act })); return; }
    if (act === "end") { mine.forEach((c) => c.postMessage({ type: "intervals-action", action: act })); return mine.length ? mine[0].focus() : self.clients.openWindow("./"); }
    e.notification.close();
    return mine.length ? mine[0].focus() : self.clients.openWindow("./");
  }));
});
