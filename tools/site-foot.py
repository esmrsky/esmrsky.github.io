#!/usr/bin/env python3
"""The one footer every page ends with: a way to all the studies and a way to send a note.

    python3 tools/site-foot.py            every page, template and source part
    python3 tools/site-foot.py --check    report what would change, write nothing

Safe to run twice. It replaces an existing footer (or the old version links) in place
and adds one before </body> where there is none. The mailto subject is the page's short
name, so a note says which page it came from. Styles: `.kit-foot` in assets/kit.css.

build-ru.py and design-sweep.py import `apply`, so their output carries the same markup.
After a Pagesmith pull of be-filled, run this again.
"""
import hashlib, html as H, importlib.util, os, re, sys
from urllib.parse import quote

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAIL = "mailto:hello@seeharder.com?subject="
ALL_EN, ALL_RU = "All studies", "Все исследования"
NOTE_EN = "Questions or concerns? Send a note"
NOTE_RU = "Вопросы или замечания? Напишите мне"

OLD_NAV = re.compile(r'<nav class="kit-(?:versions|foot)"[^>]*>.*?</nav>\n?', re.S)
TEMPLATES = {"tools/home-next-template.html": "index.html"}
# Source parts a build script joins into a page.
SOURCES = {"voice-and-calling/src/90-tail.html": "voice-and-calling/index.html",
           "the-thread/src/10-shell.html": "the-thread/index.html"}
SKIP_DIRS = {".git", "node_modules", "tools", "old", "archive", "audit-out", "og", "src"}
HOMES = {"index.html", "ru/index.html"}
# The 404 page writes its own footer (one page, two languages); the other is a snippet, not a page.
SKIP_PAGES = {"404.html", "be-filled/tools/polish-pack.html"}

# Where the page's <title> makes a poor short name.
EN_NAMES = {
    "atlas-v2": "Atlas V2", "atlas-v3": "The Mirror", "ecclesia": "Ecclesia", "faith": "Faith",
    "the-word": "The Word", "spirit-soul-body": "Spirit · Soul · Body", "measured": "Three Disguises",
    "the-return-new": "Out of the Spiral", "everything-mid": "Everything’s Mid", "tuned": "Tuned",
    "two-hundred-milliseconds": "200ms", "one-shape": "One Shape · Many Wells",
    "hardened-and-tested": "Hardened. Tested.", "vengeance": "Vengeance", "jealous-god": "Jealous",
    "master-thread": "Master Thread", "be-filled": "The Living Spring",
    "father-inside-time/lesson-2": "Unchanging, Not Unmoved", "fear-of-god": "The Fear of the LORD",
}
RU_NAMES = {
    "ecclesia": "Экклесия", "faith": "Вера", "the-word": "Слово", "hardened-and-tested": "Ожесточён. Испытан.",
    "vengeance": "Отмщение", "fear-of-god": "Страх Господень", "spirit-soul-body": "Дух · Душа · Тело", "one-shape": "Одна форма · много колодцев",
}


def _home_titles():
    """The home's own short titles, from the list in build-home.py."""
    spec = importlib.util.spec_from_file_location("build_home", os.path.join(ROOT, "tools", "build-home.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    out = {}
    for shelf in mod.SHELVES:
        for slug, title, _kind, _blurb, extras in shelf["cards"]:
            out.setdefault(slug.strip("/"), title)
            for s, t, *_ in extras.get("also", []) + extras.get("lenses", []):
                if "#" not in s:
                    out.setdefault(s.strip("/"), t)
    return out


TITLES = None


def _title(rel):
    try:
        with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
            m = re.search(r"<title[^>]*>(.*?)</title>", f.read(), re.S)
    except FileNotFoundError:
        return None
    if not m:
        return None
    return re.split(r"\s+[·—|]\s+|:\s+", H.unescape(m.group(1)).strip())[0]


def _twins(rel):
    """(English path, Russian path) for either side of a pair."""
    parts = rel.split("/")
    if "ru" in parts[:-1]:
        i = len(parts) - 2
        return "/".join(parts[:i] + parts[i + 1:]), rel
    return rel, "/".join(parts[:-1] + ["ru", parts[-1]])


def names(rel):
    global TITLES
    if rel in HOMES:
        return "Home", "Главная"
    if TITLES is None:
        TITLES = _home_titles()
    en, ru = _twins(rel)
    d, f = os.path.split(en)
    key = d if f == "index.html" else None
    name_en = (EN_NAMES.get(key) or TITLES.get(key)) if key else None
    name_en = name_en or _title(en) or d
    name_ru = (RU_NAMES.get(key) if key else None) or _title(ru) or name_en
    return name_en, name_ru


def fp(text):
    return hashlib.sha256(" ".join(text.split()).encode("utf-8")).hexdigest()[:10]


def markup(rel):
    en, ru = _twins(rel)
    name_en, name_ru = names(en)
    home = en in HOMES
    mail_en, mail_ru = MAIL + quote(name_en), MAIL + quote(name_ru)
    if rel == ru:
        all_ = "" if home else f'<a href="/ru/">{ALL_RU}</a>'
        return f'<nav class="kit-foot" aria-label="Сайт">{all_}<a href="{mail_ru}">{NOTE_RU}</a></nav>\n'
    all_ = "" if home else (f'<a href="/" data-ru="{ALL_RU}" data-ru-src="{fp(ALL_EN)}" data-ru-href="/ru/">{ALL_EN}</a>')
    note = (f'<a href="{mail_en}" data-ru="{NOTE_RU}" data-ru-src="{fp(NOTE_EN)}" '
            f'data-ru-href="{mail_ru}">{NOTE_EN}</a>')
    return f'<nav class="kit-foot" aria-label="Site" data-ru-aria-label="Сайт">{all_}{note}</nav>\n'


def apply(src, rel):
    """`src` with exactly one footer for the page at `rel`."""
    if rel in SKIP_PAGES:
        return src
    block = markup(rel)
    found = OLD_NAV.search(src)
    if found:
        return src[:found.start()] + block + OLD_NAV.sub("", src[found.end():])
    i = src.lower().rfind("</body>")
    return src if i < 0 else src[:i] + block + src[i:]


def is_stub(src):
    return len(src) < 3000 and re.search(r'http-equiv="refresh"', src, re.I)


def targets():
    for dp, dns, fns in os.walk(ROOT):
        dns[:] = sorted(d for d in dns if d not in SKIP_DIRS and not d.startswith("."))
        for fn in sorted(fns):
            if fn.endswith(".html"):
                rel = os.path.relpath(os.path.join(dp, fn), ROOT).replace(os.sep, "/")
                if rel not in SKIP_PAGES:
                    yield rel, rel
    yield from TEMPLATES.items()
    yield from SOURCES.items()


def main():
    check = "--check" in sys.argv
    pages = changed = 0
    for path, rel in targets():
        with open(os.path.join(ROOT, path), encoding="utf-8") as f:
            src = f.read()
        if is_stub(src) or ("</body>" not in src.lower() and not OLD_NAV.search(src)):
            continue
        pages += 1
        out = apply(src, rel)
        if out != src:
            changed += 1
            if not check:
                with open(os.path.join(ROOT, path), "w", encoding="utf-8") as f:
                    f.write(out)
    print(f"{pages} pages, {changed} {'would change' if check else 'changed'}")


if __name__ == "__main__":
    main()
