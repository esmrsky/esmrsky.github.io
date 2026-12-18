#!/usr/bin/env python3
"""Apply the estate's design fixes to every page of the hub, in place.

Dec 18, 2026. Works on the CSS inside <style> blocks and in .css files, and on
the <head>/<body> of each page. It never touches words or theology: text edits
(punctuation, spelling) are done by hand, separately.

CSS fixes, rule by rule (each one is the fix the Dec 17 audit names):
  hover    bare :hover rules that only restyle go inside
           @media (hover:hover) and (pointer:fine), so a tap on a phone does not
           leave a stuck hover. A hover that reveals something (opacity,
           visibility, display, height on another element) is left alone, since
           on a phone a tap is the only way to reach it.
  dvh      height:100vh gains a 100dvh line after it.
  input16  a text field under 16px becomes max(16px, size): no zoom on iPhone.
  tiny     text under 12px becomes max(12px, size). Chart labels in SVG are left.
  caps     spaced-out capital labels become sentence case with normal spacing.
  glass    a blurred see-through panel becomes a nearly solid one, when its
           background color can be read; otherwise left.
  gradtext gradient-filled headline text becomes the gradient's first color.
  glow     colored 0 0 Npx glows come off (shadows that are only a glow).
  stripe   a thick left stripe on a rounded box squares that corner.
  pulse    a pulsing animation that loops forever plays once.
  easing   every transition uses the kit curve; ease-in becomes the curve too.
  all      transition: all names the properties that usually move.
  reveal   text hidden until a script reveals it only hides once the kit's
           head script has run (:where(html.kit-js)), so it never stays hidden.
  select   a styled <select> drops the native arrow for a drawn one.
Page fixes:
  kit      links /assets/kit.css and /assets/kit.js, and a one-line head script.
  versions the "Earlier version / What changed" links at the foot of the page.

Usage:
  python3 tools/design-sweep.py            # every page, writes files
  python3 tools/design-sweep.py --dry      # report only
  python3 tools/design-sweep.py unveiled   # one site
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SNAP = "2026-12-17"
SKIP_TOP = {".git", ".github", "tools", "old", "og", "node_modules", "scripture-api", "audit-out"}
# page templates that generate a page, swept as that page
TEMPLATES = {"tools/home-next-template.html": "index.html", "tools/home-template.html": "home/v2/index.html"}
SKIP_NAME = re.compile(r"backup|index-old|\.bak", re.I)
KIT_EASE = "var(--kit-ease,cubic-bezier(.23,1,.32,1))"
HOVER_MEDIA = "@media (hover:hover) and (pointer:fine)"

# ---------------------------------------------------------------- CSS scanning


def scan(css: str):
    """Yield leaf rules as (start, end, sel, body, ats) with positions of the
    whole `sel{body}` text. ats is the list of enclosing at-rule preludes.
    Rules whose body nests other rules, and @font-face/@keyframes/@page bodies,
    are skipped."""
    out = []
    n = len(css)
    i = 0
    stack: list[tuple[str, bool]] = []  # (prelude, descend)
    seg = 0  # start of the current prelude
    while i < n:
        c = css[i]
        if c == "/" and css.startswith("/*", i):
            j = css.find("*/", i + 2)
            i = n if j < 0 else j + 2
            continue
        if c in "\"'":
            j = i + 1
            while j < n and css[j] != c:
                j += 2 if css[j] == "\\" else 1
            i = j + 1
            continue
        if c == "{":
            pre = css[seg:i]
            pre_s = re.sub(r"/\*.*?\*/", "", pre, flags=re.S).strip()
            if pre_s.startswith("@"):
                name = pre_s.split()[0].lower() if pre_s.split() else ""
                if name in ("@media", "@supports", "@layer", "@container", "@scope", "@document"):
                    stack.append((pre_s, True))
                    i += 1
                    seg = i
                    continue
                # opaque at-rule body: skip to its matching brace
                j, depth = i + 1, 1
                while j < n and depth:
                    if css.startswith("/*", j):
                        k = css.find("*/", j + 2)
                        j = n if k < 0 else k + 2
                        continue
                    if css[j] == "{":
                        depth += 1
                    elif css[j] == "}":
                        depth -= 1
                    j += 1
                i = j
                seg = i
                continue
            # a style rule: find its matching close
            j, depth, nested = i + 1, 1, False
            while j < n and depth:
                ch = css[j]
                if css.startswith("/*", j):
                    k = css.find("*/", j + 2)
                    j = n if k < 0 else k + 2
                    continue
                if ch in "\"'":
                    k = j + 1
                    while k < n and css[k] != ch:
                        k += 2 if css[k] == "\\" else 1
                    j = k + 1
                    continue
                if ch == "{":
                    depth += 1
                    nested = True
                elif ch == "}":
                    depth -= 1
                j += 1
            # start of selector text without leading whitespace/comments
            k = seg
            while True:
                while k < i and css[k] in " \t\r\n\f":
                    k += 1
                if css.startswith("/*", k):
                    e = css.find("*/", k + 2)
                    k = i if e < 0 else e + 2
                    continue
                break
            if not nested and pre_s:
                out.append((k, j, css[k:i], css[i + 1 : j - 1], [p for p, _ in stack]))
            i = j
            seg = i
            continue
        if c == "}":
            if stack:
                stack.pop()
            i += 1
            seg = i
            continue
        if c == ";":
            # top-level statement such as @import or @charset
            i += 1
            seg = i
            continue
        i += 1
    return out


def split_top(s: str, sep: str):
    """Split on sep outside parentheses, brackets and strings."""
    parts, depth, cur, q = [], 0, [], None
    i = 0
    while i < len(s):
        ch = s[i]
        if q:
            cur.append(ch)
            if ch == "\\" and i + 1 < len(s):
                cur.append(s[i + 1])
                i += 2
                continue
            if ch == q:
                q = None
        elif ch in "\"'":
            q = ch
            cur.append(ch)
        elif ch in "([":
            depth += 1
            cur.append(ch)
        elif ch in ")]":
            depth -= 1
            cur.append(ch)
        elif ch == sep and depth == 0:
            parts.append("".join(cur))
            cur = []
        else:
            cur.append(ch)
        i += 1
    parts.append("".join(cur))
    return parts


class Decl:
    def __init__(self, raw: str):
        self.raw = raw
        m = re.match(r"(\s*)([-\w]+)(\s*):(.*?)(\s*)$", raw, re.S)
        if m:
            self.lead, self.prop, self.gap, self.value, self.trail = m.groups()
            self.prop_l = self.prop.lower()
        else:
            self.prop = self.prop_l = None
            self.value = ""
        self.dirty = False
        self.extra_after: list[str] = []
        self.removed = False

    def set(self, value: str):
        if value != self.value:
            self.value = value
            self.dirty = True

    def text(self):
        if self.removed:
            return None
        base = self.raw if not self.dirty or self.prop is None else f"{self.lead}{self.prop}{self.gap}:{self.value}{self.trail}"
        if self.extra_after:
            base = base.rstrip() + ";" + ";".join(self.extra_after)
        return base


def parse_body(body: str):
    decls = [Decl(p) for p in split_top(body, ";")]
    return decls


def append_decl(decls, text):
    d = Decl("x:x")
    d.raw = text
    # keep trailing whitespace-only part last
    if decls and decls[-1].prop is None and not decls[-1].raw.strip():
        tail = decls.pop()
        decls.append(d)
        decls.append(tail)
    else:
        decls.append(d)


def build_body(decls):
    parts = [t for t in (d.text() for d in decls) if t is not None]
    # keep a trailing empty part (trailing semicolon) only if one was there
    return ";".join(parts)


def important(v):
    return "!important" if re.search(r"!\s*important", v) else ""


def strip_imp(v):
    return re.sub(r"\s*!\s*important\s*", "", v).strip()


def to_px(v: str):
    v = strip_imp(v).strip().lower()
    m = re.fullmatch(r"(-?[\d.]+)(px|rem|em|pt)", v)
    if not m:
        return None
    x = float(m.group(1))
    return {"px": x, "rem": x * 16, "em": x * 16, "pt": x * 4 / 3}[m.group(2)]


# ---------------------------------------------------------------- CSS fixes

DECOR = {
    "color", "background", "background-color", "background-image", "background-position", "background-size",
    "border", "border-color", "border-top-color", "border-bottom-color", "border-left-color", "border-right-color",
    "border-bottom", "border-top", "border-left", "border-right", "border-width", "border-style",
    "outline", "outline-color", "outline-offset", "box-shadow", "text-shadow", "transform", "translate", "scale",
    "rotate", "text-decoration", "text-decoration-color", "text-decoration-thickness", "text-underline-offset",
    "text-decoration-line", "filter", "cursor", "fill", "stroke", "stroke-width", "letter-spacing", "opacity",
    "-webkit-text-fill-color", "z-index", "transition", "transition-delay", "transition-duration", "gap",
    "padding-left", "padding-right", "font-weight", "--x", "stroke-dashoffset",
}
REVEAL_PROPS = {"opacity", "visibility", "display", "max-height", "height", "clip-path", "pointer-events", "width", "max-width"}

REVEAL_SEL = re.compile(r"reveal|fade|appear|in-?view|aos|rise|animate|enter|hidden-until|slide", re.I)
GATED_SEL = re.compile(r"(?:^|[\s,(])(?:html)?\.(?:js|has-js|js-ready|ready|motion-ok|anim-ready|kit-js)\b|\[data-js")
SVGISH = re.compile(r"\b(svg|text|tspan|tick|axis|chart|legend|kbd|sup|sub)\b|\.k\b|\.mono-xs", re.I)
FIELD_SEL = re.compile(r"(?<![\w-])(input|textarea|select)\b")


class Stats(dict):
    def bump(self, k, n=1):
        self[k] = self.get(k, 0) + n


def first_color(grad: str):
    m = re.search(r"(#[0-9a-fA-F]{3,8}\b|(?:rgba?|hsla?|oklch|oklab|lab|lch|color-mix)\([^()]*(?:\([^()]*\)[^()]*)*\)|var\(--[\w-]+(?:\s*,[^()]*)?\))", grad)
    return m.group(1) if m else None


def raise_alpha(v: str):
    """Return v with the alpha of its color pushed to at least .96, or None."""
    m = re.search(r"rgba\(\s*([\d.]+)\s*,\s*([\d.]+)\s*,\s*([\d.]+)\s*,\s*([\d.]+)(%?)\s*\)", v)
    if m:
        a = float(m.group(4)) / (100 if m.group(5) else 1)
        if a >= .96:
            return v
        return v[: m.start()] + f"rgba({m.group(1)},{m.group(2)},{m.group(3)},.96)" + v[m.end() :]
    m = re.search(r"rgb\(\s*([\d.]+)\s+([\d.]+)\s+([\d.]+)\s*/\s*([\d.]+)(%?)\s*\)", v)
    if m:
        return v[: m.start()] + f"rgb({m.group(1)} {m.group(2)} {m.group(3)} / .96)" + v[m.end() :]
    m = re.search(r"hsla\(([^,]+),([^,]+),([^,]+),\s*([\d.]+)(%?)\s*\)", v)
    if m:
        return v[: m.start()] + f"hsla({m.group(1)},{m.group(2)},{m.group(3)},.96)" + v[m.end() :]
    m = re.search(r"#([0-9a-fA-F]{6})([0-9a-fA-F]{2})\b", v)
    if m:
        return v[: m.start()] + "#" + m.group(1) + "f5" + v[m.end() :]
    m = re.search(r"color-mix\(in (?:srgb|oklab|oklch|srgb-linear)\s*,\s*(.+?)\s+(\d+(?:\.\d+)?)%\s*,\s*transparent\s*\)", v)
    if m:
        return v[: m.start(2)] + "96" + v[m.end(2) :]
    return None


def fix_transition(v: str, stats: Stats):
    imp = important(v)
    base = strip_imp(v)
    if base.strip().lower() in ("none", "initial", "inherit", "unset", "0s", "0"):
        return v
    segs = split_top(base, ",")
    out = []
    changed = False
    for s in segs:
        t = s.strip()
        if not t:
            out.append(s)
            continue
        new = t
        if re.search(r"(?:^|\s)all(?:\s|$)", new):
            rest = re.sub(r"(?:^|\s)all(?=\s|$)", "", new).strip()
            props = ["color", "background-color", "border-color", "opacity", "transform", "box-shadow"]
            new = ", ".join(f"{p} {rest}".strip() for p in props)
            stats.bump("all")
        if "var(" not in new or "--kit-ease" not in new:
            new2 = re.sub(r"cubic-bezier\([^)]*\)|(?<![\w-])(?:ease-in-out|ease-out|ease-in|ease)(?![\w-])", KIT_EASE, new)
            if new2 == new and re.search(r"\d(?:ms|s)\b", new) and not re.search(r"\b(linear|steps\(|step-start|step-end|var\()", new):
                parts = split_top(new, ",")
                new2 = ", ".join(p.strip() + " " + KIT_EASE for p in parts)
            if new2 != new:
                new = new2
        if new != t:
            changed = True
        out.append(new)
    if not changed:
        return v
    stats.bump("easing")
    return ", ".join(o.strip() for o in out) + (" " + imp if imp else "")


def fix_rule(sel: str, body: str, ats: list[str], ctx, stats: Stats):
    """Return replacement text for `sel{body}`, or None if unchanged."""
    decls = parse_body(body)
    props = {d.prop_l: d for d in decls if d.prop_l}
    sel_flat = " ".join(sel.split())
    in_hover_media = any("hover" in a for a in ats)
    in_kf = False
    changed = False
    after_rules: list[str] = []

    def dirty():
        nonlocal changed
        changed = True

    # -- transitions
    for d in decls:
        if d.prop_l in ("transition", "-webkit-transition", "transition-timing-function"):
            nv = fix_transition(d.value, stats) if d.prop_l != "transition-timing-function" else re.sub(
                r"cubic-bezier\([^)]*\)|(?<![\w-])(?:ease-in-out|ease-out|ease-in|ease)(?![\w-])", KIT_EASE, d.value)
            if nv != d.value:
                d.set(nv)
                dirty()
        if d.prop_l in ("animation", "animation-timing-function") and re.search(r"(?<![\w-])ease-in(?!-out)\b", d.value):
            d.set(re.sub(r"(?<![\w-])ease-in(?!-out)\b", KIT_EASE, d.value))
            stats.bump("easein")
            dirty()

    # -- a site's own easing tokens become the kit curve
    for d in decls:
        if d.prop_l and d.prop_l.startswith("--") and re.search(r"ease|curve|motion|spring|bezier", d.prop_l) and re.fullmatch(r"\s*cubic-bezier\([^)]*\)\s*", d.value):
            d.set(" cubic-bezier(.23,1,.32,1)")
            stats.bump("easing_token")
            dirty()

    # -- pulse that loops forever
    for d in decls:
        if d.prop_l == "animation" and "infinite" in d.value:
            names = set(re.findall(r"[\w-]+", d.value)) & ctx["pulse"]
            if names:
                d.set(re.sub(r"\binfinite\b", "1", d.value))
                stats.bump("pulse")
                dirty()
        if d.prop_l == "animation-iteration-count" and "infinite" in d.value:
            an = props.get("animation-name")
            if an and set(re.findall(r"[\w-]+", an.value)) & ctx["pulse"]:
                d.set("1")
                stats.bump("pulse")
                dirty()

    # -- 100vh
    for d in decls:
        if d.prop_l in ("height", "min-height", "max-height") and re.fullmatch(r"\s*100vh\s*(!\s*important)?\s*", d.value):
            if not any(x.prop_l == d.prop_l and "dvh" in x.value for x in decls):
                d.extra_after.append(f"{d.prop}:{d.value.replace('100vh', '100dvh').strip()}")
                d.dirty = True
                stats.bump("dvh")
                dirty()

    # -- font sizes
    is_field = bool(FIELD_SEL.search(sel_flat)) and ctx["has_field"]
    svgish = bool(SVGISH.search(sel_flat))
    for d in decls:
        if d.prop_l != "font-size":
            continue
        p = to_px(d.value)
        if p is None:
            # clamp(min, fluid, max): lift a minimum under 12px
            cm = re.match(r"\s*clamp\(\s*([\d.]+(?:px|rem|em))\s*,", strip_imp(d.value))
            if cm and not svgish and not is_field:
                lo = to_px(cm.group(1))
                if lo is not None and 0 < lo < 12:
                    d.set(d.value.replace(cm.group(1), f"max(12px,{cm.group(1)})", 1))
                    stats.bump("tiny_clamp")
                    dirty()
            continue
        imp = important(d.value)
        val = strip_imp(d.value)
        if is_field and p < 16:
            d.set(f"max(16px,{val})" + (" " + imp if imp else ""))
            stats.bump("input16")
            dirty()
        elif 0 < p < 12 and not svgish:
            d.set(f"max(12px,{val})" + (" " + imp if imp else ""))
            stats.bump("tiny")
            dirty()

    for d in decls:
        if d.prop_l == "font" and not svgish:
            m = re.search(r"(?<![\w(.-])(\d*\.?\d+)(px|rem|em)(?=\s*/|\s)", d.value)
            if m:
                p = to_px(m.group(1) + m.group(2))
                if p is not None and 0 < p < 12:
                    d.set(d.value[: m.start()] + f"max(12px,{m.group(0)})" + d.value[m.end() :])
                    stats.bump("tiny")
                    dirty()

    # -- spaced caps labels
    tt = props.get("text-transform")
    ls = props.get("letter-spacing")
    if tt and "uppercase" in tt.value and ls:
        m = re.search(r"([\d.]+)(em|px|rem)", ls.value)
        if m:
            x = float(m.group(1))
            spaced = (m.group(2) in ("em", "rem") and x >= .08) or (m.group(2) == "px" and x >= 1.5)
            fs = props.get("font-size")
            fpx = to_px(fs.value) if fs else None
            if spaced and (fpx is None or fpx <= 16):
                tt.set("none")
                ls.set("0.01em")
                stats.bump("caps")
                ctx["caps_sel"].append(sel_flat)
                dirty()

    # -- frosted glass
    blur_decls = [d for d in decls if d.prop_l in ("backdrop-filter", "-webkit-backdrop-filter") and "blur" in d.value]
    if blur_decls and re.search(r"veil|spoiler|redact|blur|mask|obscur|frost|hidden|lock|cover|glass", sel_flat, re.I):
        stats.bump("glass_left")
        blur_decls = []
    if blur_decls:
        bg = props.get("background-color") or props.get("background")
        nv = raise_alpha(bg.value) if bg else None
        if bg and nv is not None:
            if nv != bg.value:
                bg.set(nv)
            for d in blur_decls:
                d.removed = True
            stats.bump("glass")
            dirty()
        else:
            stats.bump("glass_left")

    # -- gradient text
    clip = [d for d in decls if d.prop_l in ("background-clip", "-webkit-background-clip") and "text" in d.value]
    if clip:
        bg = props.get("background-image") or props.get("background")
        col = first_color(bg.value) if bg and "gradient" in bg.value else None
        if col is None and ctx["grad_colors"].get(sel_flat):
            col = ctx["grad_colors"][sel_flat]
        if col is None:
            col = "currentColor"
        for d in clip:
            d.removed = True
        for d in decls:
            if d.prop_l == "-webkit-text-fill-color" and "transparent" in d.value:
                d.removed = True
            if d.prop_l == "color" and "transparent" in d.value:
                d.removed = True
            if d.prop_l in ("background", "background-image") and "gradient" in d.value:
                d.removed = True
            if d.prop_l in ("background-size", "background-position") and bg is not None and "gradient" in bg.value:
                d.removed = True
        has_color = any(d.prop_l == "color" and not d.removed for d in decls)
        add = [] if has_color else [f"color:{col}"]
        add += ["-webkit-text-fill-color:currentColor", "background:none"]
        append_decl(decls, ";".join(add))
        stats.bump("gradtext")
        dirty()

    # -- glows
    for d in decls:
        if d.prop_l in ("box-shadow", "text-shadow"):
            parts = split_top(strip_imp(d.value), ",")
            keep = []
            dropped = 0
            for part in parts:
                m = re.match(r"\s*(?:inset\s+)?0(?:px)?\s+0(?:px)?\s+([\d.]+)(px|rem|em)", part.strip())
                if m and float(m.group(1)) * (16 if m.group(2) != "px" else 1) >= 10 and not re.search(r"rgba?\(\s*0\s*,\s*0\s*,\s*0|#000\b|black", part):
                    dropped += 1
                else:
                    keep.append(part.strip())
            if dropped:
                imp = important(d.value)
                d.set((", ".join(keep) if keep else "none") + (" " + imp if imp else ""))
                stats.bump("glow", dropped)
                dirty()
        if d.prop_l == "filter" and "drop-shadow" in d.value:
            def dsub(m):
                inner = m.group(1)
                mm = re.match(r"\s*0(?:px)?\s+0(?:px)?\s+([\d.]+)(px|rem|em)", inner)
                if mm and float(mm.group(1)) * (16 if mm.group(2) != "px" else 1) >= 10 and not re.search(r"rgba?\(\s*0\s*,\s*0\s*,\s*0|#000\b|black", inner):
                    stats.bump("glow")
                    return ""
                return m.group(0)
            nv = re.sub(r"drop-shadow\(((?:[^()]|\([^()]*\))*)\)", dsub, d.value).strip()
            if nv != d.value:
                d.set(nv or "none")
                dirty()

    # -- side stripe on a rounded box
    bl = props.get("border-left")
    br = props.get("border-radius")
    if bl and br and re.search(r"([2-9]|\d{2})px\s+solid", bl.value) and not re.fullmatch(r"\s*0(px)?\s*", br.value):
        r = strip_imp(br.value).strip()
        if len(split_top(r, " ")) == 1 and r.lower() not in ("inherit", "initial", "unset", "revert", "revert-layer") and "/" not in r:
            br.set(f"0 {r} {r} 0")
            stats.bump("stripe")
            dirty()

    # -- select arrow
    sel_parts = [p.strip() for p in split_top(sel_flat, ",")]
    if sel_parts and all(re.search(r"(?:^|[\s>+~])select(?:[.#\[][^\s:]*)?$", p) for p in sel_parts) and ctx["has_select"]:
        if "appearance" not in props and "-webkit-appearance" not in props and not ctx["select_done"]:
            append_decl(decls, "-webkit-appearance:none;appearance:none;"
                             "background-image:linear-gradient(45deg,transparent 50%,currentColor 50%),linear-gradient(135deg,currentColor 50%,transparent 50%);"
                             "background-position:calc(100% - 17px) 55%,calc(100% - 12px) 55%;background-size:5px 5px;background-repeat:no-repeat;"
                             "padding-right:2.2em")
            ctx["select_done"] = True
            stats.bump("select")
            dirty()

    new_sel = sel

    # -- reveal gating
    op = props.get("opacity")
    if op and re.fullmatch(r"\s*0(?:\.0+)?\s*(!\s*important)?\s*", op.value) and REVEAL_SEL.search(sel_flat) and not GATED_SEL.search(sel_flat) and not any("scripting" in a for a in ats):
        parts = split_top(sel, ",")
        new_parts = []
        for p in parts:
            ps = p.strip()
            if REVEAL_SEL.search(ps) and not ps.startswith(":where(html") and not ps.startswith("html") and not ps.startswith(":root"):
                new_parts.append(":where(html.kit-js) " + ps)
            else:
                new_parts.append(ps)
        new_sel = ",".join(new_parts)
        if new_sel != sel:
            stats.bump("reveal")
            changed = True

    body_new = build_body(decls) if changed else body

    # -- hover guard (last: it may split the rule)
    if ":hover" in sel_flat and not in_hover_media:
        parts = [p.strip() for p in split_top(new_sel, ",")]
        hov = [p for p in parts if ":hover" in p]
        rest = [p for p in parts if ":hover" not in p]
        live = [d for d in parse_body(body_new) if d.prop_l]
        reveals = False
        for p in hov:
            after = p.split(":hover", 1)[1]
            after = re.sub(r"^[\w\-\(\)\[\]=\"'.:#]*", "", after)  # rest of the hovered compound
            if after.strip():  # styles something else than the hovered element
                if any(d.prop_l in REVEAL_PROPS for d in live):
                    reveals = True
        if any(d.prop_l and d.prop_l not in DECOR and not d.prop_l.startswith("--") for d in live):
            # sizes, layout, positions: keep (harmless to leave, risky to move)
            if any(d.prop_l in REVEAL_PROPS for d in live):
                reveals = True
        if not reveals:
            text = ""
            if rest:
                text += ",".join(rest) + "{" + body_new + "}"
            text += HOVER_MEDIA + "{" + ",".join(hov) + "{" + body_new + "}}"
            stats.bump("hover")
            return text
        stats.bump("hover_left")

    if not changed:
        return None
    return new_sel + "{" + body_new + "}"


def process_css(css: str, ctx, stats: Stats) -> str:
    rules = scan(css)
    edits = []
    for start, end, sel, body, ats in rules:
        if sel.strip().startswith("@"):
            continue
        new = fix_rule(sel, body, ats, ctx, stats)
        if new is not None:
            edits.append((start, end, new))
    for start, end, new in reversed(edits):
        css = css[:start] + new + css[end:]
    return css


def css_context(all_css: str, html: str):
    pulse = set(re.findall(r"@keyframes\s+([\w-]*(?:pulse|blink|ping|glow|breathe|throb)[\w-]*)", all_css, re.I))
    has_field = bool(re.search(r"<input\b(?![^>]*type=\"(?:checkbox|radio|range|hidden|submit|button|color|file)\")[^>]*>|<textarea\b|<select\b", html, re.I)) or "createElement('input')" in html or 'createElement("input")' in html
    return {
        "pulse": pulse,
        "has_field": has_field,
        "has_select": bool(re.search(r"<select\b", html, re.I)),
        "select_done": bool(re.search(r"appearance\s*:\s*none", all_css)),
        "grad_colors": {},
        "caps_sel": [],
    }


# ---------------------------------------------------------------- page fixes

KIT_CYR = '<link rel="stylesheet" href="/assets/kit-cyrillic.css">\n'
KIT_HEAD = ('<script>document.documentElement.classList.add("kit-js")</script>\n'
            '<link rel="stylesheet" href="/assets/kit.css">\n' + KIT_CYR +
            '<script src="/assets/kit.js" defer></script>\n')

MONTHS_RU = ["января", "февраля", "марта", "апреля", "мая", "июня", "июля", "августа", "сентября", "октября", "ноября", "декабря"]


def fp(text):
    import hashlib
    return hashlib.sha256(" ".join(text.split()).encode("utf-8")).hexdigest()[:10]


def site_slug(rel: str):
    parts = rel.split("/")
    if rel in ("index.html", "ru/index.html"):
        return "home"
    if len(parts) == 1:
        return rel[:-5] if rel.endswith(".html") else rel
    if parts[0] == "ru":
        return "home"
    return parts[0]


def versions_html(rel: str, is_ru: bool, old_exists: bool, old_ru_exists: bool = False):
    url_path = "/" + (rel[: -len("index.html")] if rel.endswith("index.html") else rel)
    slug = site_slug(rel)
    old = f"/old/{SNAP}{url_path}"
    changes = f"/changes/#{slug}" if not is_ru else f"/changes/#{slug}"
    if is_ru:
        a = f'<a href="{old}">Прежняя версия, 17 декабря</a>' if old_exists else ""
        b = f'<a href="{changes}">Что изменилось</a>'
    else:
        ru_href = f' data-ru-href="/old/{SNAP}{url_path}ru/"' if old_ru_exists else ""
        a = (f'<a href="{old}" data-ru="Прежняя версия, 17 декабря" data-ru-src="{fp("Earlier version, Dec 17")}"{ru_href}>Earlier version, Dec 17</a>'
             if old_exists else "")
        b = f'<a href="{changes}" data-ru="Что изменилось" data-ru-src="{fp("What changed")}">What changed</a>'
    label = "Версии страницы" if is_ru else "Page versions"
    return (f'<nav class="kit-versions" aria-label="{label}"' + ("" if is_ru else ' data-ru-aria-label="Версии страницы"') +
            f'>{a}{b}</nav>\n')


def process_page(path: str, rel: str, stats: Stats, dry: bool):
    with open(path, encoding="utf-8") as f:
        src = f.read()
    orig = src
    is_ru = "/ru/" in "/" + rel or rel.startswith("ru/")
    # redirect stubs: leave
    if re.search(r'<meta[^>]+http-equiv="refresh"', src, re.I) and len(src) < 3000:
        return None
    all_css = "\n".join(re.findall(r"<style[^>]*>(.*?)</style>", src, re.S | re.I))
    ctx = css_context(all_css, src)

    def style_sub(m):
        if 'id="font-fallbacks"' in m.group(1):
            return m.group(0)
        return m.group(1) + process_css(m.group(2), ctx, stats) + m.group(3)

    src = re.sub(r"(<style\b[^>]*>)(.*?)(</style>)", style_sub, src, flags=re.S | re.I)

    # style="" attributes: hover cannot appear; fix tiny sizes only
    # (left alone: inline styles are usually one-off chart labels)

    # color-scheme for sites that switch with the system but never say so
    if re.search(r"prefers-color-scheme\s*:\s*dark", all_css) and "color-scheme" not in all_css and not re.search(r'name="color-scheme"', src):
        src = re.sub(r"(<head\b[^>]*>)", r'\1\n<meta name="color-scheme" content="light dark">', src, count=1, flags=re.I)
        stats.bump("colorscheme")

    if "/assets/kit.css" not in src and re.search(r"</head>", src, re.I):
        src = re.sub(r"</head>", KIT_HEAD + "</head>", src, count=1, flags=re.I)
        stats.bump("kit")
    elif "/assets/kit-cyrillic.css" not in src and '<link rel="stylesheet" href="/assets/kit.css">' in src:
        src = src.replace('<link rel="stylesheet" href="/assets/kit.css">\n', '<link rel="stylesheet" href="/assets/kit.css">\n' + KIT_CYR, 1)
        stats.bump("kit_cyrillic")

    if 'class="kit-versions"' not in src and re.search(r"</body>", src, re.I):
        url_path = "/" + (rel[: -len("index.html")] if rel.endswith("index.html") else rel)
        old_exists = os.path.exists(os.path.join(ROOT, "old", SNAP, rel))
        ru_rel = (rel[: -len("index.html")] + "ru/index.html") if rel.endswith("index.html") else ""
        old_ru = bool(ru_rel) and os.path.exists(os.path.join(ROOT, "old", SNAP, ru_rel))
        block = versions_html(rel, is_ru, old_exists, old_ru)
        idx = src.lower().rfind("</body>")
        src = src[:idx] + block + src[idx:]
        stats.bump("versions")

    if src != orig:
        if not dry:
            with open(path, "w", encoding="utf-8") as f:
                f.write(src)
        return True
    return False


def process_css_file(path: str, stats: Stats, dry: bool, pages_html: str):
    with open(path, encoding="utf-8") as f:
        css = f.read()
    ctx = css_context(css, pages_html)
    new = process_css(css, ctx, stats)
    if new != css:
        if not dry:
            with open(path, "w", encoding="utf-8") as f:
                f.write(new)
        return True
    return False


def targets(only=None):
    pages, sheets = [], []
    for dp, dns, fns in os.walk(ROOT):
        rel_dir = os.path.relpath(dp, ROOT)
        top = rel_dir.split(os.sep)[0]
        if rel_dir == ".":
            dns[:] = [d for d in dns if d not in SKIP_TOP]
        elif top in SKIP_TOP:
            dns[:] = []
            continue
        dns[:] = [d for d in dns if d not in ("node_modules", ".git")]
        if only and top != only and not (only == "home" and rel_dir in (".", "ru")):
            continue
        for fn in fns:
            rel = os.path.normpath(os.path.join(rel_dir, fn)).replace(os.sep, "/")
            if SKIP_NAME.search(fn):
                continue
            if fn.endswith(".html"):
                pages.append(rel)
            elif fn.endswith(".css") and rel not in ("assets/kit.css",):
                sheets.append(rel)
    return sorted(pages), sorted(sheets)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("site", nargs="?")
    ap.add_argument("--dry", action="store_true")
    ap.add_argument("--json")
    a = ap.parse_args()
    pages, sheets = targets(a.site)
    per_site: dict[str, Stats] = {}
    changed = 0
    for rel in pages:
        st = per_site.setdefault(site_slug(rel), Stats())
        r = process_page(os.path.join(ROOT, rel), rel, st, a.dry)
        changed += bool(r)
    if not a.site or a.site == "home":
        for tpl, as_rel in TEMPLATES.items():
            if os.path.exists(os.path.join(ROOT, tpl)):
                st = per_site.setdefault("home", Stats())
                changed += bool(process_page(os.path.join(ROOT, tpl), as_rel, st, a.dry))
    for rel in sheets:
        site = site_slug(rel) if not rel.startswith("assets/") else "assets"
        st = per_site.setdefault(site, Stats())
        site_dir = os.path.join(ROOT, rel.split("/")[0])
        html = ""
        for p in pages:
            if p.startswith(rel.split("/")[0] + "/"):
                with open(os.path.join(ROOT, p), encoding="utf-8") as f:
                    html += f.read()
        changed += process_css_file(os.path.join(ROOT, rel), st, a.dry, html or "<select><input>")
    tot = Stats()
    for s in per_site.values():
        for k, v in s.items():
            tot.bump(k, v)
    print(f"{len(pages)} pages, {len(sheets)} sheets, {changed} files changed")
    print(json.dumps(dict(sorted(tot.items())), indent=1))
    if a.json:
        with open(a.json, "w") as f:
            json.dump({k: dict(v) for k, v in per_site.items()}, f, indent=1)


if __name__ == "__main__":
    main()
