
const CACHE_NAME = "simply-ai-v1";

const ASSETS = [
  "./",
  "./index.html",
  "./style.css",
  "./mobile.css",
  "./script.js",
  "./manifest.json",
  "./assets/simply-ai-192.png",
  "./assets/simply-ai-512.png"
];

self.addEventListener("install", event => {
  event.waitUntil(
    caches.open(CACHE_NAME).then(cache => cache.addAll(ASSETS))
  );
  self.skipWaiting();
});

self.addEventListener("activate", event => {
  event.waitUntil(
    caches.keys().then(keys =>
      Promise.all(
        keys
          .filter(key => key !== CACHE_NAME)
          .map(key => caches.delete(key))
      )
    )
  );
  self.clients.claim();
});

self.addEventListener("fetch", event => {
  if (event.request.method !== "GET") return;

  event.respondWith(
    fetch(event.request).catch(() =>
      caches.match(event.request).then(response =>
        response || (event.request.mode === "navigate"
          ? caches.match("./index.html")
          : Response.error())
      )
    )
  );
});

