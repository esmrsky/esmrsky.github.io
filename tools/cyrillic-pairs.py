#!/usr/bin/env python3
"""Cyrillic letters for the hub's Latin-only fonts, written into each page.

Many of the hub's display and text faces (Fraunces, Newsreader, Instrument
Sans, Bricolage Grotesque ...) have no Cyrillic, so Russian letters fell back to
whatever system font the phone had. This gives each of those family names extra
@font-face rules limited to the Cyrillic range, drawn from a partner face that has
Cyrillic and a similar build. Latin keeps the original font, Russian letters use
the partner, no font stack changes, and a file only downloads when a page
actually shows Cyrillic.

The rule that makes it safe: the browser merges two faces of one family only when
their font-style, font-weight and font-stretch are exactly the same. If they
differ it picks one face for all the text, and Latin set in a face that has only
Cyrillic falls to Arial. So nothing is guessed or shared between pages: for every
page this reads the CSS the page's own fonts come from (Google Fonts links anywhere
in the page, its @font-face rules, its local stylesheets) and copies the descriptors
word for word into <style id="cyrillic-pairs">, in the page's head.

A partner with no italic (Golos Text, Onest, Oswald) would turn Russian emphasis
upright, so there the upright partner goes into the page's "<Family> Fallback" (see
tools/font-fallbacks.py), which has no italic either, and the browser slants it.

Run it after adding a page or changing a page's fonts (after font-fallbacks.py, if you
run that too); then check with tools/font-check.mjs. Safe to run again: it replaces its own block. It covers
every page that loads /assets/kit.css, English and Russian, plus the source files
those pages are built from. assets/kit-cyrillic.css is written the same way for the
typefaces the verse panel offers (assets/scripture-popover.js), and only that panel loads it.

  python3 tools/cyrillic-pairs.py              # every page; needs network for Google's CSS
  python3 tools/cyrillic-pairs.py judgment     # these folders or files
  python3 tools/cyrillic-pairs.py --check      # list what would change, write nothing
"""
import os
import re
import subprocess
import sys
import urllib.parse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets", "kit-cyrillic.css")
POPOVER = os.path.join(ROOT, "assets", "scripture-popover.js")
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"

# partner faces: Google Fonts family spec (with every weight and italic it has)
PARTNERS = {
    "Literata": "Literata:ital,opsz,wght@0,7..72,200..900;1,7..72,200..900",
    "Source Serif 4": "Source Serif 4:ital,opsz,wght@0,8..60,200..900;1,8..60,200..900",
    "Playfair Display": "Playfair Display:ital,wght@0,400..900;1,400..900",
    "Golos Text": "Golos Text:wght@400..900",
    "Onest": "Onest:wght@100..900",
    "JetBrains Mono": "JetBrains Mono:ital,wght@0,100..800;1,100..800",
    "Oswald": "Oswald:wght@200..700",
    "Roboto Condensed": "Roboto Condensed:ital,wght@0,100..900;1,100..900",
    "Forum": "Forum:wght@400",
}

# Latin-only family on the hub -> partner with Cyrillic, chosen by build
PAIRS = {
    "Fraunces": "Literata",             # soft text/display serif
    "Newsreader": "Literata",           # editorial text serif with optical sizes
    "Crimson Pro": "Source Serif 4",    # old-style text serif
    "Frank Ruhl Libre": "Source Serif 4",
    "Instrument Serif": "Playfair Display",  # high-contrast display serif
    "Libre Caslon Display": "Playfair Display",
    "Instrument Sans": "Golos Text",    # plain grotesques
    "Schibsted Grotesk": "Golos Text",
    "Hanken Grotesk": "Golos Text",
    "Public Sans": "Golos Text",
    "Archivo": "Golos Text",
    "Chivo": "Golos Text",
    "Atkinson Hyperlegible": "Golos Text",
    "Atkinson Hyperlegible Next": "Golos Text",
    "Host Grotesk": "Onest",
    "Bricolage Grotesque": "Onest",     # grotesques with more character
    "Space Grotesk": "Onest",
    "Outfit": "Onest",
    "Figtree": "Onest",
    "DM Sans": "Onest",
    "Plus Jakarta Sans": "Onest",
    "Space Mono": "JetBrains Mono",     # monos
    "Chivo Mono": "JetBrains Mono",
    "Anton": "Oswald",                  # condensed display
    "Barlow Condensed": "Roboto Condensed",
    "Barlow Semi Condensed": "Roboto Condensed",
    "Barlow": "Golos Text",
    "Bodoni Moda": "Playfair Display",  # high-contrast serifs
    "DM Serif Display": "Playfair Display",
    "Cinzel": "Forum",                  # Roman capitals
    "Epilogue": "Golos Text",
    "Gabarito": "Onest",
    "Sora": "Onest",
    "JetBrains Mono": "JetBrains Mono",  # has its own; for pages that host only the Latin half
}


GOOGLE = re.compile(r"https://fonts\.googleapis\.com/css2?\?[^\"'\s)<>]+")
FACE = re.compile(r"@font-face\s*\{(.*?)\}", re.S)
OLD_LINK = re.compile(r'<link rel="stylesheet" href="/assets/kit-cyrillic\.css"[^>]*>\n?')
BLOCK = re.compile(r'<style id="cyrillic-pairs">.*?</style>\n?', re.S)
KIT = re.compile(r'<link rel="stylesheet" href="/assets/kit\.css"[^>]*>\n?')
_fetched = {}


