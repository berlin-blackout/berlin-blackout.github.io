// Offline store for the Berlin emergency map and its documents (docs/).
//
// A release is the set of files listed below, each with its SHA-256; build.py
// writes that block, the rest of this file is edited by hand.
// - Install: fetch every file of the release, check its hash, and keep it in a
//   cache named after the release. A file that does not match (say, a stale copy
//   from a CDN) is fetched once more past all caches; if it still does not match,
//   or anything fails, the install fails and the browser tries again on a later
//   visit. The release in use is not touched, so files are never mixed.
// - A new release waits until the app is next opened with no window on the old
//   one, or until the page asks for it (the "Update ready" button).
// - Activate: delete this app's caches of older releases (names starting with
//   "berlin-map-"), nothing else.
// - Fetch: the release's files come from its cache, ignoring ?lang=... and #...;
//   anything else (the CSV and GPX downloads) goes to the network as normal.
// - Messages: {type: "status"} answers whether every file is in the cache, for
//   the map's "Ready offline" line; {type: "skip-waiting"} activates at once.

// ---- release (written by build.py) ----
const RELEASE = "a9431438c697";
const BYTES = 9224366;
const FILES = {
  "berlin_emergency_map.html": "0fec4e4776123097c7687af073896e30b6b0ce4b65b9a0a22d6baba5654ccd1a",
  "manifest.webmanifest": "b4c33119ab094ae38dd4cafa838c60c3889b5f19d77664b0dc7917798c4157b2",
  "manifest-de.webmanifest": "1c8b9b6f01b86780b51e84dddb381dfbf7d4b129e2eaf9c0b265d2382f699e74",
  "icon-192.png": "e37ee7555af3ee809a421cd1309292b382df63565e43d59d72a99120734bc69f",
  "icon-512.png": "6c2225a504ca34afc2c57ff22967b106b0619763ee9d7b9cb6d52a3e4ff4190c",
  "docs/app.css": "ef91c8eca34491bd894c0cfe02d5b74ba31b1d83608395f32883fb5f0f934e02",
  "docs/en/numbers.html": "766ed1ffa2b96baba1cb638888e9ad8200b10a8b12091e32573e5649dbf29d44",
  "docs/en/first-48-hours.html": "23f93be1038aa41a1dd3089a5978e1dab832c893f868c95933784fb19a7da53c",
  "docs/en/making-water-safe.html": "d43242e65ab5f09cd9ad9040956adccc6a571f0a556f3de23be9652acfe7226b",
  "docs/en/january-2026.html": "b6f24ed1fd89c7d18dc4f288fb4145b48c640a579e6bd1db781eb7b564eb5326",
  "docs/de/numbers.html": "a10fbdd86c8dbfd054e64fe4d3add6ca70e6186303c00c5e5b9b6a978bff78a3",
  "docs/de/first-48-hours.html": "75f3425a8637830b0f2c3be5d47af6490875cb4a3df656f816db50f74c4a5f84",
  "docs/de/making-water-safe.html": "90b81c8cc9fb21445c1c51d9ec00ff1b6a84d4844153b1d6d5ab4f36722a7bc7",
  "docs/de/january-2026.html": "586eed46e895fa22aa64914ecbd53a974a4d8fd39b0653866e1b14709a22b39f"
};
// ---- end of release ----

const PREFIX = "berlin-map-";
const CACHE = PREFIX + RELEASE;
const abs = p => new URL(p, self.location).href;
const KEYS = new Map(Object.keys(FILES).map(p => [abs(p), p]));
const TYPES = { html: "text/html; charset=utf-8", css: "text/css; charset=utf-8", png: "image/png", webmanifest: "application/manifest+json" };
const hex = buf => Array.from(new Uint8Array(buf), b => b.toString(16).padStart(2, "0")).join("");

// One file of the release, or null if what came back is not this release's version.
async function get(p, pastCaches) {
  const r = await fetch(pastCaches ? abs(p) + "?release=" + RELEASE : abs(p), { cache: pastCaches ? "reload" : "default" });
  if (!r.ok) throw new Error(p + ": HTTP " + r.status);
  const body = await r.arrayBuffer();
  if (hex(await crypto.subtle.digest("SHA-256", body)) !== FILES[p]) return null;
  return new Response(body, { headers: { "Content-Type": r.headers.get("Content-Type") || TYPES[p.split(".").pop()] || "application/octet-stream" } });
}

// Puts every missing file into the release's cache (a failed install resumes
// where it stopped), then checks they are all there.
async function fill() {
  const cache = await caches.open(CACHE);
  for (const [key, p] of KEYS) {
    if (await cache.match(key)) continue;
    const r = (await get(p, false)) || (await get(p, true));
    if (!r) throw new Error(p + " does not match release " + RELEASE);
    await cache.put(key, r);
  }
  const s = await status();
  if (!s.ok) throw new Error(s.missing + " files of release " + RELEASE + " are missing from the cache");
}

async function status() {
  let missing = KEYS.size;
  if (await caches.has(CACHE)) {
    const cache = await caches.open(CACHE);
    missing = 0;
    for (const key of KEYS.keys()) if (!(await cache.match(key))) missing++;
  }
  return { ok: missing === 0, release: RELEASE, bytes: BYTES, missing };
}

self.addEventListener("install", e => e.waitUntil(fill().catch(async err => {
  const quota = !!err && err.name === "QuotaExceededError";
  for (const c of await self.clients.matchAll({ type: "window", includeUncontrolled: true }))
    c.postMessage({ type: "install-failed", quota, release: RELEASE, message: String((err && err.message) || err) });
  throw err;
})));

self.addEventListener("activate", e => e.waitUntil((async () => {
  try { await fill(); } catch (err) {}   // normally nothing left to do; repairs a cache emptied by a race between releases
  for (const k of await caches.keys()) if (k.startsWith(PREFIX) && k !== CACHE) await caches.delete(k);
  await self.clients.claim();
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
  e.respondWith(caches.open(CACHE).then(c => c.match(key))
    .then(hit => hit || fetch(e.request))
    .catch(() => new Response("Offline, and this file is not saved on this device yet.", { status: 503, headers: { "Content-Type": "text/plain; charset=utf-8" } })));
});
