#!/usr/bin/env python3
"""Each piece's own colours, and a dark picture where its page has a dark theme.

    THEME=dark node tools/shoot-og.mjs http://127.0.0.1:8765 /tmp/og-dark   # optional, for dark pictures
    python3 tools/site-colours.py [/tmp/og-dark]

Writes home/art/colours.json: for every piece with a link-preview image in og/,
its page background (bg), its strongest colour (ac) and whether the picture is
dark. The home tints each card from these, not from its shelf.

Given a folder of dark-theme shots, a shot is kept only when the page really
changed: a light picture whose dark shot is dark. Those become
og/<slug>-d.webp (1200x630) and og/<slug>-d-s.webp (600x315), which the home
shows in dark mode. A page with no dark theme keeps its one picture.
"""
import colorsys, importlib.util, json, os, sys
from collections import defaultdict
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HERE = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location("hero_art", os.path.join(HERE, "hero-art.py"))
ha = importlib.util.module_from_spec(_s)
_s.loader.exec_module(ha)

OG = os.path.join(ROOT, "og")
OUT = os.path.join(ROOT, "home", "art", "colours.json")
DARK = sys.argv[1] if len(sys.argv) > 1 else None
# Pages whose hero the shooter re-sets badly in dark (letters stacked, lines overlapping):
# shoot them as "plain:<slug>" with THEME=dark, which keeps the page's own first screen.
PLAIN_DARK = {"faith", "feedback-loops", "measured", "rendered", "two-hundred-milliseconds"}
SKIP_DARK = set()
# Pages whose picture is ink on paper: their key colour, read by hand from each page's own CSS.
HAND = {
    "before-the-mountains": "#B0552B",  # --in, the "in time" terracotta
    "feedback-loops": "#5B4FD6",        # --ch, the first loop's violet
    "loop-atlas": "#2454FF",            # --cobalt
    "rendered": "#FF3B30",              # --head, the headline red
    "still-awake": "#2933F0",           # --blue, the first plate
}


def neutral(h):
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))
    _, l, sat = colorsys.rgb_to_hls(r, g, b)
    return sat < .25 or l < .12 or l > .85


def strongest_hue(im):
    """The commonest saturated colour in a picture (its highlight or key), or None when it has none."""
    im = im.convert("RGB").resize((600, 315))
    px, (w, h) = im.load(), im.size
    buckets = defaultdict(list)
    for y in range(0, h, 2):
        for x in range(0, w, 2):
            r, g, b = px[x, y]
            hu, l, sat = colorsys.rgb_to_hls(r / 255, g / 255, b / 255)
            if sat > .35 and .18 < l < .72:
                buckets[int(hu * 18)].append((r, g, b))
    if not buckets:
        return None
    v = max(buckets.values(), key=len)
    if len(v) < (w // 2) * (h // 2) * .001:
        return None
    return "#%02X%02X%02X" % tuple(sum(c[i] for c in v) // len(v) for i in range(3))


def main():
    art = json.load(open(os.path.join(ROOT, "home", "art", "art.json")))
    old = json.load(open(OUT)) if os.path.exists(OUT) else {}
    res = {}
    for f in sorted(os.listdir(OG)):
        if not f.endswith(".webp") or f.endswith("-s.webp") or f.endswith("-d.webp"):
            continue
        slug = f[:-5]
        im = Image.open(os.path.join(OG, f)).convert("RGB")
        bg, ac = ha.palette(im)
        if slug in ha.ACCENT:
            ac = ha.rgb(ha.ACCENT[slug])
        elif slug in art:  # the first-screen shots gave these; keep them so the spines and cards agree
            ac = ha.rgb(art[slug]["ac"])
        row = {"ac": ha.hx(ac), "bg": ha.hx(bg), "dark": ha.lum(bg) < .18}
        d_ok = os.path.exists(os.path.join(OG, slug + "-d.webp"))
        if slug in SKIP_DARK:
            for x in ("-d.webp", "-d-s.webp"):
                if os.path.exists(os.path.join(OG, slug + x)):
                    os.remove(os.path.join(OG, slug + x))
            d_ok = False
        elif DARK and os.path.exists(os.path.join(DARK, slug + ".png")):
            dim = Image.open(os.path.join(DARK, slug + ".png")).convert("RGB").resize((1200, 630), Image.LANCZOS)
            dbg, _ = ha.palette(dim)
            if not row["dark"] and ha.lum(dbg) < .06:
                dim.save(os.path.join(OG, slug + "-d.webp"), "WEBP", quality=72, method=6)
                dim.resize((600, 315), Image.LANCZOS).save(os.path.join(OG, slug + "-d-s.webp"), "WEBP", quality=74, method=6)
                d_ok = True
                row["dbg"] = ha.hx(dbg)
            elif d_ok:  # the page lost its dark theme since: drop the old dark picture
                for x in ("-d.webp", "-d-s.webp"):
                    os.remove(os.path.join(OG, slug + x))
                d_ok = False
        elif slug in old and old[slug].get("darkart") is False:
            d_ok = False
        if d_ok and "dbg" not in row and old.get(slug, {}).get("dbg"):
            row["dbg"] = old[slug]["dbg"]
        row["darkart"] = d_ok
        if slug in HAND:
            row["ac"] = HAND[slug]
        elif neutral(row["ac"]):  # the page's accent is ink or paper: take its picture's colour, else the shelf's
            pick = strongest_hue(im) or (d_ok and strongest_hue(Image.open(os.path.join(OG, slug + "-d.webp"))))
            row["ac"] = pick or None
        res[slug] = row
    json.dump(res, open(OUT, "w"), indent=1, sort_keys=True)
    print(f"{len(res)} pieces, {sum(r['darkart'] for r in res.values())} with a dark picture, "
          f"{sum(r['dark'] for r in res.values())} dark already")


if __name__ == "__main__":
    main()
