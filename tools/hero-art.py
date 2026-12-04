#!/usr/bin/env python3
"""Turns hero screenshots into the card art and colours on the shelved home.

    node tools/shoot-heroes.mjs   # writes 2x screenshots + headline boxes to /tmp/hero-shots
    python3 tools/hero-art.py     # crops each around its headline, writes home/art/

For every piece it writes home/art/<slug>.webp (1120x700), <slug>-s.webp (560x350)
and one entry in home/art/art.json: the page's background (bg), its strongest
colour (ac) and a readable ink for text set on that colour (on).
Pages whose own headline is too small to frame are shown whole (FULL).
"""
import colorsys, json, os, sys
from collections import Counter
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHOTS = sys.argv[1] if len(sys.argv) > 1 else "/tmp/hero-shots"
OUT = os.path.join(ROOT, "home", "art")

FULL = {"most-best-verses", "interchange", "lineage", "rose-window", "spirit-soul-body", "tuned",
        "coding-agents-guide", "soundlab-mixing-academy", "atlas-v2", "best-verses-v0",
        "something-in-the-air", "judgment", "one-shape"}

# Where the strongest colour on screen is not the one the page is known by.
ACCENT = {
    "salvation": "#E2AE4F", "the-word": "#3F9A53", "ecclesia": "#E07A1F", "faith": "#9C6B2E",
    "received": "#2E9C55", "specimens": "#C8452C", "never-done": "#C9562F",
    "the-curves-under-the-stages": "#C65C30", "how-to-teach": "#B8452A", "one-shape": "#A6552F",
    "architecture-of-desire": "#3A59BD", "the-atlas": "#B4472F", "vine-and-branches": "#C29A5B",
    "one-accord": "#C9A55E", "colour-of-middle-c": "#C48A2E", "sleep-rest-peace": "#5B4BD6",
    "fear-of-god-ii": "#C9773B", "the-whole": "#B5452F", "focus": "#1E7A47", "atlas-v2": "#4A57A8",
    "coding-agents-guide": "#E58A3A", "inner-room": "#B08A55", "throughline": "#C9A04A",
}


def lum(c):
    def ch(v):
        v /= 255
        return v / 12.92 if v <= .03928 else ((v + .055) / 1.055) ** 2.4
    r, g, b = c
    return .2126 * ch(r) + .7152 * ch(g) + .0722 * ch(b)


def contrast(a, b):
    la, lb = sorted((lum(a), lum(b)), reverse=True)
    return (la + .05) / (lb + .05)


def hx(c):
    return "#%02X%02X%02X" % tuple(c)


def rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def box_for(slug, m):
    if slug in FULL or not m.get("h") or m.get("fs", 0) < 44:
        return (0, 0, 1280, 800)
    x, y, w, h = m["h"]
    W = min(1280, max(760, w + 200))
    H = W / 1.6
    left = min(max(0, x + w / 2 - W / 2), 1280 - W)
    top = min(max(36 if H < 760 else 0, y + h / 2 - .45 * H), 800 - H)
    return (left, top, left + W, top + H)


def palette(im):
    px = list(im.resize((280, 175)).getdata())
    cnt = Counter((r // 12, g // 12, b // 12) for r, g, b in px)
    key = cnt.most_common(1)[0][0]
    sel = [p for p in px if (p[0] // 12, p[1] // 12, p[2] // 12) == key]
    bg = tuple(sum(c[i] for c in sel) // len(sel) for i in range(3))
    bins, members = Counter(), {}
    for p in px:
        h, s, v = colorsys.rgb_to_hsv(*[x / 255 for x in p])
        if s > .38 and v > .28:
            k = int(h * 18) % 18
            bins[k] += s * v
            members.setdefault(k, []).append(p)
    if bins:
        k, _ = bins.most_common(1)[0]
        if len(members[k]) / len(px) > .004:
            top = sorted(members[k], key=lambda p: -colorsys.rgb_to_hsv(*[x / 255 for x in p])[1])
            top = top[:max(8, len(top) // 3)]
            return bg, tuple(sum(c[i] for c in top) // len(top) for i in range(3))
    return bg, ((23, 21, 15) if lum(bg) > .3 else (239, 234, 224))


def main():
    meta = json.load(open(os.path.join(SHOTS, "meta.json")))
    os.makedirs(OUT, exist_ok=True)
    art_path = os.path.join(OUT, "art.json")
    art = json.load(open(art_path)) if os.path.exists(art_path) else {}
    for slug, m in sorted(meta.items()):
        src = os.path.join(SHOTS, slug + ".png")
        if not os.path.exists(src):
            continue
        im = Image.open(src).convert("RGB")
        scale = im.width / 1280
        crop = im.crop(tuple(round(v * scale) for v in box_for(slug, m)))
        crop.resize((1120, 700), Image.LANCZOS).save(os.path.join(OUT, slug + ".webp"), "WEBP", quality=64, method=6)
        crop.resize((560, 350), Image.LANCZOS).save(os.path.join(OUT, slug + "-s.webp"), "WEBP", quality=66, method=6)
        bg, ac = palette(crop)
        if slug in ACCENT:
            ac = rgb(ACCENT[slug])
        on = (255, 255, 255) if contrast(ac, (255, 255, 255)) >= contrast(ac, (23, 21, 15)) else (23, 21, 15)
        art[slug] = {"bg": hx(bg), "ac": hx(ac), "on": hx(on), "dark": lum(bg) < .3}
    json.dump(art, open(art_path, "w"), indent=1, sort_keys=True)
    print(f"home/art: {len(art)} pieces")


if __name__ == "__main__":
    main()
