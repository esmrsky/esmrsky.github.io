// Makes a link-preview image (1200x630) for every piece, in the style of its own hero.
//
//   python3 -m http.server 8765        # from the repo root, in another shell
//   node tools/shoot-og.mjs [base] [outDir] [slug ...]
//
// Each page is opened with no colour-scheme preference, so it shows the theme it
// was designed in. Its hero is then re-set on a clean 1200x630 frame inside the
// page itself, so the page's own fonts, colours and background carry over:
// the kicker, the headline (scaled to fill), the first lines of the lede and,
// when the hero has one, its main graphic on the right. No header, menu,
// banner or switch comes along. Output: <outDir>/<slug>.png at 2x (2400x1260).
//
// THEME=dark shoots each page in its dark theme instead: the browser asks for
// dark, and any saved "...theme" setting the page reads comes back "dark".
// tools/og-dark.py then keeps only the shots that really changed.
import { chromium } from 'playwright';
import fs from 'fs';
import path from 'path';
import { execFileSync } from 'child_process';

const base = (process.argv[2] || 'http://127.0.0.1:8765').replace(/\/$/, '');
const out = process.argv[3] || '/tmp/og-shots';
fs.mkdirSync(out, { recursive: true });
const here = path.dirname(new URL(import.meta.url).pathname);
let slugs = process.argv.slice(4);
if (!slugs.length) slugs = JSON.parse(execFileSync('python3', ['-c',
  'import importlib.util, json, sys; s = importlib.util.spec_from_file_location("b", sys.argv[1]); ' +
  'm = importlib.util.module_from_spec(s); s.loader.exec_module(m); print(json.dumps(m.all_slugs()))',
  path.join(here, 'build-home.py')]).toString()).filter(s => s !== 'ru');

const launch = { args: ['--no-sandbox'] };
if (process.env.CHROMIUM) launch.executablePath = process.env.CHROMIUM;
if (process.env.HTTPS_PROXY) launch.proxy = { server: process.env.HTTPS_PROXY, bypass: 'localhost,127.0.0.1' };
const browser = await chromium.launch(launch);

// Finds the hero's parts and marks them; returns the graphic's box, if any.
function mark() {
  const vis = el => { const r = el.getBoundingClientRect(), s = getComputedStyle(el);
    return r.width > 30 && r.height > 14 && s.visibility !== 'hidden' && s.display !== 'none' && +s.opacity > 0.05; };
  const inChrome = el => { if (el.closest('nav, [role=navigation], .preview-bar, .bar, .topbar, .site-header')) return true;
    for (let a = el; a && a !== document.body; a = a.parentElement) { const p = getComputedStyle(a).position; if (p === 'fixed' || p === 'sticky') return true; }
    return false; };
  let h = [...document.querySelectorAll('h1')].find(e => vis(e) && !inChrome(e) && e.getBoundingClientRect().top + scrollY < 1400);
  if (!h) {
    const hs = [...document.querySelectorAll('h2, [class*=hero] [class*=title], .title')].filter(e => vis(e) && !inChrome(e) && e.getBoundingClientRect().top + scrollY < 1400);
    hs.sort((a, b) => parseFloat(getComputedStyle(b).fontSize) - parseFloat(getComputedStyle(a).fontSize));
    h = hs[0];
  }
  if (!h) return null;
  h.dataset.ogTitle = '1';
  const textish = e => e && vis(e) && !e.querySelector('svg, img, canvas, button, input') && e.textContent.trim().length > 0;
  // kicker: the small line just above the headline (or its wrapper)
  let k = h.previousElementSibling, hp = h;
  while (!k && hp.parentElement && hp.parentElement !== document.body) { hp = hp.parentElement; k = hp.previousElementSibling; }
  if (textish(k) && k.textContent.trim().length < 90 && parseFloat(getComputedStyle(k).fontSize) < parseFloat(getComputedStyle(h).fontSize) * .6) k.dataset.ogKicker = '1';
  // lede: the first real paragraph after the headline
  const hr = h.getBoundingClientRect();
  const ps = [...document.querySelectorAll('p')].filter(p => textish(p) && !inChrome(p) && p.textContent.trim().length > 60 &&
    p.getBoundingClientRect().top >= hr.bottom - 4 && p.getBoundingClientRect().top < hr.bottom + 420);
  if (ps[0]) ps[0].dataset.ogLede = '1';
  // graphic: the largest picture in the first screen that is not the headline's own block
  let best = null, area = 0;
  for (const g of document.querySelectorAll('svg, canvas, img, video, [class*=orb], [class*=figure], figure')) {
    if (inChrome(g) || g.contains(h) || g.closest('[data-og-graphic]')) continue;
    const r = g.getBoundingClientRect();
    if (r.width < 180 || r.height < 140 || r.width > innerWidth * .78 || r.top + scrollY > 1300 || r.bottom + scrollY < 40) continue;
    if (g.closest('a[href]') && r.width < 260) continue;
    const a = r.width * r.height; if (a > area) { area = a; best = g; }
  }
  if (best) { best.dataset.ogGraphic = '1'; const r = best.getBoundingClientRect();
    return { g: [r.left + scrollX, r.top + scrollY, r.width, r.height] }; }
  return { g: null };
}

