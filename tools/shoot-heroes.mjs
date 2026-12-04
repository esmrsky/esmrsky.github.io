// Shoots the top of every piece on the home for tools/hero-art.py.
//
//   python3 -m http.server 8765        # from the repo root, in another shell
//   node tools/shoot-heroes.mjs [base] [outDir]
//
// base defaults to http://127.0.0.1:8765 and outDir to /tmp/hero-shots.
// Each piece gets <slug>.png (1280x800 at 2x, light theme) and an entry in
// meta.json with the box of its largest headline, which the crop centres on.
// Pieces that live in their own repos (soundlab-mixing-academy, happy-heisenberg)
// need that repo's built pages served at the same path; anything that fails to
// load is skipped and its card falls back to its icon.
// Needs Playwright; set CHROMIUM to a Chromium binary if Playwright has none.
import { chromium } from 'playwright';
import fs from 'fs';
import path from 'path';
import { execFileSync } from 'child_process';

const base = (process.argv[2] || 'http://127.0.0.1:8765').replace(/\/$/, '');
const out = process.argv[3] || '/tmp/hero-shots';
fs.mkdirSync(out, { recursive: true });

// every slug the home links to, read from the build script's shelves
const here = path.dirname(new URL(import.meta.url).pathname);
const slugs = JSON.parse(execFileSync('python3', ['-c',
  'import importlib.util, json, sys; s = importlib.util.spec_from_file_location("b", sys.argv[1]); ' +
  'm = importlib.util.module_from_spec(s); s.loader.exec_module(m); print(json.dumps(m.all_slugs()))',
  path.join(here, 'build-home.py')]).toString());

const launch = { args: ['--no-sandbox'] };
if (process.env.CHROMIUM) launch.executablePath = process.env.CHROMIUM;
if (process.env.HTTPS_PROXY) launch.proxy = { server: process.env.HTTPS_PROXY, bypass: 'localhost,127.0.0.1' };
const browser = await chromium.launch(launch);
const meta = {};

async function one(slug) {
  const ctx = await browser.newContext({ viewport: { width: 1280, height: 800 }, deviceScaleFactor: 2, colorScheme: 'light' });
  const p = await ctx.newPage();
  try {
    try { await p.goto(`${base}/${slug}/`, { waitUntil: 'networkidle', timeout: 25000 }); } catch (e) {}
    await p.waitForTimeout(2200);
    await p.screenshot({ path: path.join(out, `${slug}.png`) });
    meta[slug] = await p.evaluate(() => {
      const hs = [...document.querySelectorAll('h1, h2, [class*=hero] [class*=title], .title')].filter(h => {
        const r = h.getBoundingClientRect(), s = getComputedStyle(h);
        return r.width > 40 && r.height > 20 && r.top < 760 && r.bottom > 0 && s.visibility !== 'hidden' && +s.opacity > 0.05;
      });
      hs.sort((a, b) => parseFloat(getComputedStyle(b).fontSize) - parseFloat(getComputedStyle(a).fontSize));
      const r = hs[0] ? hs[0].getBoundingClientRect() : null;
      return { h: r ? [r.left, r.top, r.width, r.height] : null, fs: hs[0] ? parseFloat(getComputedStyle(hs[0]).fontSize) : 0 };
    });
    console.log('ok  ', slug);
  } catch (e) { console.log('fail', slug, e.message.slice(0, 120)); }
  await ctx.close();
}

const q = [...slugs];
await Promise.all(Array.from({ length: 4 }, async () => { while (q.length) await one(q.shift()); }));
fs.writeFileSync(path.join(out, 'meta.json'), JSON.stringify(meta, null, 1));
await browser.close();
