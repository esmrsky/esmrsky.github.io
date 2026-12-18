#!/usr/bin/env python3
"""Unveiled polish: icons, topic badges and filter counts in the markup.

Adds /unveiled/polish.css to both Unveiled pages, puts a topic badge and
icons on each of the 27 cards, counts on the filters, icons on the section
kickers, topic colors on the picture links, and makes the theme follow the
system until the reader picks one. Changes no wording. Safe to run again.

    python3 tools/unveiled-polish.py
"""
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGES = ["unveiled/index.html", "unveiled/deeper/index.html"]
LINK = '<link rel="stylesheet" href="/unveiled/polish.css">'


def ic(paths, size=16):
    return (f'<svg class="ic" width="{size}" height="{size}" viewBox="0 0 24 24" aria-hidden="true">'
            f'{paths}</svg>')


TOPICS = {
    "all": ('<rect x="3" y="3" width="7" height="7" rx="1.5"/><rect x="14" y="3" width="7" height="7" rx="1.5"/>'
            '<rect x="3" y="14" width="7" height="7" rx="1.5"/><rect x="14" y="14" width="7" height="7" rx="1.5"/>'),
    "nature": ('<circle cx="12" cy="12" r="4"/><path d="M12 3v2M12 19v2M5.6 5.6L7 7M17 17l1.4 1.4'
               'M3 12h2M19 12h2M5.6 18.4L7 17M17 7l1.4-1.4"/>'),
    "words": '<path d="M4 7V5h16v2M9 19h6M12 5v14"/>',
    "suffer": ('<rect x="2.5" y="8.5" width="19" height="7" rx="3.5" transform="rotate(-45 12 12)"/>'
               '<path d="M10.6 10.6h.01M13.4 13.4h.01M10.6 13.4h.01M13.4 10.6h.01"/>'),
    "grace": ('<rect x="3" y="8" width="18" height="4" rx="1"/><path d="M12 8v13M19 12v9H5v-9'
              'M7.5 8a2.5 2.5 0 0 1 0-5C10 3 12 8 12 8s2-5 4.5-5a2.5 2.5 0 0 1 0 5"/>'),
}

DT = {
    "Where it comes from": '<path d="M12 21s-7-6.2-7-11a7 7 0 0 1 14 0c0 4.8-7 11-7 11z"/><circle cx="12" cy="10" r="2.5"/>',
    "What the text shows": '<path d="M2 4h6a4 4 0 0 1 4 4v13a3 3 0 0 0-3-3H2zM22 4h-6a4 4 0 0 0-4 4v13a3 3 0 0 1 3-3h7z"/>',
    "Through Jesus": ('<path d="M19 14c1.5-1.5 3-3.2 3-5.5A5.5 5.5 0 0 0 16.5 3c-1.8 0-3 .5-4.5 2-1.5-1.5-2.7-2-4.5-2'
                      'A5.5 5.5 0 0 0 2 8.5c0 2.3 1.5 4 3 5.5l7 7z"/>'),
    "Honestly hard": '<circle cx="12" cy="12" r="9"/><path d="M9.1 9a3 3 0 0 1 5.8 1c0 2-3 3-3 3M12 17h.01"/>',
    "Go deeper": '<path d="M12 2l10 5-10 5L2 7z"/><path d="M2 12l10 5 10-5M2 17l10 5 10-5"/>',
    "Picture it": '<rect x="3" y="4" width="18" height="16" rx="2"/><circle cx="9" cy="10" r="2"/><path d="M21 16l-5-5L5 20"/>',
}

SECTIONS = {
    "root": '<path d="M12 22V12M12 12c0-4 3-7 7-7 0 4-3 7-7 7zM12 15c0-3-2.5-5.5-6-5.5 0 3.5 2.5 5.5 6 5.5z"/>',
    "method": '<path d="M3 6l2 2 3-3M3 13l2 2 3-3M12 7h9M12 14h9M12 20h9"/>',
    "confusions": '<circle cx="12" cy="12" r="9"/><path d="M15.5 8.5l-2 5-5 2 2-5z"/>',
    "words": '<path d="M17 2l4 4-4 4M3 11V9a3 3 0 0 1 3-3h15M7 22l-4-4 4-4M21 13v2a3 3 0 0 1-3 3H3"/>',
    "copies": '<rect x="8" y="8" width="13" height="13" rx="2"/><path d="M16 8V5a2 2 0 0 0-2-2H5a2 2 0 0 0-2 2v9a2 2 0 0 0 2 2h3"/>',
    "quests": '<path d="M9 4L3 6v14l6-2 6 2 6-2V4l-6 2zM9 4v14M15 6v14"/>',
    "lines": '<path d="M7 7h4v5c0 3-2 5-4 5M14 7h4v5c0 3-2 5-4 5"/>',
    "pictures": '<rect x="3" y="4" width="18" height="16" rx="2"/><circle cx="9" cy="10" r="2"/><path d="M21 16l-5-5L5 20"/>',
    "start": '<path d="M4 22V4M4 4h13l-2 4 2 4H4"/>',
    "hear": '<path d="M3 18v-6a9 9 0 0 1 18 0v6"/><path d="M21 19a2 2 0 0 1-2 2h-1v-6h3zM3 19a2 2 0 0 0 2 2h1v-6H3z"/>',
    # Going deeper
    "garden": '<path d="M12 22V12M12 12c0-4 3-7 7-7 0 4-3 7-7 7zM12 15c0-3-2.5-5.5-6-5.5 0 3.5 2.5 5.5 6 5.5z"/>',
    "cup": '<path d="M6 3h12l-1 8a5 5 0 0 1-10 0zM12 16v5M8 21h8"/>',
    "wept": '<path d="M12 3s-6 7-6 11a6 6 0 0 0 12 0c0-4-6-11-6-11z"/>',
    "hurt": ('<path d="M19 14c1.5-1.5 3-3.2 3-5.5A5.5 5.5 0 0 0 16.5 3c-1.8 0-3 .5-4.5 2-1.5-1.5-2.7-2-4.5-2'
             'A5.5 5.5 0 0 0 2 8.5c0 2.3 1.5 4 3 5.5l7 7z"/>'),
    "thorn": '<path d="M4 20L20 4M8 16l-3-1M12 12l1-4M16 8l3 1M9.5 14.5l1 3"/>',
    "boy": '<circle cx="12" cy="8" r="4"/><path d="M5 21a7 7 0 0 1 14 0"/>',
    "notes": '<path d="M14 3H6a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V9zM14 3v6h6M8 13h8M8 17h5"/>',
    "line": '<path d="M7 7h4v5c0 3-2 5-4 5M14 7h4v5c0 3-2 5-4 5"/>',
}

