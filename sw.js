// Echo and the front page without the website (Dec 26 2026, Nick: "make sure we have redundancies in place in case a section of the
// system goes down").
//
// The same file sits next to Echo's index.html and next to the front page's. The browser runs it between the page and the internet, and
// it does three things:
//   1. The page. The website is always asked first, so a new version shows as soon as it is published. If the website doesn't answer
//      within a moment, or answers with an error or half a page, the copy kept on this device opens instead.
//   2. The files Echo needs besides its page: the PDF and slide tools (with a second and third source), the fonts, pictures and PDFs.
//   3. The last version that worked: a page that finished starting is kept apart, and opens with ?lastgood=1.
// It never touches recordings, patients, Google Drive, the AI or the live transcription: only plain page files are kept. The page where
// doctor logins are set up is left alone.
//
// To switch it off for everyone: publish sw-off.js in place of this file. Browsers check for a new one every time the page opens.
const SCOPE = new URL(self.registration.scope).pathname, PAGES = "katahdin-page:" + SCOPE, GOOD = "katahdin-good:" + SCOPE, FILES = "katahdin-files:" + SCOPE, LIB = "katahdin-lib";
const END = "<!--katahdin:end-->";        // the last line of every page this file looks after: a page without it isn't complete and isn't kept,
const OLDER = /id="recBtn"|data-view="top"|class="kband smile"/;   // unless it is Echo, the front page or Smile Summit from before Dec 26 2026, put back on purpose
const whole = t => t.slice(-5000).includes(END) || (OLDER.test(t) && /<\/(?:script|style|body|html)>\s*$/.test(t));
const LEAVE = /^\/(?:katahdin-dental|doctor-logins)\//;   // for the copy next to the front page: Echo has its own, and logins are never kept
const ANSWER_MS = 1500, BODY_MS = 4000;   // how long the website gets to answer, and to send a new version, before the copy opens
const CDN = "https://cdnjs.cloudflare.com/ajax/libs/";
const TOOLS = ["pdf-lib/1.17.1/pdf-lib.min.js", "pdf.js/3.11.174/pdf.min.js", "pdf.js/3.11.174/pdf.worker.min.js", "html2canvas/1.4.1/html2canvas.min.js", "jspdf/2.5.1/jspdf.umd.min.js", "pptxgenjs/3.12.0/pptxgen.bundle.js"].map(x => CDN + x);
const NPM = { "pdf-lib": ["pdf-lib", "dist/"], "pdf.js": ["pdfjs-dist", "build/"], "html2canvas": ["html2canvas", "dist/"], "jspdf": ["jspdf", "dist/"], "pptxgenjs": ["pptxgenjs", "dist/"] };

self.addEventListener("install", () => self.skipWaiting());
self.addEventListener("activate", e => e.waitUntil(self.clients.claim()));