def fetch(url):
    if url not in _fetched:
        # curl, because python.org's Python on a Mac has no root certificates
        _fetched[url] = subprocess.run(["curl", "-sSf", "--retry", "2", "-m", "30", "-A", UA, url],
                                       capture_output=True, text=True, check=True).stdout
    return _fetched[url]


def prop(body, name, default=""):
    m = re.search(r"(?:^|[;\s])" + name + r"\s*:\s*([^;]+)", body)
    return re.sub(r"\s+", " ", m.group(1)).strip() if m else default


def partner_src(spec):
    """{style: (src, unicode-range)} of a partner's Cyrillic files."""
    url = "https://fonts.googleapis.com/css2?family=" + urllib.parse.quote(spec, safe=":,;@.") + "&display=swap"
    got = {}
    for label, body in re.findall(r"/\*\s*([\w-]+)\s*\*/\s*@font-face\s*\{(.*?)\}", fetch(url), re.S):
        if label == "cyrillic":
            got[prop(body, "font-style")] = (prop(body, "src"), prop(body, "unicode-range").replace(", ", ","))
    if not got:
        raise SystemExit(f"no cyrillic faces for {spec}")
    return got


def declared(css):
    """{family: [(style, weight, stretch), ...]} for the faces in some CSS, leaving
    out families that already bring their own Cyrillic."""
    fams, own = {}, set()
    for body in FACE.findall(css):
        key = (prop(body, "font-style", "normal"), prop(body, "font-weight", "400"), prop(body, "font-stretch"))
        name = prop(body, "font-family").strip("\"'")
        faces = fams.setdefault(name, [])
        if key not in faces:
            faces.append(key)
        if re.search(r"U\+0?4[0-4]", prop(body, "unicode-range"), re.I):
            own.add(name)
    return {name: faces for name, faces in fams.items() if name not in own}


def page_css(text, path):
    """Every stylesheet that can declare a font for this page, as one string."""
    text = BLOCK.sub("", text)
    out = [text]
    for href in re.findall(r'<link[^>]+href="([^"#?]+\.css)', text):
        if href.startswith(("http", "//")) or href.endswith("/kit-cyrillic.css"):
            continue
        p = os.path.join(ROOT, href.lstrip("/")) if href.startswith("/") else os.path.join(os.path.dirname(path), href)
        if os.path.isfile(p):
            with open(p, encoding="utf-8") as f:
                out.append(f.read())
    css = "\n".join(out)
    urls = dict.fromkeys(u.replace("&amp;", "&") for u in GOOGLE.findall(css))
    return "\n".join([css] + [fetch(u) for u in urls])


def partner_faces(css):
    """@font-face rules that add Cyrillic to the Latin-only families in this CSS."""
    fams, out = declared(css), []
    for fam, partner in PAIRS.items():
        src = partner_src(PARTNERS[partner])
        spare = fams.get(fam + " Fallback", [])
        faces = []
        for style, weight, stretch in fams.get(fam, []):
            if style in src or not spare:
                faces.append((fam, style, weight, stretch))
            else:
                faces += [(fam + " Fallback",) + f for f in spare]
        for name, style, weight, stretch in dict.fromkeys(faces):
            url, rng = src.get(style, src["normal"])
            out.append(f"@font-face{{font-family:'{name}';font-style:{style};font-weight:{weight};"
                       + (f"font-stretch:{stretch};" if stretch else "")
                       + f"font-display:swap;src:{url};unicode-range:{rng}}}")
    return "\n".join(out)


def rewrite(text, path):
    faces = partner_faces(page_css(text, path))
    block = f'<style id="cyrillic-pairs">\n{faces}\n</style>\n' if faces else ""
    for spot in (BLOCK, OLD_LINK):
        if spot.search(text):
            return spot.sub(lambda m: block, text, count=1)
    kit = KIT.search(text)
    return text[:kit.end()] + block + text[kit.end():] if kit else text


def pages(only):
    listed = subprocess.run(["git", "ls-files", "-co", "--exclude-standard", "*.html"], cwd=ROOT, capture_output=True, text=True, check=True)
    for rel in listed.stdout.split("\n"):
        if rel and (not only or any(rel == o or rel.startswith(o.rstrip("/") + "/") for o in only)):
            with open(os.path.join(ROOT, rel), encoding="utf-8", newline="") as f:
                text = f.read()
            if KIT.search(text):
                yield rel, text


def main():
    check = "--check" in sys.argv
    only = [a for a in sys.argv[1:] if not a.startswith("--")]
    changed, seen = [], 0

    def put(rel, old, new):
        if new != old:
            changed.append(rel)
            if not check:
                with open(os.path.join(ROOT, rel), "w", encoding="utf-8", newline="") as f:
                    f.write(new)

    for rel, text in pages(only):
        seen += 1
        put(rel, text, rewrite(text, os.path.join(ROOT, rel)))
    if not only:
        with open(POPOVER, encoding="utf-8") as f:
            joined = re.sub(r"'\s*\+\s*'", "", f.read())
        panel = "\n".join(fetch(u) for u in GOOGLE.findall(joined))
        old = open(OUT, encoding="utf-8").read() if os.path.exists(OUT) else ""
        put(os.path.relpath(OUT, ROOT), old,
            "/* Cyrillic letters for the typefaces the verse panel offers. Generated by\n"
            "   tools/cyrillic-pairs.py; do not edit by hand. Pages carry their own block. */\n"
            + partner_faces(panel) + "\n")
    print(f"{seen} pages, {'would change' if check else 'changed'} {len(changed)} files")
    for c in changed:
        print(" ", c)


if __name__ == "__main__":
    main()
