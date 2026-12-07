// Offline store for the Berlin emergency map and its documents (docs/).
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
//   with "berlin-map-"), keeping any live newer release. If it cannot be
//   repaired (offline), nothing is deleted and pages come from the newest
//   older release that is complete, until this one is.
// - Fetch: the release's files come from the cache, ignoring ?lang=... and #...;
//   anything else (the CSV and GPX downloads) goes to the network as normal.
// - Messages: {type: "status"} answers whether the release in use is complete,
//   for the map's "Ready offline" line; {type: "skip-waiting"} activates at once.

// ---- release (written by build.py) ----
const RELEASE = "f7dacaff32e0";
const BYTES = 9528838;
const FILES = {
  "berlin_emergency_map.html": "b83163f1ac08ddc845f5f243f6d888235ab15f1257ad23449b7cf2dc5c674e59",
  "manifest.webmanifest": "3ad4c70da964f7f07e0cc526f491d2c10b30a4e6110d35c18a9e8a5e73899c8d",
  "manifest-de.webmanifest": "645461b5f5798ff12fa5d0bbfaa10db1458fb090196c80a63040e6ce9800c8ba",
  "icon-192.png": "34f03fe5c77d11e62a43a967e986e976c2b312618bf31386c4c9eb42f6ca4659",
  "icon-512.png": "d8579fa197a9df411fb0293438843fafd5dea7ed5ca62f285471cdfdad486421",
  "docs/app.css": "ef91c8eca34491bd894c0cfe02d5b74ba31b1d83608395f32883fb5f0f934e02",
  "vendor/pdf-lib-1.17.1.min.js": "0f9a5cad07941f0826586c94e089d89b918c46e5c17cf2d5a3c6f666e3bc694f",
  "vendor/html2canvas-1.4.1.min.js": "e87e550794322e574a1fda0c1549a3c70dae5a93d9113417a429016838eab8cb",
  "docs/en/numbers.html": "b554bb66afa149246b85838119cad78e9df4210a4160f01076c7bbd830a8c319",
  "docs/en/first-48-hours.html": "ced724371143f985f89077770858709083662414fd9458bff661947eeb45917b",
  "docs/en/making-water-safe.html": "2987909e8cf5763c0c367357c2178c36f0a81040d53626be165fbfa5dbb24076",
  "docs/en/january-2026.html": "00f927754c194e0a5762d1340ec9beb5ce7e939a119a98e8b03726e9843a1685",
  "docs/de/numbers.html": "126f26912a54f12af1bb5a6f6436e39bb416682303ac67c6dfe9584cbb49e274",
  "docs/de/first-48-hours.html": "144cb43cef636d47912ebfd329bf5f1c3484530baee12066fd8208c56154ba87",
  "docs/de/making-water-safe.html": "57c887b956de422486f257e1da2d24ce93c0725bc5e4b0187f9ff3a9a4f0854f",
  "docs/de/january-2026.html": "857682e11f6ce3f61edeb2299ccef6feda2facf7cf4dac12b52928dbeede1f1b",
  "docs/en/sheet-pages.pdf": "3ef2a6a061ebabc1c13230994fbf9d6fe3c601d4044d3d25f9298169d3b5509a",
  "docs/de/sheet-pages.pdf": "f80aaba7f8632035027ac78f04d0a89d8c41937a8ac5344e86bce45e24f47a7d"
};
// ---- end of release ----

const PREFIX = "berlin-map-";
const CACHE = PREFIX + RELEASE;
const abs = p => new URL(p, self.location).href;
const KEYS = new Map(Object.keys(FILES).map(p => [abs(p), p]));
const TYPES = { html: "text/html; charset=utf-8", css: "text/css; charset=utf-8", js: "text/javascript; charset=utf-8", png: "image/png",
  pdf: "application/pdf", webmanifest: "application/manifest+json" };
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

// Deletes this app's caches other than this release's and those of the other live workers named.
// If any of them cannot say which release it holds, deletes nothing.
async function prune(others) {
  const keep = new Set([CACHE]);
  for (const w of others.filter(Boolean)) {
    const r = await releaseOf(w);
    if (!r) return;
    for (const x of r) if (x) keep.add(PREFIX + x);
  }
  for (const k of await caches.keys()) if (k.startsWith(PREFIX) && !keep.has(k)) await caches.delete(k);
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
  if (!KEYS.has(key)) return;
  e.respondWith(servingCache().then(name => caches.open(name)).then(c => c.match(key))
    .then(hit => hit || fetch(e.request))
    .catch(() => new Response("Offline, and this file is not saved on this device yet.", { status: 503, headers: { "Content-Type": "text/plain; charset=utf-8" } })));
});
