#!/usr/bin/env python3
"""Builds the audio players.

tools/audio.json lists every episode: `s` is its file on the audio host, `t` the title,
`r` marks a Russian one, `n`/`nr` a short heads-up for listeners, `d` seconds (filled in
here), and `live: false` keeps an episode off the site.

    python3 tools/build-audio.py                 write /assets/audio.js and place the players
    python3 tools/build-audio.py --durations DIR fill in `d` from the encoded files in DIR

Run it after rebuilding a page from its own template; it puts the player back where
`place` says and changes nothing when it is already there. Then run tools/build-home.py,
which shows the same list on the home cards."""
import hashlib, json, pathlib, re, subprocess, sys
HUB = pathlib.Path(__file__).resolve().parent.parent
SRC = HUB / 'tools/audio.json'
data = json.loads(SRC.read_text(encoding='utf-8'))
if '--durations' in sys.argv:
    root = pathlib.Path(sys.argv[sys.argv.index('--durations') + 1])
    for p in data['pages'].values():
        for e in p['episodes']:
            f = root / (e['s'] + '.m4a')
            if f.exists():
                e['d'] = round(float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(f)])))
    SRC.write_text(json.dumps(data, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
out = {}
for k, p in data['pages'].items():
    eps = [{x: e[x] for x in ('s', 't', 'd', 'n', 'nr', 'r') if x in e} for e in p['episodes'] if e.get('live')]
    assert all('d' in e for e in eps), f'{k}: run with --durations first'
    if eps: out[k] = {'n': p['name'], 'e': eps}
js = (HUB / 'tools/audio-player.js').read_text(encoding='utf-8')
head, body = js.split('(function () {\n', 1)
js = head + '(function () {\n  var HOST = ' + json.dumps(data['host']) + ', DATA = ' + json.dumps(out, ensure_ascii=False, separators=(',', ':')) + ';\n' + body
(HUB / 'assets/audio.js').write_text(js, encoding='utf-8')
v = lambda f: hashlib.sha256((HUB / f).read_bytes()).hexdigest()[:8]
START, END = '<!-- sh-audio:start -->', '<!-- sh-audio:end -->'
def close_of(s, name, i):
    depth = 0
    for m in re.compile(r'<(/?)%s\b[^>]*>' % name).finditer(s, i):
        depth += -1 if m.group(1) else 1
        if depth == 0: return m.end()
    raise SystemExit(f'no </{name}>')
n = 0
for k, p in data['pages'].items():
    for f in (HUB / k / 'index.html', HUB / k / 'ru/index.html'):
        if not f.exists(): continue
        old = f.read_text(encoding='utf-8')
        s = re.sub(r'\n?' + re.escape(START) + r'.*?' + re.escape(END), '', old, flags=re.S)
        if k in out:
            how, tag, cls = p['place']
            b = s.index('<body')
            m = re.compile(r'<%s\b[^>]*%s[^>]*>' % (tag, re.escape(cls))).search(s, b)
            assert m, f'{f}: nothing matches {p["place"]}'
            at = m.start() if how == 'before' else close_of(s, tag, m.start())
            style = f' style="{p["style"]}"' if p.get('style') else ''
            block = f'{START}<link rel="stylesheet" href="/assets/audio.css?v={v("assets/audio.css")}"><div class="sh-audio" data-audio="{k}"{style}></div><script src="/assets/audio.js?v={v("assets/audio.js")}"></script>{END}'
            s = s[:at] + '\n' + block + s[at:]
        if s != old: f.write_text(s, encoding='utf-8'); n += 1
print(f'audio.js: {sum(len(p["e"]) for p in out.values())} episodes on {len(out)} pages; {n} files changed')
