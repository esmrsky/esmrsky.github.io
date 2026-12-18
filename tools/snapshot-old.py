#!/usr/bin/env python3
"""Keep the previous version of every site reachable under /old/<label>/.

    python3 tools/snapshot-old.py 2026-12-17 [git-ref]

Exports each site folder (English and Russian), the hub home, /home/ and
/assets/ from git-ref (default origin/main) into old/<label>/. Media files are
byte-identical to the live ones, so git stores them once.

In every copied page and stylesheet, absolute links to *assets* (css, js,
images, fonts, audio) are pointed into the snapshot, so the old page keeps
its old look. Links that navigate (to another site, to the hub) stay live.
Each page gets noindex, a canonical to the live page, and a one-line notice
at the top that links back to the current version.

The hub's tools (build-ru, font-fallbacks, baseline-check) skip old/.
"""
import io, os, re, subprocess, sys, tarfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSET_EXT = r"(?:css|js|mjs|json|svg|png|jpe?g|webp|gif|avif|ico|woff2?|ttf|otf|m4a|mp3|mp4|webm|wav|ogg|vtt|txt|pdf)"
SKIP_TOP = {".git", ".github", "tools", "old", "og", "node_modules", "audit-out"}
NICE = {"en": ("This is the earlier version of this page, kept as it was on {date}.", "See the current version"),
        "ru": ("Это прежняя версия страницы, сохранённая {date_ru}.", "Открыть текущую версию")}
MONTHS_RU = ["января", "февраля", "марта", "апреля", "мая", "июня", "июля", "августа", "сентября", "октября", "ноября", "декабря"]
MONTHS_EN = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]


def export(ref):
    data = subprocess.run(["git", "archive", "--format=tar", ref], cwd=ROOT, capture_output=True, check=True).stdout
    return tarfile.open(fileobj=io.BytesIO(data))


def main():
    label = sys.argv[1]
    ref = sys.argv[2] if len(sys.argv) > 2 else "origin/main"
    y, m, d = (int(x) for x in label.split("-"))
    date_en = f"{MONTHS_EN[m-1]} {d}, {y}"
    date_ru = f"{d} {MONTHS_RU[m-1]} {y}"
    base = f"/old/{label}"
    out = os.path.join(ROOT, "old", label)
    tar = export(ref)
    members = [mm for mm in tar.getmembers() if mm.isfile()]
    kept = set()
    for mm in members:
        top = mm.name.split("/")[0]
        if top in SKIP_TOP or top.startswith("."):
            continue
        if "/" not in mm.name and mm.name != "index.html":
            continue  # root files other than the hub home (CNAME, robots, etc.)
        if re.search(r"(?:^|/)(?:index-old|.*backup).*\.html$", mm.name):
            continue
        kept.add(mm.name)
    snap_dirs = {n.split("/")[0] for n in kept if "/" in n}

    def asset_target(url):
        """/foo/bar.css -> /old/<label>/foo/bar.css when that file is in the snapshot."""
        path = url.split("#")[0].split("?")[0]
        if not path.startswith("/") or path.startswith("//"):
            return None
        rel = path.lstrip("/")
        if rel.split("/")[0] in snap_dirs and re.search(r"\." + ASSET_EXT + r"$", rel, re.I) and rel in kept:
            return base + url
        return None

    def rewrite(text):
        def attr(m):
            t = asset_target(m.group(2))
            return m.group(1) + t + m.group(3) if t else m.group(0)
        text = re.sub(r'((?:src|href|poster|data-src)=["\'])(/[^"\']+)(["\'])', attr, text)
        text = re.sub(r"(url\(\s*['\"]?)(/[^)'\"]+)(['\"]?\s*\))", attr, text)
        # srcset lists
        def srcset(m):
            parts = []
            for p in m.group(2).split(","):
                bits = p.strip().split()
                if bits and (t := asset_target(bits[0])):
                    bits[0] = t
                parts.append(" ".join(bits))
            return m.group(1) + ", ".join(parts) + m.group(3)
        text = re.sub(r'(srcset=")([^"]+)(")', srcset, text)
        # fetch('/x.json') and similar string literals in scripts
        def lit(m):
            t = asset_target(m.group(2))
            return m.group(1) + t + m.group(3) if t else m.group(0)
        text = re.sub(r"""(['"`])(/[A-Za-z0-9_\-./]+\.""" + ASSET_EXT + r""")(['"`])""", lit, text)
        return text

    def notice(rel, text):
        lang = "ru" if re.search(r'<html[^>]*\blang="ru"', text) else "en"
        live = "/" + re.sub(r"index\.html$", "", rel)
        msg, link = NICE[lang]
        msg = msg.format(date=date_en, date_ru=date_ru)
        head = f'<meta name="robots" content="noindex"><link rel="canonical" href="https://esmrsky.github.io{live}">'
        text = re.sub(r'<link rel="canonical"[^>]*>\s*', "", text)
        text = re.sub(r'<meta name="robots"[^>]*>\s*', "", text)
        text = re.sub(r"(<head[^>]*>)", r"\1" + head, text, count=1)
        bar = (f'<div class="old-version-note" style="position:relative;z-index:2147483000;margin:0;padding:10px 16px;'
               f'font:14px/1.45 system-ui,-apple-system,\'Segoe UI\',sans-serif;background:#1b1916;color:#f2ede6;text-align:center">'
               f'{msg} <a href="{live}" style="color:inherit;text-decoration:underline;text-underline-offset:3px">{link}</a></div>')
        text = re.sub(r"(<body[^>]*>)", r"\1" + bar, text, count=1)
        return text

    n_pages = 0
    for mm in members:
        if mm.name not in kept:
            continue
        dest = os.path.join(out, mm.name)
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        raw = tar.extractfile(mm).read()
        if mm.name.endswith((".html", ".css", ".js", ".mjs")):
            text = raw.decode("utf-8", errors="surrogateescape")
            text = rewrite(text)
            if mm.name.endswith(".html") and 'http-equiv="refresh"' not in text:
                text = notice(mm.name, text)
                n_pages += 1
            raw = text.encode("utf-8", errors="surrogateescape")
        with open(dest, "wb") as fh:
            fh.write(raw)
    print(f"{len(kept)} files, {n_pages} pages -> old/{label}/")


if __name__ == "__main__":
    main()