function compose(graphic) {
  const KEYS = ['font-family', 'font-size', 'font-weight', 'font-style', 'font-variation-settings', 'font-feature-settings', 'line-height',
    'letter-spacing', 'word-spacing', 'text-transform', 'color', 'background-image', 'background-clip', '-webkit-background-clip',
    '-webkit-text-fill-color', '-webkit-text-stroke', 'text-shadow', 'font-optical-sizing', 'display', 'opacity', 'text-decoration', 'mix-blend-mode'];
  const clone = src => {
    const c = src.cloneNode(true);
    const walk = (s, d) => {
      if (s.nodeType !== 1) return;
      const cs = getComputedStyle(s);
      for (const k of KEYS) d.style.setProperty(k, cs.getPropertyValue(k));
      d.style.margin = '0'; d.style.maxWidth = 'none'; d.style.transform = 'none'; d.style.animation = 'none'; d.style.transition = 'none';
      d.style.visibility = 'visible'; d.style.position = 'static'; d.removeAttribute('id'); d.removeAttribute('class');
      if (cs.display === 'block' || cs.display === 'flex' || cs.display === 'grid') d.style.display = s === src ? 'block' : cs.display === 'grid' || cs.display === 'flex' ? 'block' : cs.display;
      for (let i = 0; i < s.children.length; i++) walk(s.children[i], d.children[i]);
    };
    walk(src, c); return c;
  };
  const h = document.querySelector('[data-og-title]');
  const k = document.querySelector('[data-og-kicker]');
  const l = document.querySelector('[data-og-lede]');
  // the hero's backdrop: nearest ancestor that paints a background
  let bgEl = h, bg = null;
  while (bgEl && bgEl !== document.documentElement) {
    const s = getComputedStyle(bgEl);
    const col = s.backgroundColor, img = s.backgroundImage;
    if ((col && !/rgba\(.*,\s*0\)|transparent/.test(col)) || (img && img !== 'none')) { bg = s; break; }
    bgEl = bgEl.parentElement;
  }
  const bodyBg = getComputedStyle(document.body).backgroundColor;
  const rootBg = getComputedStyle(document.documentElement).backgroundColor;
  const base = !/rgba\(.*,\s*0\)|transparent/.test(bodyBg) ? bodyBg : rootBg;
  const f = document.createElement('div');
  f.id = 'og-frame';
  Object.assign(f.style, { position: 'fixed', inset: '0 auto auto 0', width: '1200px', height: '630px', zIndex: 2147483647,
    background: base, overflow: 'hidden', boxSizing: 'border-box', padding: '0', isolation: 'isolate' });
  if (bg) {
    const layer = document.createElement('div');
    Object.assign(layer.style, { position: 'absolute', inset: '0', backgroundColor: bg.backgroundColor, backgroundImage: bg.backgroundImage,
      backgroundSize: bg.backgroundImage.includes('url(') ? 'cover' : bg.backgroundSize, backgroundPosition: bg.backgroundPosition, backgroundRepeat: bg.backgroundRepeat });
    f.appendChild(layer);
  }
  const col = document.createElement('div');
  const textW = graphic ? 640 : 1040;
  Object.assign(col.style, { position: 'absolute', left: '80px', top: '0', bottom: '0', width: textW + 'px', display: 'flex', flexDirection: 'column', justifyContent: 'center', gap: '0' });
  if (k) { const c = clone(k); c.style.marginBottom = '26px'; c.style.fontSize = Math.max(13, Math.min(17, parseFloat(getComputedStyle(k).fontSize) * 1.15)) + 'px'; c.style.whiteSpace = 'nowrap'; c.style.overflow = 'hidden'; c.style.textOverflow = 'ellipsis'; for (const ch of c.children) { ch.style.display = 'inline'; ch.style.marginRight = '1.1em'; } col.appendChild(c); }
  const t = clone(h); t.style.textWrap = 'balance'; t.style.width = 'auto'; t.style.padding = '0'; t.style.background = getComputedStyle(h).backgroundImage !== 'none' ? getComputedStyle(h).backgroundImage : 'none';
  col.appendChild(t);
  let ld = null;
  if (l) { ld = clone(l); Object.assign(ld.style, { marginTop: '28px', fontSize: '22px', lineHeight: '1.45', maxWidth: Math.min(textW, 600) + 'px', display: '-webkit-box', webkitBoxOrient: 'vertical', webkitLineClamp: '3', overflow: 'hidden', textWrap: 'pretty' }); col.appendChild(ld); }
  f.appendChild(col);
  if (graphic) {
    const img = document.createElement('img'); img.src = graphic;
    Object.assign(img.style, { position: 'absolute', right: '64px', top: '50%', transform: 'translateY(-50%)', maxWidth: '400px', maxHeight: '470px', objectFit: 'contain' });
    f.appendChild(img);
  }
  document.body.appendChild(f);
  // scale the headline to fill: as large as fits beside the rest
  const room = 630 - 150 - (k ? 50 : 0) - (ld ? ld.getBoundingClientRect().height + 28 : 0);
  let size = Math.min(textW / 5, 150);
  const fits = () => t.getBoundingClientRect().height <= room && t.scrollWidth <= textW + 2;
  t.style.fontSize = size + 'px'; t.style.lineHeight = getComputedStyle(h).lineHeight.endsWith('px') ? (parseFloat(getComputedStyle(h).lineHeight) / parseFloat(getComputedStyle(h).fontSize)).toFixed(3) : getComputedStyle(h).lineHeight;
  for (const el of t.querySelectorAll('*')) el.style.fontSize = (parseFloat(el.style.fontSize) / parseFloat(getComputedStyle(h).fontSize)).toFixed(3) + 'em';
  while (!fits() && size > 34) { size -= 3; t.style.fontSize = size + 'px'; }
  if (ld && !fits()) { ld.remove(); }
  return size;
}

