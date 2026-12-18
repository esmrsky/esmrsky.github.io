#!/usr/bin/env python3
"""Size-matched stand-ins for the estate's Google fonts.

While a web font downloads, the browser draws the text in a local font and then
swaps. The two rarely share widths and line heights, so paragraphs rewrap and the
page jumps. This gives every Google family a "<Family> Fallback" face built from
Arial, Times New Roman or Courier New (Liberation on Linux), scaled and with its
ascent/descent overridden to match the real font, and slots it into the page's
font stacks right after the real family. If the local font isn't there (most
Android phones have no Arial) the face simply fails and the old stack carries on.

Metrics live in tools/font-metrics.json (regular and bold, measured in Chromium against Liberation,
which shares Arial's, Times' and Courier's widths). Safe to run again: it replaces
its own <style id="font-fallbacks"> and never adds a stand-in twice.

    python3 tools/font-fallbacks.py            # write
    python3 tools/font-fallbacks.py --check    # list what would change
"""
import json, os, re, sys, urllib.parse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
METRICS = json.load(open(os.path.join(ROOT, "tools", "font-metrics.json")))
LOCAL = {
    "sans": (['"Arial"', '"ArialMT"', '"Liberation Sans"'],
             ['"Arial Bold"', '"Arial-BoldMT"', '"Liberation Sans Bold"']),
    "serif": (['"Times New Roman"', '"TimesNewRomanPSMT"', '"Liberation Serif"'],
              ['"Times New Roman Bold"', '"TimesNewRomanPS-BoldMT"', '"Liberation Serif Bold"']),
    "mono": (['"Courier New"', '"CourierNewPSMT"', '"Liberation Mono"'],
             ['"Courier New Bold"', '"CourierNewPS-BoldMT"', '"Liberation Mono Bold"']),
}
SKIP_DIRS = {"node_modules", ".git", "classic", "old"}
# Pages where the stand-ins measured worse than the plain swap, phone and desktop
# together (a row of labels or a headline that happens to wrap differently).
# Measured Dec 8 at 390 and 1280px; leave them on the old swap.
SKIP_SITES = {"the-curves-under-the-stages", "fear-of-god-ii", "everything-mid", "same-fire",
              "the-whole", "three-territories", "uncooked", "the-weight-of-rest", "soundings"}
DECL = re.compile(r'(font-family|font|--[\w-]+)(\s*:\s*)([^;{}<]+)', re.I)
GENERIC = re.compile(r'\b(serif|sans-serif|monospace|system-ui|cursive|ui-serif|ui-sans-serif|ui-monospace)\b', re.I)


def faces(fam):
    m = METRICS[fam]
    reg, bold = LOCAL[m["base"]]
    # Latin only, like Google's latin subset: Cyrillic and anything else the web font
    # lacks skips the stand-in and lands on the page's own next font, as before.
    rng = ("U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,"
           "U+0329,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD")
    def tail(k=""):
        g = lambda n: m.get(k + n, m[n])
        return (f'unicode-range:{rng};size-adjust:{g("size")}%;ascent-override:{g("asc")}%;'
                f'descent-override:{g("desc")}%;line-gap-override:{g("gap")}%')
    out = []
    for w, srcs, k in (("100 550", reg, ""), ("551 1000", bold, "b")):
        # bold faces carry their own measurements where Google has a bold to measure
        src = ",".join(f"local({s})" for s in srcs)
        k = k if ("b" + "size") in m and k else ""
        out.append(f'@font-face{{font-family:"{fam} Fallback";src:{src};font-weight:{w};{tail(k)}}}')
    return "".join(out)


def families_in(text):
    found = []
    for u in re.findall(r'https://fonts\.googleapis\.com/css2?\?[^"\'\s)]+', text):
        q = urllib.parse.parse_qs(urllib.parse.urlparse(u.replace("&amp;", "&")).query)
        for f in q.get("family", []):
            name = f.split(":")[0].replace("+", " ")
            if name in METRICS and name not in found:
                found.append(name)
    return found