const after = (ms, v) => new Promise(r => setTimeout(() => r(v), ms));
const within = (p, ms) => Promise.race([p, after(ms).then(() => { throw new Error("slow"); })]);
const tag = r => (r.headers.get("etag") || "").replace(/^W\//, "") || r.headers.get("last-modified") || "";
const same = (a, b) => !!tag(a) && tag(a) === tag(b);   // some office web filters take the version tag off: then the pages themselves are compared
const keyOf = path => path.replace(/index\.html$/, "");
const isPage = r => !!r && r.status === 200 && /text\/html/i.test(r.headers.get("content-type") || "");

self.addEventListener("fetch", e => {
  const q = e.request; if (q.method !== "GET" || q.headers.has("range")) return;
  const u = new URL(q.url), here = u.origin === self.location.origin, plain = () => fetch(q);
  if (q.mode === "navigate" && here && /(?:\/|\.html)$/.test(u.pathname)) { if (u.pathname.startsWith(SCOPE) && !(SCOPE === "/" && LEAVE.test(u.pathname))) e.respondWith(page(e, u).catch(plain)); return; }
  if (here && /\.(?:png|jpe?g|gif|webp|svg|ico)$/i.test(u.pathname)) return e.respondWith(picture(e, q.url).catch(plain));
  if (here && /\.(?:pdf|js|css|json|webmanifest|woff2?)$/i.test(u.pathname) && !/\/sw(?:-off)?\.js$/.test(u.pathname)) return e.respondWith(file(e, q.url).catch(plain));
  if (/^https:\/\/(?:cdnjs\.cloudflare\.com\/ajax\/libs|cdn\.jsdelivr\.net\/npm|unpkg\.com)\//.test(q.url) || u.host === "fonts.gstatic.com") return e.respondWith(tool(e, q.url).catch(plain));
  if (u.host === "fonts.googleapis.com") e.respondWith(fontList(e, q.url).catch(plain));
});

// ---- the page ----
async function page(e, u) {
  const key = keyOf(u.pathname);
  if (u.searchParams.get("lastgood") === "1") { const g = await (await caches.open(GOOD)).match(key); if (g) return g; }
  const kept = await caches.open(PAGES), had = await kept.match(key), net = fetch(u.origin + u.pathname + u.search, { cache: "no-cache", credentials: "same-origin" });
  net.catch(() => {});
  if (!had) {   // nothing kept yet: exactly what the browser would have done
    const r = await net; if (isPage(r)) e.waitUntil(keep(key, r.clone()));
    return r.redirected ? new Response(r.body, { status: r.status, headers: r.headers }) : r;
  }
  const news = async r => { if (isPage(r) && !same(r, had)) return keep(key, r, !tag(r) || !tag(had)); };   // a different version, whole: kept
  const tell = async t => { if (t) { const c = await self.clients.get(e.resultingClientId); if (c) c.postMessage({ kat: "newer" }); } };
  const r = await Promise.race([net.catch(() => null), after(ANSWER_MS)]);
  if (!r) { e.waitUntil(net.then(news).then(tell).catch(() => {})); return had; }                          // no answer in time, or none at all
  if (!isPage(r) || same(r, had)) { if (r.body) r.body.cancel().catch(() => {}); return had; }      // an error page, or the same version
  const body = news(r).catch(() => null), t = await Promise.race([body, after(BODY_MS)]);
  if (t) return answer(t, r);
  e.waitUntil(body.then(tell)); return had;                                                                // slow or incomplete: next time
}
const answer = (t, r) => { const h = { "content-type": "text/html; charset=utf-8" }; ["etag", "last-modified"].forEach(n => { if (r.headers.get(n)) h[n] = r.headers.get(n); }); return new Response(t, { headers: h }); };
async function keep(key, r, look) {   // only a complete page is ever kept; look: no version tag, so is it really another one?
  const t = await r.text(), c = await caches.open(PAGES); if (!whole(t)) return null;
  if (look) { const had = await c.match(key); if (had && await had.text() === t) return null; }
  await c.put(key, answer(t, r)); return t;
}

// ---- everything else ----
async function store(name, url, r) { if (r && r.status === 200) await (await caches.open(name)).put(url, r); }
async function picture(e, url) {   // from the device right away; a changed one shows the next time
  const had = await (await caches.open(FILES)).match(url), net = fetch(url).then(r => { e.waitUntil(store(FILES, url, r.clone()).catch(() => {})); return r; });
  if (!had) return net; e.waitUntil(net.catch(() => {})); return had;
}
async function file(e, url) {   // the website first, the copy when it doesn't answer
  const had = await (await caches.open(FILES)).match(url), net = fetch(url).then(r => { e.waitUntil(store(FILES, url, r.clone()).catch(() => {})); return r; });
  if (!had) return net; net.catch(() => {});
  const r = await Promise.race([net.catch(() => null), after(3000)]); return r && r.ok ? r : had;
}
const sources = url => { const m = url.startsWith(CDN) && url.slice(CDN.length).match(/^([\w.-]+)\/([\d.]+)\/([\w.-]+)$/), d = m && NPM[m[1]]; if (!d) return [url]; const p = d[0] + "@" + m[2] + "/" + d[1] + m[3]; return [url, "https://cdn.jsdelivr.net/npm/" + p, "https://unpkg.com/" + p]; };
async function tool(e, url) {   // these addresses carry their version number, so a kept copy never goes stale
  const c = await caches.open(LIB), had = await c.match(url, { ignoreVary: true }); if (had) return had;
  for (const s of sources(url)) { try { const r = await within(fetch(s, { mode: "cors", credentials: "omit" }), 8000); if (r.status === 200) { const k = c.put(url, r.clone()).catch(() => {}); if (e) e.waitUntil(k); else await k; return r; } } catch (x) {} }
  return Response.error();
}
async function fontList(e, url) {   // never holds up the page: without an answer in 3 seconds the computer's own fonts are used
  const c = await caches.open(LIB), had = await c.match(url, { ignoreVary: true });
  const net = fetch(url, { mode: "cors", credentials: "omit" }).then(r => { if (r.status === 200) e.waitUntil(c.put(url, r.clone()).catch(() => {})); return r; });
  if (had) { e.waitUntil(net.catch(() => {})); return had; }
  return (await Promise.race([net.catch(() => null), after(3000)])) || new Response("", { headers: { "content-type": "text/css" } });
}

// ---- Echo says it finished starting: this version works, and what it needs is kept for later ----
self.addEventListener("message", e => { if (e.data && e.data.kat === "good") e.waitUntil(good(e.data)); });
async function good(m) {
  const key = keyOf(String(m.page || SCOPE)), pages = await caches.open(PAGES), best = await caches.open(GOOD);
  let p = await pages.match(key);
  if (!p) { try { const r = await fetch(key, { cache: "no-cache" }); if (isPage(r)) await keep(key, r); } catch (x) {} p = await pages.match(key); }   // the very first visit
  if (p) { const g = await best.match(key); if (!g || !same(g, p)) { if ((await p.clone().text()).includes(String(m.mark))) await best.put(key, p); } }
  const files = await caches.open(FILES), libs = await caches.open(LIB);
  for (const f of (Array.isArray(m.files) ? m.files : []).slice(0, 60)) {
    try { const u = new URL(f, self.location.href), own = u.origin === self.location.origin, c = own ? files : /(?:^|\.)(?:googleapis|gstatic)\.com$/.test(u.host) ? libs : null; if (!c || await c.match(u.href, { ignoreVary: true })) continue;
      const r = await fetch(u.href, own ? {} : { mode: "cors", credentials: "omit" }); if (r.status === 200) await c.put(u.href, r); } catch (x) {}
  }
  if (!m.light) for (const t of TOOLS) await tool(null, t).catch(() => {});
}
