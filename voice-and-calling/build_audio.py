#!/usr/bin/env python3
"""Builds src/55-audio.html ("The best of the audio") from audio.json.

audio.json is the checked harvest of the Called audio series: quotes from
people and Scripture (wording checked against the originals), the hosts' own
lines, every picture, every test and practice, and the insights. Each item
carries a theme, which sets its hue and icon on the page.
"""
import html
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ITEMS = json.load(open(os.path.join(HERE, "audio.json")))

THEMES = [  # key, label, hue, icon
    ("hearing", "Hearing", "channels", "ear"),
    ("testing", "Testing a voice", "testing", "scale"),
    ("counterfeit", "Counterfeits", "stranger", "shield"),
    ("silence", "Silence", "silence", "moon"),
    ("presence", "Presence", "presence", "door"),
    ("calling", "Calling", "calling", "compass"),
    ("gifts", "Gifts", "gifts", "gift"),
    ("work", "Work", "purpose", "people"),
    ("body", "Body and rest", "care", "sun"),
]
T = {k: (label, hue, icon) for k, label, hue, icon in THEMES}
SHOW = {"quote": 12, "line": 8, "picture": 12, "test": 9, "insight": 12}


def e(s):
    return html.escape(str(s or "").strip(), quote=False)


def att(s):
    return html.escape(str(s or ""), quote=True)


def ic(name):
    return f'<svg class="ic" aria-hidden="true"><use href="#i-{name}"/></svg>'


def theme(it):
    return it.get("theme") if it.get("theme") in T else "hearing"


def parts_label(it):
    ps = it.get("parts") or []
    nums = sorted({p.get("part") for p in ps if p.get("part")})
    if not nums:
        return ""
    if len(ps) == 1 and ps[0].get("t"):
        return f'Part {nums[0]} · {ps[0]["t"]}'
    return ("Part " if len(nums) == 1 else "Parts ") + ", ".join(str(n) for n in nums)


def order(items):
    def key(it):
        ps = [p.get("part") or 99 for p in it.get("parts") or []] or [99]
        long_ = len(it.get("text") or "") > 230 if it.get("type") in ("quote", "line") else False
        return (-int(it.get("strength") or 1), long_, min(ps))
    return sorted(items, key=key)


def wrap(it, inner, cls):
    th = theme(it)
    return (f'<li class="ai {cls}" data-hue="{T[th][1]}" data-theme-key="{th}" '
            f'data-s="{int(it.get("strength") or 1)}">{inner}</li>')


def meta(*bits):
    bits = [b for b in bits if b]
    return '<p class="ai-meta">' + '<span class="dot" aria-hidden="true">·</span>'.join(
        f"<span>{b}</span>" for b in bits) + "</p>"


def quote(it):
    big = " big" if int(it.get("strength") or 1) >= 3 else ""
    who = e(it.get("who"))
    where = e(it.get("where"))
    src = who + (f', <cite>{where}</cite>' if where else "")
    inner = (f'<figure class="aq{big}"><blockquote><p>{e(it.get("text"))}</p></blockquote>'
             f'<figcaption>{src}</figcaption></figure>' + meta(parts_label(it)))
    return wrap(it, inner, "q-item")


def line(it):
    inner = (f'<figure class="aq host"><blockquote><p>{e(it.get("text"))}</p></blockquote>'
             f'<figcaption>{ic("headphones")}The hosts</figcaption></figure>' + meta(parts_label(it)))
    return wrap(it, inner, "q-item")


def picture(it):
    th = theme(it)
    frm = e(it.get("from")) or "the hosts"
    inner = (f'<div class="ai-top">{ic(T[th][2])}<h4>{e(it.get("title"))}</h4></div>'
             f'<p>{e(it.get("picture"))}</p>'
             f'<p class="pt"><span class="arr" aria-hidden="true">→</span>{e(it.get("point"))}</p>'
             + meta(("From " + frm) if frm.lower() != "the hosts" else "The hosts' picture", parts_label(it)))
    return wrap(it, inner, "pc")


def test(it):
    th = theme(it)
    steps = "".join(f"<li><span>{e(s)}</span></li>" for s in it.get("steps") or [])
    grade = ""
    if it.get("grade"):
        g = e(it["grade"])
        cls = "contested" if "contest" in g.lower() else "teaching"
        grade = f'<p class="tc-grade"><span class="v {cls}">{g.capitalize()}</span> {e(it.get("caution"))}</p>'
    ex = it.get("example")
    exh = f'<div class="ex"><span class="ex-l">Example</span><p>{e(ex)}</p></div>' if ex else ""
    inner = (f'<div class="ai-top">{ic(T[th][2])}<h4>{e(it.get("title"))}</h4></div>'
             f'<ol class="steps">{steps}</ol>{exh}{grade}'
             + meta(("From " + e(it.get("from"))) if it.get("from") else "", parts_label(it)))
    return wrap(it, inner, "tc")


