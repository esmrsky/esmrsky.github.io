// Which font does each page really use? Lists every place where text is not drawn
// in the first font its CSS names (or, for Russian letters, in that font's partner
// from tools/cyrillic-pairs.py). Chrome itself reports the font; nothing is judged by eye.
//
//   python3 -m http.server 8835 --bind 127.0.0.1     # from the repo root, in another shell
//   node tools/font-check.mjs                        # every page
//   node tools/font-check.mjs judgment focus/ru      # these pages
//   node tools/font-check.mjs --part 1/4             # a quarter of the pages
//   options: --base http://127.0.0.1:8835  --tabs 4  --json out.json
//
// For each distinct font setting on a page (family, weight, width, slant) it draws
// a Latin and a Cyrillic word with that setting, only for the alphabets the text
// really has, and asks Chrome which font drew them. Text built or hidden by scripts
// counts once it is in the page. System fonts named first (Georgia, system-ui) pass.
// Exits 1 if anything falls back. Needs Playwright (set PLAYWRIGHT to its folder if
// it is not installed here) and a network for Google Fonts.
import fs from 'fs';
import path from 'path';
import { createRequire } from 'module';
import { fileURLToPath } from 'url';
import { execFileSync } from 'child_process';

const { chromium } = createRequire(import.meta.url)(process.env.PLAYWRIGHT || 'playwright');
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const args = process.argv.slice(2);
const opt = (name, fallback) => { const i = args.indexOf('--' + name); return i < 0 ? fallback : args.splice(i, 2)[1]; };
const base = opt('base', 'http://127.0.0.1:8835').replace(/\/$/, '');
const tabs = +opt('tabs', 4), json = opt('json', ''), [part, of] = opt('part', '1/1').split('/').map(Number);

const pairsPy = fs.readFileSync(path.join(root, 'tools/cyrillic-pairs.py'), 'utf8');
const pairs = Object.fromEntries([...pairsPy.split('PAIRS = {')[1].split('\n}')[0].matchAll(/"([^"]+)":\s*"([^"]+)"/g)].map(m => [m[1], m[2]]));

const isPage = f => { const s = fs.readFileSync(path.join(root, f), 'utf8'); return s.includes('/assets/kit.css') && !/http-equiv="refresh"/i.test(s); };
const pages = (args.length
  ? args.map(a => a.endsWith('.html') ? a : path.join(a, 'index.html'))
  : execFileSync('git', ['ls-files', '*.html'], { cwd: root }).toString().trim().split('\n').filter(isPage)
).filter((_, i) => i % of === part - 1);

const SYSTEM = /^(-apple-system|blinkmacsystemfont|system-ui|ui-.*|serif|sans-serif|monospace|cursive|georgia|arial|helvetica.*|times.*|courier.*|menlo|sf .*|segoe ui|palatino.*|iowan.*|charter)$/i;
const squash = s => s.toLowerCase().replace(/[^a-z0-9]/g, '');

