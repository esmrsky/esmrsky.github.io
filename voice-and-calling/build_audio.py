#!/usr/bin/env python3
"""Builds src/55-audio.html ("The best of the audio") from audio.json.

audio.json is the checked harvest of the Called audio series: quotes from
people and Scripture (wording checked against the originals), the hosts' own
lines, every picture, every test and practice, and the insights. Each item
carries a theme, which sets its hue and icon on the page.
"""
import html
import hashlib
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ITEMS = json.load(open(os.path.join(HERE, "audio.json")))

RU_THEME = {"hearing": "Слышание", "testing": "Проверка голоса", "counterfeit": "Подделки", "silence": "Молчание",
            "presence": "Присутствие", "calling": "Призвание", "gifts": "Дары", "work": "Работа", "body": "Тело и отдых"}
RU_TAB = {"quotes": "Цитаты", "pictures": "Образы", "tests": "Проверки и практики", "insights": "Мысли"}
RU_GRADE = {"contested": "Спорно", "teaching": "Учение"}


def ru(en, tr):
    """data-ru for tools/build-ru.py, fingerprinted on the English as smartquotes.py will leave it."""
    en = en.replace("'", "\u2019")
    # build-ru.py reads the attribute as markup, so only quotes and ampersands are escaped
    val = html.escape(tr, quote=True).replace("&lt;", "<").replace("&gt;", ">")
    return (f' data-ru="{val}"'
            f' data-ru-src="{hashlib.sha256(" ".join(en.split()).encode("utf-8")).hexdigest()[:10]}"')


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
        return (f'Part {nums[0]} · {ps[0]["t"]}', f'Часть {nums[0]} · {ps[0]["t"]}')
    joined = ", ".join(str(n) for n in nums)
    return (("Part " if len(nums) == 1 else "Parts ") + joined, ("Часть " if len(nums) == 1 else "Части ") + joined)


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
    """Each bit is English text or an (English, Russian) pair."""
    bits = [b for b in bits if b]
    def one(b):
        if isinstance(b, tuple):
            return f"<span{ru(b[0], b[1])}>{b[0]}</span>"
        return f"<span>{b}</span>"
    return '<p class="ai-meta">' + '<span class="dot" aria-hidden="true">·</span>'.join(
        one(b) for b in bits) + "</p>"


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
             f'<figcaption{ru(ic("headphones") + "The hosts", ic("headphones") + "Ведущие")}>{ic("headphones")}The hosts</figcaption></figure>' + meta(parts_label(it)))
    return wrap(it, inner, "q-item")


def picture(it):
    th = theme(it)
    frm = e(it.get("from")) or "the hosts"
    inner = (f'<div class="ai-top">{ic(T[th][2])}<h4>{e(it.get("title"))}</h4></div>'
             f'<p>{e(it.get("picture"))}</p>'
             f'<p class="pt"><span class="arr" aria-hidden="true">→</span>{e(it.get("point"))}</p>'
             + meta(("From " + frm, "Источник: " + frm) if frm.lower() != "the hosts" else ("The hosts' picture", "Образ ведущих"), parts_label(it)))
    return wrap(it, inner, "pc")


def test(it):
    th = theme(it)
    steps = "".join(f"<li><span>{e(s)}</span></li>" for s in it.get("steps") or [])
    grade = ""
    if it.get("grade"):
        g = e(it["grade"])
        cls = "contested" if "contest" in g.lower() else "teaching"
        grade = (f'<p class="tc-grade"><span class="v {cls}"{ru(g.capitalize(), RU_GRADE.get(g.lower(), g.capitalize()))}>{g.capitalize()}</span> '
                 f'{e(it.get("caution"))}</p>')
    ex = it.get("example")
    exh = f'<div class="ex"><span class="ex-l"{ru("Example", "Пример")}>Example</span><p>{e(ex)}</p></div>' if ex else ""
    inner = (f'<div class="ai-top">{ic(T[th][2])}<h4>{e(it.get("title"))}</h4></div>'
             f'<ol class="steps">{steps}</ol>{exh}{grade}'
             + meta(("From " + e(it.get("from")), "Источник: " + e(it.get("from"))) if it.get("from") else "", parts_label(it)))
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
                f'<span class="m-open"{ru(f"Show all {len(items)} {label}", f"Показать все ({len(items)})")}>Show all {len(items)} {label}</span>'
                f'<span class="m-close"{ru("Show fewer", "Свернуть")}>Show fewer</span>{ic("chev")}</button>')
    return f'<ol class="{cls}">' + "".join(lis) + "</ol>" + more


POINT_EN = ("What the audio series found worth keeping: the best quotes, every picture the hosts used, "
            "every test and practice with an example, and the insights that tie it together.")