def insight(it):
    inner = (f'<h4>{e(it.get("title"))}</h4><p>{e(it.get("text"))}</p>' + meta(parts_label(it)))
    return wrap(it, inner, "ins")


PANELS = [  # id, tab label, types, renderer, list class
    ("quotes", "Quotes", ("quote", "line"), None, "aq-list"),
    ("pictures", "Pictures", ("picture",), picture, "pc-list"),
    ("tests", "Tests and practices", ("test",), test, "tc-list"),
    ("insights", "Insights", ("insight",), insight, "ins-list"),
]
TAB_ICON = {"quotes": "bubble", "pictures": "eye", "tests": "steps", "insights": "spark"}


def panel_items(types):
    return [it for it in ITEMS if it.get("type") in types]


def render_list(items, fn, cls, show, label):
    items = order(items)
    lis = []
    for i, it in enumerate(items):
        li = fn(it)
        if i >= show:
            li = li.replace('<li class="ai ', '<li hidden data-more class="ai ', 1)
        lis.append(li)
    more = ""
    if len(items) > show:
        more = (f'<button type="button" class="more-btn" aria-expanded="false">'
                f'<span class="m-open">Show all {len(items)} {label}</span>'
                f'<span class="m-close">Show fewer</span>{ic("chev")}</button>')
    return f'<ol class="{cls}">' + "".join(lis) + "</ol>" + more


def main():
    out = []
    counts = {pid: len(panel_items(types)) for pid, _, types, _, _ in PANELS}
    total = sum(counts.values())
    out.append('''<section class="part" id="audio" data-hue="audio" data-icon="spark" aria-labelledby="h-audio">
  <header class="part-head">
    <span class="badge"><svg class="ic"><use href="#i-spark"/></svg></span>
    <p class="kicker">Part 15 · From the audio</p>
    <h2 id="h-audio">The best of the audio</h2>
  </header>
  <p class="point">What the audio series found worth keeping: the best quotes, every picture the hosts used, every test and practice with an example, and the insights that tie it together.</p>
  <div class="prose audio-how">
    <p>Quotes from people and Scripture use the original wording, checked against the books and talks they come from. Lines and pictures marked <b>the hosts</b> are the audio's own words. Anything the episodes got wrong is left out; Part 14 lists the corrections.</p>
  </div>''')
    # tabs
    out.append('  <div class="a-tabs" role="tablist" aria-label="Kind of material">')
    for i, (pid, label, types, _, _) in enumerate(PANELS):
        on = "true" if i == 0 else "false"
        out.append(f'    <button type="button" role="tab" class="a-tab" id="tab-{pid}" aria-controls="ap-{pid}" '
                   f'aria-selected="{on}" tabindex="{0 if i == 0 else -1}">{ic(TAB_ICON[pid])}{label}'
                   f'<span class="n">{counts[pid]}</span></button>')
    out.append("  </div>")
    # theme filter
    out.append('  <div class="picker a-themes" role="group" aria-label="Filter by theme">')
    out.append('    <button type="button" class="chip on" data-theme-pick="all" aria-pressed="true">All themes</button>')
    for k, label, hue, icon in THEMES:
        out.append(f'    <button type="button" class="chip" data-hue="{hue}" data-theme-pick="{k}" aria-pressed="false">{ic(icon)}{label}</button>')
    out.append("  </div>")
    out.append('  <p class="a-empty" hidden>Nothing in this theme here. Try another tab.</p>')
    # panels
    for i, (pid, label, types, fn, cls) in enumerate(PANELS):
        hid = "" if i == 0 else " hidden"
        out.append(f'  <div class="a-panel" role="tabpanel" id="ap-{pid}" aria-labelledby="tab-{pid}" tabindex="0"{hid}>')
        if pid == "quotes":
            q = panel_items(("quote",))
            l = panel_items(("line",))
            out.append('    <h3 class="a-sub">From people and Scripture</h3>')
            out.append("    " + render_list(q, quote, cls, SHOW["quote"], "quotes"))
            out.append(f'    <h3 class="a-sub">{ic("headphones")}Said on the audio</h3>')
            out.append("    " + render_list(l, line, cls + " host-list", SHOW["line"], "lines"))
        else:
            out.append("    " + render_list(panel_items(types), fn, cls, SHOW[types[0]], label.lower()))
        out.append("  </div>")
    out.append("</section>\n")
    html_out = "\n".join(out)
    html_out = re.sub(r"[ \t]+\n", "\n", html_out)
    open(os.path.join(HERE, "src", "55-audio.html"), "w").write(html_out)
    print(f"55-audio.html: {total} items", counts)


if __name__ == "__main__":
    main()
