// Offline store for the Berlin emergency map, the detail file of its base map
// (map-detail.<hash>.json, loaded by the page after its first render) and its
// documents (docs/).
//
// A release is the set of files listed below, each with its SHA-256; build.py
// writes that block, the rest of this file is edited by hand.
// - Install: first delete caches of abandoned releases (keeping the active one
//   and any other live, waiting one). Then fetch every file of this release and
//   check its hash. A file that fails to load or does not match (a stale CDN
//   copy, say) is fetched once more past all caches; if that fails too, the
//   install fails and the browser tries again on a later visit, resuming where
//   it stopped. The release in use is not touched, so files are never mixed.
// - A new release takes over as soon as it is saved in full (skipWaiting, then
//   clients.claim): an open window of the old release keeps its page, and the
//   next load or link to the map gets the new one. (Waiting for every old
//   window to close meant a reload never updated, so a link that needs the new
//   page, such as the front page's ?print=1, kept opening the old one.) Open
//   ?print=1 windows of an older page are reloaded into the new one.
// - Activate: check this release's cache is complete (repairing it from the
//   network if not). Only then delete this app's other caches (names starting
//   with "berlin-map-"), keeping any live newer release and any older one that
//   holds the detail file an open window still needs: each window says which
//   one it still has to load, if any. Those are deleted by a later prune, once
//   no window needs them. If it cannot be
//   repaired (offline), nothing is deleted and pages come from the newest
//   older release that is complete, until this one is.
// - Fetch: the release's files come from the cache, ignoring ?lang=... and #...;
//   anything else (the CSV and GPX downloads) goes to the network as normal,
//   except another release's detail file: a window still showing an older page
//   asks for its own one by name (the hash in the name keeps it from loading a
//   newer, different one), which comes from that release's cache while it is
//   still kept, else from the network.
// - Messages: {type: "status"} answers whether the release in use is complete,
//   for the map's "Ready offline" line; {type: "skip-waiting"} activates at once.

// ---- release (written by build.py) ----
const RELEASE = "a4f14b383f26";
const BYTES = 10453196;
const FILES = {
  "berlin_emergency_map.html": "eda6446d79c0e7380f0feb2648122c6797f3fce2cb4b5fbc577c6bb7e9f73a3c",
  "manifest.webmanifest": "3ad4c70da964f7f07e0cc526f491d2c10b30a4e6110d35c18a9e8a5e73899c8d",
  "manifest-de.webmanifest": "645461b5f5798ff12fa5d0bbfaa10db1458fb090196c80a63040e6ce9800c8ba",
  "icon-192.png": "e37ee7555af3ee809a421cd1309292b382df63565e43d59d72a99120734bc69f",
  "icon-512.png": "6c2225a504ca34afc2c57ff22967b106b0619763ee9d7b9cb6d52a3e4ff4190c",
  "docs/app.css": "ef91c8eca34491bd894c0cfe02d5b74ba31b1d83608395f32883fb5f0f934e02",
  "docs/en/numbers.html": "766ed1ffa2b96baba1cb638888e9ad8200b10a8b12091e32573e5649dbf29d44",
  "docs/en/first-48-hours.html": "430383f39c477565bd734fc2a4ca7497067f60b147134409278bc3a001583a49",
  "docs/en/making-water-safe.html": "7897ff2efc84bc778ba738f7ba0e1d27fc3af23ce4baf0de7f1b710f0a2d97ca",
  "docs/en/january-2026.html": "b6f24ed1fd89c7d18dc4f288fb4145b48c640a579e6bd1db781eb7b564eb5326",
  "docs/de/numbers.html": "f19c7c64251b750f4238de2fb943bda5173c47b4db5f43a1f97d51b15fcf130e",
  "docs/de/first-48-hours.html": "8d6fc7455bc1c2c0f2e8d43d8b7316a6d7bbb8e93e209f401e116fdef1077cc3",
  "docs/de/making-water-safe.html": "15b8973fa38689ef03cd64ffb9bd60ff01a672253a16685c9bd47e76b1ba3f14",
  "docs/de/january-2026.html": "afdeda8b9dccf3bd7fbd61f39a7ba17ca796a5f5537c361db2a7346996e0a7e5",
  "map-detail.ad66998ed6c4.json": "ad66998ed6c4db5eac7f423d6d6d0a5ed72fc1738647b97b0eb3945660b22b17"
};
// ---- end of release ----

