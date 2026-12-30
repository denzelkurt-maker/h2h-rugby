/* H2H Rugby · service worker : garde une copie de l'appli pour l'ouvrir hors connexion.
   « Réseau d'abord » pour la page ; les données (donnees/) sont gérées par l'appli elle-même. */
const NOM = "h2h-rugby-appli-v1";
const FICHIERS = ["./", "./index.html", "./manifest.webmanifest", "./icone-180.png", "./icone-192.png", "./icone-512.png"];
self.addEventListener("install", e => { e.waitUntil(caches.open(NOM).then(c => c.addAll(FICHIERS)).then(() => self.skipWaiting())); });
self.addEventListener("activate", e => { e.waitUntil(caches.keys().then(l => Promise.all(l.filter(n => n.startsWith("h2h-rugby-appli") && n !== NOM).map(n => caches.delete(n)))).then(() => self.clients.claim())); });
self.addEventListener("fetch", e => {
  const u = new URL(e.request.url);
  if (e.request.method !== "GET" || u.origin !== location.origin || u.pathname.includes("/donnees/")) return;
  if (!FICHIERS.some(f => u.pathname.endsWith(f.replace("./", "/")) || (f === "./" && u.pathname.endsWith("/")))) return;
  e.respondWith(fetch(e.request).then(r => { const c = r.clone(); caches.open(NOM).then(x => x.put(e.request, c)); return r; }).catch(() => caches.match(e.request)));
});