THEME_OLD = "var t = localStorage.getItem('unveiled-theme'); if (t) document.documentElement.setAttribute('data-theme', t);"
THEME_NEW = ("var t = localStorage.getItem('unveiled-theme') || (matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light'); "
             "document.documentElement.setAttribute('data-theme', t);")


def polish(path):
    with open(path, encoding="utf-8") as f:
        s = f.read()
    orig = s

    # stylesheet after the page's own styles
    if LINK not in s:
        s = s.replace('<link rel="stylesheet" href="/assets/kit.css">',
                      '<link rel="stylesheet" href="/assets/kit.css">\n' + LINK, 1)

    # theme follows the system until the reader chooses
    s = s.replace(THEME_OLD, THEME_NEW)

    # kicker icons, by section id
    def kick(m):
        sec_id, inner = m.group(1), m.group(2)
        if sec_id not in SECTIONS:
            return m.group(0)
        return m.group(0) + ic(SECTIONS[sec_id], 18)

    s = re.sub(r'<section class="sec wrap" id="([\w-]+)"[^>]*>(.{0,400}?<p class="kicker"><b>)(?!<svg)', kick, s, flags=re.S)

    # cards: topic badge before the grade, icons on the labels
    names = {}
    for m in re.finditer(r'<button type="button" data-f="(\w+)" aria-pressed="\w+">([^<]+)</button>', s):
        names[m.group(1)] = m.group(2)

    def card(m):
        block = m.group(0)
        if 'class="cat"' in block:
            return block
        first = m.group(1).split()[0]
        badge = f'<span class="cat">{ic(TOPICS[first], 15)}<span>{names.get(first, "")}</span></span>'
        block = block.replace('<span class="cf-side">', '<span class="cf-side">' + badge, 1)
        for label, paths in DT.items():
            block = block.replace(f"<dt>{label}</dt>", f"<dt>{ic(paths, 15)}{label}</dt>")
        return block

    s = re.sub(r'<details class="cf" data-t="([\w ]+)"[^>]*>.*?</details>', card, s, flags=re.S)

    # filter icons and counts
    counts = {"all": len(re.findall(r'<details class="cf"', s))}
    for t in TOPICS:
        if t != "all":
            counts[t] = len(re.findall(rf'<details class="cf" data-t="[\w ]*\b{t}\b', s))

    def filt(m):
        f, label = m.group(1), m.group(3)
        if f not in TOPICS:
            return m.group(0)
        return (f'<button type="button" data-f="{f}" aria-pressed="{m.group(2)}">{ic(TOPICS[f])}'
                f'<span>{label}</span><span class="ct" aria-hidden="true">{counts[f]}</span></button>')

    s = re.sub(r'<button type="button" data-f="(\w+)" aria-pressed="(\w+)">([^<]+)</button>', filt, s)

    # picture links take the color of the card they open
    topic_of = {m.group(2): m.group(1) for m in re.finditer(r'<details class="cf" data-t="([\w ]+)" id="([\w-]+)"', s)}

    def pic(m):
        href = m.group(1)
        t = topic_of.get(href)
        return m.group(0) if not t else f'<a href="#{href}" data-t="{t}">'

    i = s.find('class="pics"')
    if i > -1:
        j = s.find("</div>", i)
        s = s[:i] + re.sub(r'<a href="#([\w-]+)">', pic, s[i:j]) + s[j:]

    if s != orig:
        with open(path, "w", encoding="utf-8") as f:
            f.write(s)
        return True
    return False


if __name__ == "__main__":
    for p in PAGES:
        print(p, "changed" if polish(os.path.join(ROOT, p)) else "unchanged")