const PREFIX = "berlin-map-";
const CACHE = PREFIX + RELEASE;
const abs = p => new URL(p, self.location).href;
const KEYS = new Map(Object.keys(FILES).map(p => [abs(p), p]));
const TYPES = { html: "text/html; charset=utf-8", css: "text/css; charset=utf-8", png: "image/png", webmanifest: "application/manifest+json", json: "application/json" };
const hex = buf => Array.from(new Uint8Array(buf), b => b.toString(16).padStart(2, "0")).join("");

// One file of the release as a Response, or a reason why not.
async function get(p, pastCaches) {
  try {
    const r = await fetch(pastCaches ? abs(p) + "?release=" + RELEASE : abs(p), { cache: pastCaches ? "reload" : "default" });
    if (!r.ok) return "HTTP " + r.status;
    const body = await r.arrayBuffer();
    if (hex(await crypto.subtle.digest("SHA-256", body)) !== FILES[p]) return "not this release's version";
    return new Response(body, { headers: { "Content-Type": r.headers.get("Content-Type") || TYPES[p.split(".").pop()] || "application/octet-stream" } });
  } catch (err) { return String((err && err.message) || err); }
}

// How many files of the release are missing from a cache (all, if there is no such cache).
async function missingIn(name) {
  if (!(await caches.has(name))) return KEYS.size;
  const cache = await caches.open(name);
  let n = 0;
  for (const key of KEYS.keys()) if (!(await cache.match(key))) n++;
  return n;
}

// Puts every missing file into this release's cache, then checks they are all there.
async function fill() {
  const cache = await caches.open(CACHE);
  for (const [key, p] of KEYS) {
    if (await cache.match(key)) continue;
    let r = await get(p, false);
    if (typeof r === "string") r = await get(p, true);
    if (typeof r === "string") throw new Error(p + ": " + r);
    await cache.put(key, r);   // may throw QuotaExceededError
  }
  const n = await missingIn(CACHE);
  if (n) throw new Error(n + " files of release " + RELEASE + " are missing from the cache");
}

// The caches another live worker of this registration uses: its own release and
// the one it serves from (undefined if it does not answer, e.g. an older worker).
function releaseOf(w) {
  return new Promise(done => {
    const ch = new MessageChannel(), timer = setTimeout(() => done(undefined), 3000);
    ch.port1.onmessage = e => { clearTimeout(timer); const d = e.data || {}; done(d.own ? [d.own, d.release] : undefined); };
    try { w.postMessage({ type: "status" }, [ch.port2]); } catch (err) { clearTimeout(timer); done(undefined); }
  });
}

// The detail files (URLs) that open windows still have to load: a page that has
// not loaded its own yet answers with its name (pages of releases without a
// detail file do not answer).
async function neededDetails() {
  const out = new Set();
  for (const c of await self.clients.matchAll({ type: "window", includeUncontrolled: true })) {
    const name = await new Promise(done => {
      const ch = new MessageChannel(), timer = setTimeout(() => done(null), 1500);
      ch.port1.onmessage = e => { clearTimeout(timer); done(e.data); };
      try { c.postMessage({ type: "detail?" }, [ch.port2]); } catch (err) { clearTimeout(timer); done(null); }
    });
    if (typeof name === "string") out.add(new URL(name, c.url).href);
  }
  return out;
}

// Deletes this app's caches other than this release's, those of the other live workers named,
// and those holding a detail file an open window still needs.
// If any of the workers cannot say which release it holds, deletes nothing.
async function prune(others) {
  const keep = new Set([CACHE]);
  for (const w of others.filter(Boolean)) {
    const r = await releaseOf(w);
    if (!r) return;
    for (const x of r) if (x) keep.add(PREFIX + x);
  }
  const old = (await caches.keys()).filter(k => k.startsWith(PREFIX) && !keep.has(k));
  if (!old.length) return;
  const needed = await neededDetails();
  for (const k of old) {
    if (needed.size) {
      const c = await caches.open(k);
      let used = false;
      for (const u of needed) if (await c.match(u)) used = true;
      if (used) continue;
    }
    await caches.delete(k);
  }
}