// MOTION=reduce shoots with reduced motion asked for; SETTLE=<ms> waits longer first.
// "plain:<slug>" skips the re-set and shoots the page's own first screen with its bars hidden,
// for heroes whose headline is built from moving pieces that do not survive a copy.
const HIDE = `nav,[role=navigation],[role=banner],.preview-bar,.skip,.skip-link,.lang,.lang-switch,.theme,.theme-toggle,#themeBtn,.progress,.toast{display:none!important}
  *{animation-play-state:paused!important;scroll-behavior:auto!important}`;
async function plain(p, slug) {
  await p.setViewportSize({ width: 1200, height: 630 });
  await p.addStyleTag({ content: HIDE });
  await p.evaluate(() => { for (const el of document.querySelectorAll('body *')) { const s = getComputedStyle(el);
    if ((s.position === 'fixed' || s.position === 'sticky') && el.getBoundingClientRect().height < 140) el.style.setProperty('display', 'none', 'important'); } });
  await p.waitForTimeout(700);
  await p.screenshot({ path: path.join(out, `${slug}.png`) });
}
async function one(slug) {
  const isPlain = slug.startsWith('plain:'); slug = slug.replace(/^plain:/, '');
  const dark = process.env.THEME === 'dark';
  const ctx = await browser.newContext({ viewport: { width: 1280, height: 800 }, deviceScaleFactor: 2, colorScheme: dark ? 'dark' : 'no-preference',
    reducedMotion: process.env.MOTION === 'reduce' ? 'reduce' : 'no-preference' });
  await ctx.addInitScript(() => { try { localStorage.clear(); } catch (e) {} });
  if (dark) await ctx.addInitScript(() => {
    try { const g = Storage.prototype.getItem;
      Storage.prototype.getItem = function (k) { return /theme/i.test(k) ? 'dark' : g.call(this, k); }; } catch (e) {}
  });
  const p = await ctx.newPage();
  try {
    try { await p.goto(`${base}/${slug}/`, { waitUntil: 'networkidle', timeout: 25000 }); } catch (e) {}
    await p.waitForTimeout(+process.env.SETTLE || 2600);   // let entrance animations land (SETTLE=ms for slow ones)
    if (isPlain) { await plain(p, slug); console.log('plain', slug); await ctx.close(); return; }
    const m = await p.evaluate(mark);
    if (!m) {   // no hero headline (an app or a slide deck): the first screen as it stands, minus its bars
      await p.setViewportSize({ width: 1200, height: 630 }); await p.waitForTimeout(800);
      await p.screenshot({ path: path.join(out, `${slug}.png`) });
      console.log('plain', slug); await ctx.close(); return; }
    let graphic = null;
    if (m.g) {
      await p.evaluate(() => document.querySelector('[data-og-graphic]').scrollIntoView({ block: 'center' }));
      await p.waitForTimeout(700);
      const box = await p.evaluate(() => { const r = document.querySelector('[data-og-graphic]').getBoundingClientRect();
        return { x: Math.max(0, r.left), y: Math.max(0, r.top), width: Math.min(r.width, innerWidth - Math.max(0, r.left)), height: Math.min(r.height, innerHeight - Math.max(0, r.top)) }; });
      if (box.width > 100 && box.height > 80) graphic = 'data:image/png;base64,' + (await p.screenshot({ clip: box, omitBackground: true })).toString('base64');
    }
    await p.setViewportSize({ width: 1200, height: 630 });
    await p.evaluate(() => scrollTo(0, 0));
    const size = await p.evaluate(compose, graphic);
    await p.waitForTimeout(500);
    await p.screenshot({ path: path.join(out, `${slug}.png`), clip: { x: 0, y: 0, width: 1200, height: 630 } });
    console.log('ok  ', slug, size, m.g ? 'graphic' : '');
  } catch (e) { console.log('fail', slug, e.message.slice(0, 140)); }
  await ctx.close();
}
const q = [...slugs];
await Promise.all(Array.from({ length: 4 }, async () => { while (q.length) await one(q.shift()); }));
await browser.close();