// runs in the page: one probe word per font setting and alphabet
function addProbes() {
  const seen = new Map(), box = document.createElement('div');
  box.id = 'font-check';
  box.style.cssText = 'position:absolute;left:0;top:0;visibility:hidden;white-space:nowrap';
  for (const el of document.body.querySelectorAll('*')) {
    if (el.closest('script,style,noscript,template,svg,math,mjx-container,select,iframe,.esv-face-opt')) continue;   // formulas; the verse panel's typeface buttons, whose fonts load when it opens
    const text = [...el.childNodes].filter(n => n.nodeType === 3).map(n => n.data).join('');
    if (!text.trim()) continue;
    const cs = getComputedStyle(el), tag = (el.closest('h1,h2,h3,p,li,summary,button,label') || { localName: 'other' }).localName;
    for (const [script, re, word] of [['Latin', /[a-z]/ig, 'Hamburgefonstiv'], ['Cyrillic', /[а-яё]/ig, 'Съешьбулок']]) {
      const chars = (text.match(re) || []).length;
      if (!chars) continue;
      const key = [script, cs.fontFamily, cs.fontWeight, cs.fontStretch, cs.fontStyle].join('|');
      let row = seen.get(key);
      if (!row) {
        const probe = document.createElement('span');
        probe.textContent = word;
        for (const p of ['fontFamily', 'fontWeight', 'fontStretch', 'fontStyle', 'fontVariationSettings', 'fontOpticalSizing']) probe.style[p] = cs[p];
        probe.style.cssText += ';font-size:100px;letter-spacing:0;display:inline-block';
        box.append(probe);
        seen.set(key, row = { script, family: cs.fontFamily.split(',')[0].replace(/["']/g, '').trim(), weight: cs.fontWeight, stretch: cs.fontStretch, style: cs.fontStyle, chars: 0, tags: {}, eg: text.trim().replace(/\s+/g, ' ').slice(0, 40) });
      }
      row.chars += chars;
      row.tags[tag] = (row.tags[tag] || 0) + 1;
    }
  }
  document.body.append(box);
  return [...seen.values()];
}

async function measure(context, file) {
  const page = await context.newPage();
  try {
    const url = `${base}/${file.replace(/index\.html$/, '')}`;
    const res = await page.goto(url, { waitUntil: 'load', timeout: 30000 });
    if (!res.ok()) throw new Error('HTTP ' + res.status());
    const settle = () => page.evaluate(() => Promise.race([document.fonts.ready, new Promise(r => setTimeout(r, 8000))]));
    await settle();
    await page.waitForTimeout(400);
    const rows = await page.evaluate(addProbes);
    await page.waitForTimeout(150);          // layout asks for the fonts the probes need
    await settle();
    const widths = await page.evaluate(() => [...document.querySelectorAll('#font-check > span')].map(s => Math.round(s.getBoundingClientRect().width)));
    const cdp = await context.newCDPSession(page);
    await cdp.send('DOM.enable'); await cdp.send('CSS.enable');
    const { root: doc } = await cdp.send('DOM.getDocument');
    const { nodeIds } = await cdp.send('DOM.querySelectorAll', { nodeId: doc.nodeId, selector: '#font-check > span' });
    for (const [i, nodeId] of nodeIds.entries()) {
      const { fonts } = await cdp.send('CSS.getPlatformFontsForNode', { nodeId });
      const r = rows[i], names = fonts.map(f => f.familyName);
      const wanted = [r.family, ...(r.script === 'Cyrillic' && pairs[r.family] ? [pairs[r.family]] : [])].map(squash);
      Object.assign(r, { page: file, width: widths[i], used: names.join(' + '), ok: SYSTEM.test(r.family) || names.every(n => wanted.some(w => squash(n).startsWith(w))) });
    }
    return rows;
  } catch (e) {
    return [{ page: file, ok: false, script: '', family: '', used: 'NOT MEASURED: ' + e.message.split('\n')[0], weight: '', tags: {}, chars: 0, eg: '' }];
  } finally { await page.close(); }
}

const browser = await chromium.launch({ channel: 'chrome' });
const context = await browser.newContext({ viewport: { width: 1280, height: 900 }, reducedMotion: 'reduce' });
const allowed = /^(127\.0\.0\.1|localhost|fonts\.(googleapis|gstatic)\.com|cdn\.jsdelivr\.net|cdn\.tailwindcss\.com|unpkg\.com)$/;
await context.route(u => !allowed.test(u.hostname), r => r.abort());  // styles and fonts only: no visit counts, verses or audio
const all = [], queue = [...pages];
await Promise.all(Array.from({ length: tabs }, async () => { while (queue.length) all.push(...await measure(context, queue.shift())); }));
await browser.close();

all.sort((a, b) => a.page.localeCompare(b.page));
if (json) fs.writeFileSync(json, JSON.stringify(all, null, 1));
const bad = all.filter(r => !r.ok);
for (const r of bad) console.log([r.page, r.script, `${r.family} ${r.weight}${r.style === 'italic' ? ' italic' : ''}`, '-> ' + r.used, Object.entries(r.tags).map(([t, n]) => `${t}×${n}`).join(' '), `"${r.eg}"`].join(' | '));
console.log(`${pages.length} pages, ${all.length} font settings, ${bad.length} not in their own font (${new Set(bad.map(r => r.page)).size} pages)`);
process.exit(bad.length ? 1 : 0);