// The cache pages are served from: this release's if complete, otherwise the
// newest complete older one (a repair failed offline), otherwise this one anyway.
let serving = null;
function servingCache() {
  if (!serving) serving = (async () => {
    if (!(await missingIn(CACHE))) return CACHE;
    const others = (await caches.keys()).filter(k => k.startsWith(PREFIX) && k !== CACHE).reverse();   // newest first
    for (const k of others) if (!(await missingIn(k))) return k;
    return CACHE;
  })();
  return serving;
}

// Only the active worker serves pages, so only it falls back or repairs.
let activated = false;
const isActive = () => activated || (self.serviceWorker ? ["activating", "activated"].includes(self.serviceWorker.state)
  : !(self.registration.installing || self.registration.waiting));

async function status() {
  if (!isActive()) {
    const missing = await missingIn(CACHE);
    return { ok: missing === 0, own: RELEASE, release: RELEASE, bytes: BYTES, missing };
  }
  const name = await servingCache();
  const missing = await missingIn(name);
  if (name !== CACHE && navigator.onLine) repair();   // try again to complete this release
  else if (name === CACHE && !missing) repair();   // complete: nothing to fetch, but older caches kept for open windows may go now
  return { ok: missing === 0, own: RELEASE, release: name.slice(PREFIX.length), bytes: BYTES, missing, fallback: name !== CACHE };
}

let repairing = null;
function repair() {
  if (!repairing) repairing = fill().then(async () => {
    serving = null;
    const reg = self.registration;
    await prune([reg.installing, reg.waiting]);
  }).catch(() => {}).then(() => { repairing = null; });
  return repairing;
}

self.addEventListener("install", e => e.waitUntil((async () => {
  const reg = self.registration;
  try { await prune([reg.active, reg.waiting]); } catch (err) {}   // abandoned releases, before they eat the quota
  await fill();
  await self.skipWaiting();
})().catch(async err => {
  const quota = !!err && err.name === "QuotaExceededError";
  for (const c of await self.clients.matchAll({ type: "window", includeUncontrolled: true }))
    c.postMessage({ type: "install-failed", quota, release: RELEASE, message: String((err && err.message) || err) });
  throw err;
})));

self.addEventListener("activate", e => e.waitUntil((async () => {
  activated = true;
  await repair();   // normally nothing to repair; prunes only once this release is complete
  serving = null;
  await self.clients.claim();
  // A window opened with ?print=1 (the front page's print link) while an older
  // release was in charge runs that release's page, which may not know the print
  // screen: such pages do not answer this question and are reloaded, so the
  // print screen appears on the first visit once this release is in.
  for (const c of await self.clients.matchAll({ type: "window" })) {
    if (new URL(c.url).searchParams.get("print") !== "1") continue;
    const ok = await new Promise(done => {
      const ch = new MessageChannel(), timer = setTimeout(() => done(false), 1500);
      ch.port1.onmessage = e => { clearTimeout(timer); done(e.data === true); };
      try { c.postMessage({ type: "print-screen?" }, [ch.port2]); } catch (err) { clearTimeout(timer); done(false); }
    });
    if (!ok) c.navigate(c.url).catch(() => {});   // not awaited: the reload's own request waits for this activation
  }
})()));

self.addEventListener("message", e => {
  const d = e.data || {};
  if (d.type === "skip-waiting") self.skipWaiting();
  else if (d.type === "status" && e.ports[0]) e.waitUntil(status().then(s => e.ports[0].postMessage(s)));
});

self.addEventListener("fetch", e => {
  if (e.request.method !== "GET") return;
  const u = new URL(e.request.url);
  const key = u.origin + u.pathname;   // one cached copy per file: ?lang=de and the plain address share it
  if (!KEYS.has(key)) {
    if (u.origin === self.location.origin && /\/map-detail\.[0-9a-f]+\.json$/.test(u.pathname))
      e.respondWith(caches.match(key).then(hit => hit || fetch(e.request)));
    return;
  }
  e.respondWith(servingCache().then(name => caches.open(name)).then(c => c.match(key))
    .then(hit => hit || fetch(e.request))
    .catch(() => new Response("Offline, and this file is not saved on this device yet.", { status: 503, headers: { "Content-Type": "text/plain; charset=utf-8" } })));
});