def add_standins(value, fams, q='"'):
    """Put "<F> Fallback" right after F in one font stack value. q is the quote to
    use: inside a style="" attribute it has to be a single quote."""
    if not (GENERIC.search(value) or "," in value):
        return value
    for f in sorted(fams, key=len, reverse=True):
        fb = f'{q}{f} Fallback{q}'
        pat = re.compile(r'(["\']?)(?<![\w-])' + re.escape(f) + r'(?![\w-])\1(?!\s+Fallback)(?=\s*(,|$|!))')
        def rep(mo):
            after = value[mo.end():mo.end() + len(fb) + 4]
            if f"{f} Fallback" in after:
                return mo.group(0)
            return mo.group(0) + ", " + fb
        value = pat.sub(rep, value)
    return value


def rewrite_css(text, fams, q='"'):
    def rep(mo):
        prop, sep, val = mo.groups()
        if prop.lower() == "font" or prop.lower() == "font-family" or prop.startswith("--"):
            return prop + sep + add_standins(val, fams, q)
        return mo.group(0)
    return DECL.sub(rep, text)


def outside_scripts(text, fn):
    """Apply fn only to the parts of the page outside <script> blocks, so a
    style string that a script builds is never touched."""
    parts = re.split(r'(<script\b.*?</script>)', text, flags=re.S | re.I)
    return "".join(p if i % 2 else fn(p) for i, p in enumerate(parts))


def rewrite_html(text, fams):
    text = outside_scripts(text, lambda t: rewrite_markup(t, fams))
    return add_block(text, fams)


def rewrite_markup(text, fams):
    # inline <style> blocks and style="" attributes
    text = re.sub(r'(<style(?![^>]*id="font-fallbacks")[^>]*>)(.*?)(</style>)',
                  lambda m: m.group(1) + rewrite_css(m.group(2), fams) + m.group(3), text, flags=re.S)
    text = re.sub(r'(style=")([^"]*)(")', lambda m: m.group(1) + rewrite_css(m.group(2), fams, "'") + m.group(3), text)
    return text


def add_block(text, fams):
    block = f'<style id="font-fallbacks">{"".join(faces(f) for f in fams)}</style>'
    if 'id="font-fallbacks"' in text:
        text = re.sub(r'<style id="font-fallbacks">.*?</style>', block, text, flags=re.S)
    else:
        # before the first stylesheet or Google preconnect, so stacks can find it
        mo = re.search(r'<link[^>]+(fonts\.g|stylesheet)', text)
        if mo:
            text = text[:mo.start()] + block + "\n" + text[mo.start():]
        else:
            text = text.replace("</head>", block + "\n</head>", 1)
    return text


def main():
    check = "--check" in sys.argv
    changed = []
    css_fams = {}
    pages = []
    for d, dirs, files in os.walk(ROOT):
        dirs[:] = [x for x in dirs if x not in SKIP_DIRS]
        if os.path.relpath(d, ROOT).split(os.sep)[0] in SKIP_SITES:
            continue
        for fn in files:
            if fn.endswith(".html"):
                pages.append(os.path.join(d, fn))
    for page in sorted(pages):
        text = open(page, encoding="utf-8").read()
        fams = families_in(text)
        # Google links can also sit in a linked stylesheet as @import
        links = []
        for href in re.findall(r'<link[^>]+href="([^"#?]+\.css)', text):
            if href.startswith(("http", "//")):
                continue
            p = os.path.normpath(os.path.join(ROOT, href.lstrip("/")) if href.startswith("/")
                                 else os.path.join(os.path.dirname(page), href))
            if os.path.exists(p) and p.startswith(ROOT):
                links.append(p)
                for f in families_in(open(p, encoding="utf-8").read()):
                    if f not in fams:
                        fams.append(f)
        if not fams:
            continue
        new = rewrite_html(text, fams)
        if new != text:
            changed.append(os.path.relpath(page, ROOT))
            if not check:
                open(page, "w", encoding="utf-8").write(new)
        for p in links:
            css_fams.setdefault(p, set()).update(fams)
    for p, fams in sorted(css_fams.items()):
        text = open(p, encoding="utf-8").read()
        new = rewrite_css(text, fams)
        if new != text:
            changed.append(os.path.relpath(p, ROOT))
            if not check:
                open(p, "w", encoding="utf-8").write(new)
    print(("would change" if check else "changed"), len(changed), "files")
    if "-v" in sys.argv:
        for c in changed:
            print(" ", c)


if __name__ == "__main__":
    main()