POINT_RU = ("То, что аудиосерия сочла достойным сохранить: лучшие цитаты, каждый образ, который использовали ведущие, "
            "каждую проверку и практику с примером и мысли, которые всё связывают.")
HOW_EN = ("Quotes from people and Scripture use the original wording, checked against the books and talks they come from. "
          "Lines and pictures marked <b>the hosts</b> are the audio's own words. Anything the episodes got wrong is left out; "
          "Part 14 lists the corrections.")
HOW_RU = ("Цитаты людей и Писания приводятся в оригинальной формулировке, сверенной с книгами и выступлениями, откуда они взяты. "
          "Строки и образы с пометкой <b>ведущие</b> — собственные слова аудио. Всё, в чём выпуски ошиблись, опущено; "
          "часть 14 перечисляет исправления. Сами цитаты и пункты этого раздела пока даны на английском.")


def main():
    out = []
    counts = {pid: len(panel_items(types)) for pid, _, types, _, _ in PANELS}
    total = sum(counts.values())
    out.append('''<section class="part" id="audio" data-hue="audio" data-icon="spark" aria-labelledby="h-audio">
  <header class="part-head">
    <span class="badge"><svg class="ic"><use href="#i-spark"/></svg></span>
    <p class="kicker"''' + ru("Part 15 · From the audio", "Часть 15 · Из аудио") + '''>Part 15 · From the audio</p>
    <h2 id="h-audio"''' + ru("The best of the audio", "Лучшее из аудио") + '''>The best of the audio</h2>
  </header>
  <p class="point"''' + ru(POINT_EN, POINT_RU) + '''>What the audio series found worth keeping: the best quotes, every picture the hosts used, every test and practice with an example, and the insights that tie it together.</p>
  <div class="prose audio-how">
    <p''' + ru(HOW_EN, HOW_RU) + '''>Quotes from people and Scripture use the original wording, checked against the books and talks they come from. Lines and pictures marked <b>the hosts</b> are the audio's own words. Anything the episodes got wrong is left out; Part 14 lists the corrections.</p>
  </div>''')
    # tabs
    out.append('  <div class="a-tabs" role="tablist" aria-label="Kind of material" data-ru-aria-label="Вид материала">')
    for i, (pid, label, types, _, _) in enumerate(PANELS):
        on = "true" if i == 0 else "false"
        out.append(f'    <button type="button" role="tab" class="a-tab" id="tab-{pid}" aria-controls="ap-{pid}" '
                   f'aria-selected="{on}" tabindex="{0 if i == 0 else -1}"'
                   + ru(f'{ic(TAB_ICON[pid])}{label}<span class="n">{counts[pid]}</span>', f'{ic(TAB_ICON[pid])}{RU_TAB[pid]}<span class="n">{counts[pid]}</span>')
                   + f'>{ic(TAB_ICON[pid])}{label}<span class="n">{counts[pid]}</span></button>')
    out.append("  </div>")
    # theme filter
    out.append('  <div class="picker a-themes" role="group" aria-label="Filter by theme" data-ru-aria-label="Фильтр по теме">')
    out.append('    <button type="button" class="chip on" data-theme-pick="all" aria-pressed="true"' + ru("All themes", "Все темы") + '>All themes</button>')
    for k, label, hue, icon in THEMES:
        out.append(f'    <button type="button" class="chip" data-hue="{hue}" data-theme-pick="{k}" aria-pressed="false"{ru(ic(icon) + label, ic(icon) + RU_THEME[k])}>{ic(icon)}{label}</button>')
    out.append("  </div>")
    out.append('  <p class="a-empty" hidden' + ru("Nothing in this theme here. Try another tab.", "В этой теме здесь ничего нет. Попробуй другую вкладку.") + '>Nothing in this theme here. Try another tab.</p>')
    # panels
    for i, (pid, label, types, fn, cls) in enumerate(PANELS):
        hid = "" if i == 0 else " hidden"
        out.append(f'  <div class="a-panel" role="tabpanel" id="ap-{pid}" aria-labelledby="tab-{pid}" tabindex="0"{hid}>')
        if pid == "quotes":
            q = panel_items(("quote",))
            l = panel_items(("line",))
            out.append('    <h3 class="a-sub"' + ru("From people and Scripture", "От людей и из Писания") + '>From people and Scripture</h3>')
            out.append("    " + render_list(q, quote, cls, SHOW["quote"], "quotes"))
            out.append(f'    <h3 class="a-sub"{ru(ic("headphones") + "Said on the audio", ic("headphones") + "Сказано в аудио")}>{ic("headphones")}Said on the audio</h3>')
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
