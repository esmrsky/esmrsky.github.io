#!/usr/bin/env python3
"""Builds the home at / (and the shelved V2 at /home/v2/) from the list below.

The classic hub at / is left as it is. To add a site to the new home, add an
entry to its shelf here and run:

    python3 tools/build-home.py

Each entry is (slug_or_href, title, kind, blurb, extras) where extras may hold
"also" (companion links shown inside the card), "lead" (the shelf's big card)
and "new" (a small New mark).

The same list also builds the redesigned home at /home/next/ (cards that show
each piece's own hero, colours and icon; a bookcase whose spines open into a
preview). Its art comes from tools/hero-art.py; a piece with no art yet gets
its shelf's colours and icon until that is rerun.
"""
import html, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def href(s):
    return s if s.startswith("/") else f"/{s}/"


SHELVES = [
    {
        "id": "start", "mode": "pairs", "name": "Start here", "short": "Start",
        "intro": "Start with how to read, then the two maps of everything else.",
        "cards": [
            ("unveiled", "Unveiled", "How to read it",
             "Read the Bible with Jesus in the middle: five steps, fifteen places people get stuck about God, the side quests, and the three pieces to read first.",
             {"lead": True, "new": True}),
            ("the-whole", "The Whole", "The map",
             "Every project folded into one chain: source becomes meaning, meaning steers attention, attention trains desire, and repetition makes a life.",
             {"lead": True}),
            ("throughline", "Throughline", "The eight claims",
             "Theology, neuroscience and learning research keep landing on the same eight claims. Each one said three ways: in the body, in the text, on a Tuesday.",
             {"lead": True}),
            ("what-held-up", "What Held Up", "The audit",
             "Loops, stages of growth, worth, sleep and learning, checked against the research. What holds, what doesn't, and what it means for the pages here.",
             {"lead": True, "new": True}),
        ],
    },
    {
        "id": "scripture", "mode": "L6", "name": "Scripture", "short": "Scripture",
        "intro": "Reading the text up close: word studies, teachings and the patterns that run through the whole Bible.",
        "cards": [
            ("the-thread", "The Thread", "Visual manual",
             "A field manual to the patterns and codes that point the whole Bible at Jesus.",
             {"lead": True, "also": [("master-thread", "Master Thread", "book by book")]}),
            ("slow-to-anger", "Slow to Anger", "Word study",
             "What the Bible means by the wrath of God, starting from the Hebrew picture of anger in the nose.",
             {"new": True}),
            ("consuming-fire", "Consuming Fire", "Word study",
             "One fire, many outcomes: it guides, protects, cleanses, refines and judges.", {"new": True}),
            ("jealous-god", "Jealous", "Word study",
             "The Hebrew word used only of God, and where the Bible aims the heat: at the rival that harms the beloved.",
             {"new": True}),
            ("vengeance", "Vengeance", "Word study",
             "The avenger in the Hebrew Bible is the redeemer. What it means that vengeance belongs to God.",
             {"new": True}),
            ("hardened-and-tested", "Hardened. Tested.", "Word study",
             "Did God make Pharaoh refuse? Twenty hardening verses and one Hebrew word for test and tempt.",
             {"new": True}),
            ("downcast", "Downcast", "Word study",
             "The crushed spirit that dries the bones, fourteen people with their heads down, and the authority to stand.",
             {"new": True}),
            ("most-best-verses", "The Most Best Verses", "Collection",
             "Ninety-four passages in six translations, with the Hebrew and Greek underneath.", {}),
            ("the-word", "The Word", "Interactive study",
             "How something that happens becomes a belief, then a response, then fruit.", {}),
            ("faith", "Faith", "Teaching",
             "It comes by hearing, sees before it sees, speaks and acts.", {}),
            ("salvation", "Salvation", "Teaching",
             "What happens when you believe, in eleven honest questions answered from the verses.", {}),
            ("fear-of-god-ii", "Fear of God", "Discussion guide",
             "The longest study here. Dread and reverence, finally told apart.", {}),
            ("judgment", "Judgment", "Word study",
             "Nineteen Greek words that English flattened into one.", {}),
            ("spirit-soul-body", "Spirit · Soul · Body", "Visual essay",
             "Paul's three-part picture of a person, and the practices that form each part.", {}),
            ("ecclesia", "Ecclesia", "Visual study",
             "What church meant, from Israel's assembly to the heavenly gathering.", {}),
            ("given", "Given", "Calling & gifts",
             "The four gift lists side by side, eight gifted people, and five questions with no score.",
             {"also": [("rendered", "Rendered", "gifts, layer by layer")]}),
            ("word-in-season", "A Word in Season", "Bible study",
             "God wakes the ear before he gives the tongue.",
             {"also": [("word-in-season-talk", "The Talk", "30 slides to teach it")]}),
            ("one-accord", "One Accord", "Bible study",
             "Group worship: lock in on your own, or bring the whole room?", {}),
            ("graded", "Graded", "Field guide",
             "Numerology and the numbers that really do predict things, every claim graded.", {}),
        ],
    },
    {
        "id": "church", "mode": "wide", "name": "Church history", "short": "History",
        "intro": "Two thousand years of the church, built five ways. Same story, so pick the lens that suits you.",
        "cards": [
            ("vine-and-branches", "Vine & Branches", "Reference edition",
             "Forty traditions on one family tree, 137 people, 27 councils and 29 passages Christians read differently.",
             {"lead": True, "new": True, "lenses": [
                 ("rose-window", "Rose Window", "as stained glass"),
                 ("interchange", "Interchange", "as a transit map"),
                 ("eight-rooms", "Eight Rooms", "as a museum walk"),
                 ("lineage", "Lineage", "as five data views"),
             ]}),
        ],
    },
    {
        "id": "where", "mode": "L6", "name": "Where you are", "short": "Where you are",
        "intro": "Maps of the walk with God: how near you stand, how deep the water is, and what moves you on.",
        "cards": [
            ("soundings", "Soundings", "Field guide",
             "Ezekiel's rising river as a depth chart: five depths, and the Wall most models have no word for.",
             {"lead": True, "also": [("where-are-you", "Where Are You?", "same ground, six positions")]}),
            ("three-territories", "The Three Territories", "Field guide",
             "Egypt, wilderness and the land, as stages that different parts of one life can sit in at once.", {}),
            ("draw-near", "Draw Near", "Bible study",
             "Enemy, stranger, servant, child, friend, beloved: six distances, and how God meets each.", {}),
            ("father-inside-time", "A Father Inside Time", "Study companion",
             "One Father with one heart, and a different approach to servants, children and heirs.",
             {"also": [("before-the-mountains", "Before the Mountains", "inside time or outside it?")]}),
            ("firsthand", "Firsthand", "Field guide",
             "Secondhand faith, and how to walk with him on a Tuesday, not only on Sunday.", {"new": True}),
            ("inner-room", "The Inner Room", "Bible study",
             "Two people sing the same song. One rests. One is running a song ahead of guilt.", {}),
            ("same-fire", "The Same Fire", "Bible study",
             "Three talks on favor, trauma and real change, checked against Scripture and research.", {}),
            ("/something-in-the-air/compare.html?view=new", "Something in the Air", "Field guide",
             "A feeling can be real while its first explanation is wrong.", {}),
        ],
    },
    {
        "id": "calling", "mode": "wide", "name": "Calling", "short": "Calling",
        "intro": "Purpose, gifts, bloodlines and hearing God, gathered from the pieces above into one place.",
        "cards": [
            ("voice-and-calling", "Voice & Calling", "Master guide",
             "Hearing God, calling and purpose in one place: how his voice comes and how to tell it apart, what calling is, gifts, wound or calling, and how to test teachers and critics. Every disputed claim graded.",
             {"lead": True, "new": True, "also": [
                 ("/voice-and-calling/#channels", "How the voice comes", "six channels, and how each goes wrong"),
                 ("/voice-and-calling/#stranger", "Telling his voice apart", "the counterfeit and the Accuser"),
                 ("/voice-and-calling/#calling", "Called to Someone first", "five layers"),
                 ("/voice-and-calling/#practice", "Practices", "pick where you are"),
             ]}),
            ("called", "Called", "Field guide",
             "Thirteen ways of knowing your calling side by side, eight ways God speaks with a tool to weigh what you heard, what research measured, and twelve practices.",
             {"new": True, "also": [
                 ("/called/#layers", "Five layers", "from Someone to this week"),
                 ("/called/#voice", "His voice", "eight channels and a weigher"),
                 ("/called/#gifts", "Gifts and bloodlines", "what's given, what's only claimed"),
                 ("/called/#practice", "Twelve practices", "pick where you are"),
             ]}),
        ],
    },
    {
        "id": "heart", "mode": "L8", "name": "Heart", "short": "Heart",
        "intro": "Rejection, need and the space between people. What is really going on when it hurts.",
        "cards": [
            ("received", "Received", "Field guide",
             "Five problems that all end at one need. A demand is a need with the wrong address on it.",
             {"lead": True, "also": [("measured", "Three Disguises", "comparison, rejection, pleasing")],
              "audio": [("/received/audio/part-5b.m4a", "Part 5", "The Whole Thing", 2917),
                        ("/received/audio/part-1.m4a", "Part 1", "The Verdict Before the Work", 2990),
                        ("/received/audio/part-2.m4a", "Part 2", "How an Unsettled Identity Defends Itself", 1270),
                        ("/received/audio/part-3.m4a", "Part 3", "Is It Trauma or Your Calling", 2706),
                        ("/received/audio/part-4.m4a", "Part 4", "Why Rejection Cannot Revoke Your Identity", 1201)]}),
            ("hurt-for", "Hurt For", "Study",
             "When God hurts, it is mostly for us. Telling love's pain from the pain of rejection.", {"new": True}),
            ("pursue-or-wait", "Pursue or Wait", "Field guide",
             "God's heart toward people who walk away, and when to go after someone.", {"new": True}),
            ("the-gap", "The Gap", "Interactive guide",
             "Between what someone did and what you are sure they meant.", {}),
            ("tuned", "Tuned", "The state",
             "You notice what you are tuned to, and your state does the tuning.", {}),
            ("two-hundred-milliseconds", "200ms", "Essay",
             "The pause before a reply. You can fake the words, but not the timing.", {}),
        ],
    },
    {
        "id": "loops", "mode": "pairs", "name": "Desire & loops", "short": "Loops",
        "intro": "Why you do the thing you hate, and the way out. Thirteen pieces behind four doors.",
        "cards": [
            ("the-loop", "The Loop", "Core theory",
             "The shame engine, the desire loop and the one structural exit.",
             {"lead": True, "also": [
                 ("uncooked", "Get Uncooked", "six patterns"),
                 ("feedback-loops", "Feedback Loops", "drive and habit"),
                 ("loop-atlas", "Loop Atlas", "the index"),
                 ("combo-stern", "The Loop Breaker", "reference"),
                 ("combo-stern-loop-love", "Loop Breaker Portal", "the system"),
                 ("Fake-Love", "The Counterfeit Loop", "through literature"),
             ]}),
            ("one-shape", "One Shape · Many Wells", "Unified guide",
             "A real need routed to a broken well, and the way back to the spring.",
             {"also": [("broken-cistern", "The Broken Cistern", "reflection"),
                       ("be-filled", "The Living Spring", "real delight")]}),
            ("architecture-of-desire", "Architecture of Desire", "Synthesis",
             "Why what we want most satisfies least: wanting, liking and play.",
             {"also": [("desire-master", "Desire Master", "freedom as training"),
                       ("the-fixed-point", "The Fixed Point", "never enough"),
                       ("the-seeking-machine", "The Seeking Machine", "restlessness"),
                       ("everything-mid", "Everything's Mid", "friction")]}),
            ("bait-constellation", "The Bait Constellation", "Field guide",
             "Thirty-seven ways people fish for something, sorted by what they catch.", {}),
        ],
    },
    {
        "id": "mind", "mode": "L8", "name": "Mind & body", "short": "Mind & body",
        "intro": "The brain and body that carry everything else: sleep, food, feelings and age.",
        "cards": [
            ("sleep-rest-peace", "Sleep, Rest, Peace", "Master guide",
             "Why you can't fall asleep, why eight hours can still leave you empty, and the older wisdom about stopping.",
             {"lead": True, "also": [
                 ("the-return-new", "Out of the Spiral", "the 2 a.m. mind"),
                 ("still-awake", "Why You're Still Awake", "one night"),
                 ("anatomy-of-rest", "The Anatomy of Rest", "two kinds"),
                 ("the-watches-of-the-night", "The Watches of the Night", "21:00 to dawn"),
                 ("the-weight-of-rest", "The Weight of Rest", "three strands"),
             ]}),
            ("predicting-mind", "The Predicting Mind", "Interactive guide",
             "How your brain predicts, why feelings happen, and what to do when you feel weird.", {}),
            ("huberman", "Brain & Body", "Protocols",
             "Huberman's daily protocols made practical, with the shaky claims flagged.", {}),
            ("how-not-eating-works", "How Not Eating Works", "Field guide",
             "Fasting as one loop of insulin, sodium and water, with every claim tiered.", {}),
            ("the-curves-under-the-stages", "The Curves Under the Stages", "Visual essay",
             "Seven gradients charted from ten to eighty, peaking and crossing.", {}),
            ("colour-of-middle-c", "The Colour of Middle C", "Interactive essay",
             "Why the rainbow has seven colours: a decision about music made in 1704.", {}),
        ],
    },
    {
        "id": "learning", "mode": "L8", "name": "Learning", "short": "Learning",
        "intro": "How things actually stick, how to teach so they do, and how to keep your mind where you put it.",
        "cards": [
            ("feels-like-learning", "Feels Like Learning", "Interactive lab",
             "Rereading feels like learning. Pulling it back out of your head is what works. Test it on yourself.",
             {"lead": True}),
            ("how-to-teach", "The Reconstruction Method", "Teaching",
             "Active recall, spacing and the point where experts need the opposite.", {}),
            ("focus", "The Stayed Mind", "Field guide",
             "Focus is noticing you left and coming back. Which focus numbers are myths, and Isaiah's stayed mind.", {}),
        ],
    },
    {
        "id": "making", "mode": "L8", "name": "Making", "short": "Making",
        "intro": "Notes from building things: design, code, sound and shipping.",
        "cards": [
            ("brand-atlas", "Brand Atlas", "Design system",
             "Every See Harder site sorted into the eight looks it uses, with five new directions for the next ones.",
             {"new": True}),
            ("specimens", "Specimens", "Field guide",
             "Web design patterns as live, labelled demos. The vocabulary, not just the code.", {"lead": True}),
            ("never-done", "Never Done", "Long read",
             "The build, ship, measure, learn loop, and how to know when to stop.", {}),
            ("app-playbook", "App Founder Playbook", "Playbook",
             "Six case files and 36 tips for shipping on your own.", {}),
            ("coding-agents-guide", "Coding Agents Guide", "Playbook",
             "Claude Code, Codex, effort levels and the skills worth building next.", {}),
            ("code-school", "Code School", "Essay",
             "What is still worth learning when models write the code.", {}),
            ("soundlab-mixing-academy", "SoundLab Academy", "Interactive",
             "Vocal mixing, EQ and compression in a studio that runs in the browser.", {}),
        ],
    },
]

ARCHIVE = [
    ("Twelve tribes, four builds", [
        ("twelve", "Twelve", "the simple doorway"),
        ("atlas-v3", "The Mirror", "Atlas III"),
        ("atlas-v2", "Atlas V2", "legacy experiment"),
        ("the-atlas", "Convergence Atlas", "the original"),
    ]),
    ("Earlier editions", [
        ("best-verses-v0", "Best Verses v0", "first build"),
        ("fear-of-god", "Fear of God", "first edition"),
        ("the-return", "The Return", "before Out of the Spiral"),
        ("happy-heisenberg", "Metanoia", "early protocol"),
    ]),
    ("Elsewhere", [
        ("/classic/", "Old homepage", "the first grid, still here"),
        ("/ru/", "Русский", "the Russian hub"),
    ]),
]

e = lambda s: html.escape(s, quote=True)


def lead_lenses(lenses):
    out = ['<ul class="lenses">']
    for i, (slug, title, note) in enumerate(lenses):
        out.append(
            f'<li><a class="lens lens-{i+1}" href="{href(slug)}">'
            f'<span class="lens-art" aria-hidden="true"></span>'
            f'<span class="lens-t">{e(title)}</span><span class="lens-n">{e(note)}</span></a></li>')
    out.append("</ul>")
    return "".join(out)


def fill(rem, per=3):
    """Spans for the cards after the lead, so no row is left half empty."""
    if rem <= 0:
        return []
    if per == 4 and rem % 4 == 0:
        return ["s3"] * rem
    out = []
    while rem > 3 or rem == 3:
        out += ["s4"] * 3
        rem -= 3
    return out + {0: [], 1: ["s12"], 2: ["s6", "s6"]}[rem]


def layout(mode, n):
    if mode == "pairs":
        return ["s6"] * (n - 1) + (["s12"] if n % 2 else ["s6"])
    if mode == "wide":
        return ["s12"] * n
    if mode == "L6":
        beside = min(4, n - 1)
        return ["L6"] + ["s3"] * beside + fill(n - 1 - beside, 4)
    beside = min(2, n - 1)
    return ["L8"] + ["s4"] * beside + fill(n - 1 - beside)


def mins(sec):
    m = round(sec / 60)
    return f"{m // 60} h" + (f" {m % 60} min" if m % 60 else "") if m >= 60 else f"{m} min"


PLAY = '<svg viewBox="0 0 24 24" aria-hidden="true"><path class="i-play" d="M8 5.5v13l11-6.5z"/><path class="i-pause" d="M7 5h3.5v14H7zM13.5 5H17v14h-3.5z"/></svg>'


def count(eps):
    return f"{len(eps)} parts · " if len(eps) > 1 else ""


def listen(slug, title, eps):
    total = sum(d for *_, d in eps)
    out = [f'<div class="listen"><span class="also-l">Audio overview <span class="listen-total">'
           f'{count(eps)}{mins(total)}</span></span><ol>']
    for src, part, name, dur in eps:
        out.append(
            f'<li><button class="ep" type="button" data-src="{e(src)}" data-from="{e(title)}{" · " + e(part) if part else ""}" '
            f'data-name="{e(name)}" data-page="{href(slug)}" data-dur="{dur}">'
            f'<span class="ep-ic">{PLAY}</span><span class="ep-t">{e(name)}</span>'
            f'<span class="ep-d">{mins(dur)}</span></button></li>')
    out.append("</ol></div>")
    return "".join(out)


def card(shelf, n, slug, title, kind, blurb, x, span="s4"):
    cls = ["card", span]
    if x.get("lead"):
        cls.append("lead")
    if x.get("lenses"):
        cls.append("wide")
    words = " ".join([title, kind, blurb] + [a[1] + " " + a[2] for a in x.get("also", []) + x.get("lenses", [])]
                     + (["audio listen podcast overview"] + [a[2] for a in x["audio"]] if x.get("audio") else []))
    num = f"{shelf['num']:02d}.{n:02d}"
    new = '<span class="new">New</span>' if x.get("new") else ""
    if x.get("audio"):
        new += '<span class="has-audio">Audio</span>'
        cls.append("with-audio")
    h = [f'<article class="{" ".join(cls)}" data-words="{e(words.lower())}">']
    h.append(f'<div class="card-top"><span class="kind">{e(kind)}</span>{new}<span class="num">{num}</span></div>')
    h.append(f'<h3 class="card-title"><a class="main" href="{href(slug)}">{e(title)}</a></h3>')
    h.append(f'<p class="blurb">{e(blurb)}</p>')
    if x.get("lenses"):
        h.append(lead_lenses(x["lenses"]))
    if x.get("audio"):
        h.append(listen(slug, title, x["audio"]))
    if x.get("also"):
        h.append('<div class="also"><span class="also-l">Also</span><ul>')
        for s, t, note in x["also"]:
            h.append(f'<li><a href="{href(s)}">{e(t)}<span class="also-n">{e(note)}</span></a></li>')
        h.append("</ul></div>")
    h.append('<span class="go" aria-hidden="true"><svg viewBox="0 0 24 24"><path d="M7 17 17 7M9 7h8v8"/></svg></span>')
    h.append("</article>")
    return "".join(h)


def build():
    spines, sections, nav = [], [], []
    total = 0
    for i, s in enumerate(SHELVES):
        s["num"] = i
        nav.append(f'<a href="#{s["id"]}" data-shelf="{s["id"]}"><span class="dot"></span>{e(s["short"])}</a>')
        cards = []
        count = 0
        spans = layout(s["mode"], len(s["cards"]))
        for n, (slug, title, kind, blurb, x) in enumerate(s["cards"], 1):
            cards.append(card(s, n, slug, title, kind, blurb, x, spans[n - 1]))
            spines.append((s["id"], href(slug), title))
            for ls, lt, _ in x.get("lenses", []):
                spines.append((s["id"], href(ls), lt))
            count += 1 + len([a for a in x.get("also", []) if "#" not in a[0]]) + len(x.get("lenses", []))  # a link into a page is not a piece
        total += count
        piece = "piece" if count == 1 else "pieces"
        sections.append(
            f'<section class="shelf" id="{s["id"]}" data-shelf="{s["id"]}" aria-labelledby="h-{s["id"]}">'
            f'<header class="shelf-head"><span class="shelf-num">{i:02d}</span>'
            f'<h2 id="h-{s["id"]}">{e(s["name"])}</h2>'
            f'<p class="shelf-intro">{e(s["intro"])}</p>'
            f'<span class="shelf-count">{count} {piece}</span></header>'
            f'<div class="cards">{"".join(cards)}</div></section>')

    arch_count = sum(len(g[1]) for g in ARCHIVE) - 2
    arch = ['<section class="shelf archive" id="archive" data-shelf="archive" aria-labelledby="h-archive">',
            f'<header class="shelf-head"><span class="shelf-num">{len(SHELVES):02d}</span><h2 id="h-archive">Archive</h2>'
            '<p class="shelf-intro">Earlier versions and side roads, kept as they were.</p>'
            f'<span class="shelf-count">{arch_count} pieces</span></header><div class="arch-grid">']
    for gname, items in ARCHIVE:
        arch.append(f'<div class="arch-col" data-words="{e(gname.lower())}"><h3>{e(gname)}</h3><ul>')
        for slug, title, note in items:
            arch.append(f'<li data-words="{e((title + " " + note).lower())}"><a href="{href(slug)}"><span class="arch-t">{e(title)}</span><span class="arch-n">{e(note)}</span></a></li>')
            if slug not in ("/", "/ru/"):
                spines.append(("archive", href(slug), title))
        arch.append("</ul></div>")
    arch.append("</div></section>")
    nav.append('<a href="#archive" data-shelf="archive"><span class="dot"></span>Archive</a>')
    total += arch_count

    sp = []
    for k, (shelf, url, title) in enumerate(spines):
        hsh = sum(ord(c) * (j + 7) for j, c in enumerate(title))
        w = 11 + hsh % 7
        hgt = 62 + (hsh // 7) % 38
        tone = (hsh // 3) % 4
        band = (hsh // 11) % 3
        lean = " first" if k == 0 or spines[k - 1][0] != shelf else ""
        if shelf == "archive" and k == len(spines) - 1:
            lean += " lean"
        sp.append(f'<a class="spine t{tone} b{band}{lean}" data-shelf="{shelf}" href="{url}" '
                  f'style="--w:{w}px;--h:{hgt}%" aria-label="{e(title)}" data-title="{e(title)}"></a>')

    def asset_version(name):
        """Short content hash, so a changed stylesheet or script is never served stale."""
        import hashlib
        data = open(os.path.join(ROOT, "home", name), "rb").read()
        return hashlib.sha1(data).hexdigest()[:8]
    tpl = open(os.path.join(ROOT, "tools", "home-template.html"), encoding="utf-8").read()
    out = (tpl.replace("{{NAV}}", "".join(nav))
              .replace("{{SPINES}}", "".join(sp))
              .replace("{{SHELVES}}", "".join(sections) + "".join(arch))
              .replace("{{TOTAL}}", str(total))
              .replace("{{SHELFCOUNT}}", str(len(SHELVES) + 1))
              .replace("{{CSSV}}", asset_version("home.css"))
              .replace("{{JSV}}", asset_version("home.js")))
    v2 = os.path.join(ROOT, "home", "v2", "index.html") if NEXT_IS_HOME else os.path.join(ROOT, "home", "index.html")
    os.makedirs(os.path.dirname(v2), exist_ok=True)
    open(v2, "w", encoding="utf-8").write(out)
    print(f"{os.path.relpath(v2, ROOT)}: {total} pieces, {len(spines)} spines")
    build_next(total)


# ---- the redesigned home (/home/next/) ---------------------------------------
# Every card carries its own page: a slice of that page's hero, its colours
# and an icon. The bookcase up top shows every piece as a spine in its page's
# colour; pointing at one opens a preview of the page.

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from home_icons import ICON, SHELF_ICON, sprite  # noqa: E402

# Every live English episode in tools/audio.json also plays from its page's home card
# (Received keeps its own list above; its episodes live in /received/audio/).
AUDIO = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "audio.json"), encoding="utf-8"))
for _shelf in SHELVES:
    for _c in _shelf["cards"]:
        # A card also carries the episodes of its sub-pages (father-inside-time/lesson-6, ...).
        _eps = [x for k, p in AUDIO["pages"].items() if k == _c[0] or k.startswith(_c[0] + "/")
                for x in p["episodes"] if x.get("live") and not x.get("r")]
        if _eps and "audio" not in _c[4]:
            _c[4]["audio"] = [(f'{AUDIO["host"]}{x["s"]}.m4a', "", x["t"], x["d"]) for x in _eps]

# While False the redesign builds to /home/next/ as a preview, marked noindex,
# and the shelved home above stays at /home/. Set True to make it the home.
NEXT_IS_HOME = True

SHELF_TONE = {  # fallback colours for a piece with no art yet: (accent, ink on it)
    "start": ("#3352D8", "#FFFFFF"), "scripture": ("#8C2A2A", "#FFFFFF"), "church": ("#E3AB3E", "#21170A"),
    "where": ("#0F6872", "#FFFFFF"), "calling": ("#1F2E8F", "#FFFFFF"), "heart": ("#B03D55", "#FFFFFF"),
    "loops": ("#17180F", "#CBE54B"), "mind": ("#2C6A46", "#FFFFFF"), "learning": ("#C2531B", "#FFFFFF"),
    "making": ("#2B2E35", "#F1F2F5"), "archive": ("#A39C8F", "#17150F"),
}


def slug_of(url):
    return url.split("?")[0].split("#")[0].strip("/").split("/")[0]


def load_art():
    p = os.path.join(ROOT, "home", "art", "art.json")
    return json.load(open(p)) if os.path.exists(p) else {}


def _rgb(h):
    return [int(h[i:i + 2], 16) for i in (1, 3, 5)]


def _mix(a, b, t):
    a, b = _rgb(a), _rgb(b)
    return "#%02X%02X%02X" % tuple(round(x + (y - x) * t) for x, y in zip(a, b))


def _lum(h):
    def ch(v):
        v /= 255
        return v / 12.92 if v <= .03928 else ((v + .055) / 1.055) ** 2.4
    r, g, b = _rgb(h)
    return .2126 * ch(r) + .7152 * ch(g) + .0722 * ch(b)


def _contrast(a, b):
    la, lb = sorted((_lum(a), _lum(b)), reverse=True)
    return (la + .05) / (lb + .05)


def tone(slug, shelf, art):
    """(accent, ink on accent, page background) for a piece."""
    a = art.get(slug)
    if not a:
        ac, on = SHELF_TONE[shelf]
        return ac, on, ac
    return a["ac"], a["on"], a["bg"]


def icon_for(slug, shelf):
    return ICON.get(slug, SHELF_ICON.get(shelf, "rings"))


def use(icon, cls=""):
    c = f' class="{cls}"' if cls else ""
    return f'<svg{c} aria-hidden="true"><use href="#i-{icon}"/></svg>'


def _load_json(*parts):
    p = os.path.join(ROOT, *parts)
    return json.load(open(p)) if os.path.exists(p) else {}


COLOURS = _load_json("home", "art", "colours.json")   # tools/site-colours.py: each page's own colours
CLASSIC_ICONS = _load_json("tools", "classic_icons.json")  # each page's mark, as the old home drew it
PAPER_L, PAPER_D = "#FBF9F4", "#1B1A16"
INK_L, INK_D = "#FFFDF8", "#12110E"


def _readable(c, ground, toward, need):
    for _ in range(30):
        if _contrast(c, ground) >= need:
            break
        c = _mix(c, toward, .07)
    return c


def site_tone(slug, shelf, art):
    """A card's own colours, light and dark, as CSS custom properties."""
    c = COLOURS.get(slug)
    ac = (c or {}).get("ac") or SHELF_TONE[shelf][0]
    a_l = _readable(ac, PAPER_L, "#17150F", 4.6)
    a_d = _readable(ac, PAPER_D, "#FFFFFF", 6)
    on = lambda a: INK_L if _contrast(a, INK_L) >= _contrast(a, INK_D) else INK_D
    pg = (c or {}).get("bg") or tone(slug, shelf, art or load_art())[2]
    pg_d = (c or {}).get("dbg", pg) if has_dark(slug) else pg
    # --pg/--pg-d: the picture's own ground, behind it, so no sliver of card colour shows at its edge
    return f"--a-l:{a_l};--on-l:{on(a_l)};--a-d:{a_d};--on-d:{on(a_d)};--pg-l:{pg};--pg-d:{pg_d}"


def site_mark(slug, shelf, cls="card-ic"):
    """The page's own icon in a small chip: the old home's drawing, else the shelf set's."""
    svg = CLASSIC_ICONS.get(slug)
    inner = svg.replace("<svg ", '<svg aria-hidden="true" ', 1) if svg else use(icon_for(slug, shelf))
    return f'<span class="{cls}">{inner}</span>'


def has_dark(slug):
    return bool(COLOURS.get(slug, {}).get("darkart")) and os.path.exists(os.path.join(ROOT, "og", f"{slug}-d-s.webp"))


def has_og(slug):
    return bool(slug) and os.path.exists(os.path.join(ROOT, "og", f"{slug}-s.webp"))


def pic(slug, art):
    """The small picture for a piece: its link-preview image, else its old first-screen shot."""
    if has_og(slug):
        return f"/og/{slug}-s.webp"
    return f"/home/art/{slug}-s.webp" if slug in art else ""


def art_img(slug, art, sizes, eager=False):
    """A piece's link-preview image (its hero re-set at 1200x630), or nothing."""
    load = 'fetchpriority="high"' if eager else 'loading="lazy"'
    if has_og(slug):
        if has_dark(slug):  # light and dark pictures; the page's theme shows one, and the hidden one never loads
            return (f'<img class="lt" src="/og/{slug}-s.webp" srcset="/og/{slug}-s.webp 600w, /og/{slug}.webp 1200w" '
                    f'sizes="{sizes}" width="600" height="315" alt="" decoding="async" {load}>'
                    f'<img class="dk" src="/og/{slug}-d-s.webp" srcset="/og/{slug}-d-s.webp 600w, /og/{slug}-d.webp 1200w" '
                    f'sizes="{sizes}" width="600" height="315" alt="" decoding="async" loading="lazy">')
        lp = "" if COLOURS.get(slug, {}).get("dark", True) else ' class="lp"'
        return (f'<img{lp} src="/og/{slug}-s.webp" srcset="/og/{slug}-s.webp 600w, /og/{slug}.webp 1200w" '
                f'sizes="{sizes}" width="600" height="315" alt="" decoding="async" {load}>')
    if slug not in art:
        return ""
    return (f'<img src="/home/art/{slug}-s.webp" srcset="/home/art/{slug}-s.webp 560w, /home/art/{slug}.webp 1120w" '
            f'sizes="{sizes}" width="560" height="350" alt="" decoding="async" {load}>')


RELATED = {  # other shelves a piece belongs next to; drawn as badges on its card
    "the-whole": ["loops", "mind"], "throughline": ["scripture", "mind"], "what-held-up": ["mind", "learning"],
    "the-thread": ["church"], "most-best-verses": ["where"], "the-word": ["mind"], "faith": ["where"],
    "salvation": ["where"], "fear-of-god-ii": ["heart"], "judgment": ["church"], "spirit-soul-body": ["mind"],
    "ecclesia": ["church"], "given": ["calling"], "word-in-season": ["calling"], "one-accord": ["church"],
    "graded": ["learning"], "vine-and-branches": ["scripture"], "soundings": ["scripture"],
    "three-territories": ["scripture"], "draw-near": ["heart"], "father-inside-time": ["heart"],
    "firsthand": ["calling"], "inner-room": ["mind"], "same-fire": ["heart"], "something-in-the-air": ["mind"],
    "called": ["scripture", "where"], "voice-and-calling": ["scripture", "heart"], "received": ["loops"], "hurt-for": ["where"], "pursue-or-wait": ["where"],
    "the-gap": ["mind"], "tuned": ["mind"], "two-hundred-milliseconds": ["mind"], "the-loop": ["heart", "mind"],
    "one-shape": ["scripture"], "architecture-of-desire": ["mind"], "bait-constellation": ["heart"],
    "sleep-rest-peace": ["scripture"], "predicting-mind": ["heart"], "huberman": ["learning"],
    "the-curves-under-the-stages": ["learning"], "colour-of-middle-c": ["making"], "feels-like-learning": ["mind"],
    "how-to-teach": ["mind"], "focus": ["mind"], "specimens": ["learning"], "never-done": ["loops"],
    "app-playbook": ["learning"], "coding-agents-guide": ["learning"], "code-school": ["learning"],
    "soundlab-mixing-academy": ["learning"],
}


def plan_next(cards):
    """Rows that always fill. A piece alone on its shelf lies wide as the feature. A piece with three
    or more companions takes a whole row, picture beside its words and its index, so a long list never
    stretches the cards next to it. The rest run three across; a short last row splits into halves,
    and when the shelf drops to two across an odd one out lies wide."""
    if len(cards) == 1:
        return [(cards[0], "feature")]
    rich = [c for c in cards if len(c[4].get("also", [])) >= 3]
    plain = [c for c in cards if len(c[4].get("also", [])) < 3]
    out = [(c, "rich") for c in rich]
    n = len(plain)
    if n == 1:
        spans = ["lone"]
    else:
        rem = n % 3
        spans = (["s4"] * n if rem == 0 else ["s4"] * (n - 2) + ["s6"] * 2 if rem == 2
                 else ["s4"] * (n - 4) + ["s6"] * 4)
        if n % 2:
            spans[-1] += " odd2"
    return out + list(zip(plain, spans))


SIZES = {"rich": "(max-width: 820px) 92vw, 520px", "lone": "(max-width: 640px) 92vw, 700px",
         "feature": "(max-width: 640px) 92vw, (max-width: 1080px) 92vw, 700px",
         "wide": "(max-width: 640px) 92vw, (max-width: 1080px) 92vw, 600px",
         "s6": "(max-width: 640px) 92vw, (max-width: 1080px) 46vw, 580px",
         "s4": "(max-width: 640px) 92vw, (max-width: 1080px) 46vw, 380px"}


def badges(shelf_id, slug, names):
    """The other topics a piece leans toward; its own topic is already the band it sits in."""
    rel = [r for r in RELATED.get(slug, []) if r != shelf_id]
    if not rel:
        return ""
    out = [f'<a class="tag" data-shelf="{r}" href="#{r}">{e(names[r])}</a>' for r in rel]
    return "".join(out)


ARROW = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12h13M13 6l6 6-6 6"/></svg>'

COVERS = {
    # A set cover for pieces whose own first screen reads busy at card size.
    "called": ('<span class="cv cv-called"><span class="cv-eye">Purpose, calling, gifts, the voice of God</span>'
               '<span class="cv-title">Called<i>.</i></span>'
               '<span class="cv-roots"><span><em>vox</em>a voice</span><span><em>vocare</em>to call</span>'
               '<span><em>vocatio</em>a summons</span></span></span>'),
}


def listen_next(slug, title, eps):
    """The episode list folded behind one line, so the card reads first and plays second."""
    total = sum(d for *_, d in eps)
    body = listen(slug, title, eps)
    body = body[body.index("<ol>"):body.rindex("</div>")]
    return (f'<details class="listen"><summary><span class="ep-ic">{PLAY}</span>'
            f'<span>Listen to the audio overview</span><span class="listen-total">{count(eps)}{mins(total)}</span>'
            f'</summary>{body}</details>')


def card_next(shelf, n, slug, title, kind, blurb, x, span, art, names, first=False):
    s = slug_of(href(slug))
    cls = ["card", span]
    words = " ".join([title, kind, blurb] + [a[1] + " " + a[2] for a in x.get("also", []) + x.get("lenses", [])]
                     + [names[r] for r in RELATED.get(s, [])]
                     + (["audio listen podcast overview"] + [a[2] for a in x["audio"]] if x.get("audio") else []))
    marks = '<span class="pill pill-new">New</span>' if x.get("new") else ""
    cover = s in COVERS and not has_og(s)
    img = (COVERS[s] if cover else "") or art_img(s, art, SIZES[span.split()[0]], eager=first)
    h = [f'<article class="{" ".join(cls)}" style="{site_tone(s, shelf["id"], art)}" data-words="{e(words.lower())}">']
    h.append(f'<a class="shot{"" if img else " bare"}{" has-cover" if cover else ""}" href="{href(slug)}" tabindex="-1" aria-hidden="true">'
             f'{img or use(icon_for(s, shelf["id"]), "art-icon")}</a>')
    h.append('<div class="card-body">')
    h.append(f'<div class="card-head">{site_mark(s, shelf["id"])}<h3 class="card-title"><a class="main" href="{href(slug)}">{e(title)}</a></h3></div>')
    h.append(f'<p class="blurb">{e(blurb)}</p>')
    h.append(f'<p class="pills"><span class="pill pill-kind">{e(kind)}</span>{marks}{badges(shelf["id"], s, names)}</p>')
    if x.get("audio"):
        h.append(listen_next(slug, title, x["audio"]))
    if x.get("also"):
        inside = all("#" in a[0] for a in x["also"])
        label = "Inside" if inside else "Also on this shelf"
        if len(x["also"]) < 3:  # one or two companions: a single quiet line, so the card keeps its neighbours' height
            links = " · ".join(f'<a href="{href(a_s)}" title="{e(a_n)}">{e(a_t)}</a>' for a_s, a_t, a_n in x["also"])
            h.append(f'<p class="also-line"><span class="also-l">{label}</span>{links}</p>')
    h.append("</div>")
    if len(x.get("also", [])) >= 3:  # a long index runs under the whole card, so the picture beside the words shows whole
        h.append(f'<div class="also"><span class="also-l">{label}</span><ul>')
        for a_s, a_t, a_n in x["also"]:
            h.append(f'<li><a href="{href(a_s)}"><span class="also-t">{e(a_t)}</span><span class="also-n">{e(a_n)}</span></a></li>')
        h.append("</ul></div>")
    if x.get("lenses"):  # the lenses run as a strip under the whole card, not down its side
        h.append('<ul class="lenses">')
        for ls, lt, ln in x["lenses"]:
            l = slug_of(href(ls))
            h.append(f'<li><a class="lens" href="{href(ls)}">'
                     f'<span class="lens-art">{art_img(l, art, "(max-width: 640px) 44vw, 280px")}</span>'
                     f'<span class="lens-t">{use(icon_for(l, shelf["id"]))}{e(lt)}</span><span class="lens-n">{e(ln)}</span></a></li>')
        h.append("</ul>")
    h.append("</article>")
    return "".join(h)


def book(shelf_id, url, title, kind, blurb, art, k):
    """A thin spine in its shelf's colour; the site itself shows in the preview."""
    s = slug_of(url)
    ac, on, pg = tone(s, shelf_id, art)
    hsh = sum(ord(c) * (j + 7) for j, c in enumerate(title))
    w = 10 + hsh % 5
    hgt = 62 + (hsh // 7) % 37
    t = (hsh // 5) % 4
    band = (hsh // 11) % 3
    pic_ = pic(s, art)
    return (f'<a class="book t{t} b{band}" href="{url}" data-shelf="{shelf_id}" data-title="{e(title)}" data-kind="{e(kind)}" '
            f'data-blurb="{e(blurb)}" data-art="{pic_}"{f' data-art-d="/og/{s}-d-s.webp" data-pg-d="{COLOURS[s].get("dbg", "#15140F")}"' if has_dark(s) else ""} data-icon="{icon_for(s, shelf_id)}" '
            f'style="--w:{w}px;--h:{hgt}%" data-ac="{ac}" data-on="{on}" data-pg="{pg}" aria-label="{e(title)}, {e(kind.lower())}"></a>')


# ---- New and updated: the latest pieces, newest first, above the shelves ------
# Each still sits on its own shelf too. Add a line here when a piece ships or
# changes a lot; the row shows the first FRESH_SHOW. (slug, date, mark, note)
# mark is "New" or "Updated"; note (optional) says what changed.
FRESH = [
    ("downcast", "2026-12-21", "New", "A crushed spirit, dry bones and a dim wick: what is mood, what is spirit, what is enemy, and how a head gets lifted."),
    ("father-inside-time", "2026-12-15", "Updated", "Guest session added: seven things the blood of Jesus does, and the blood that speaks a better word than Abel's."),
    ("unveiled", "2026-12-14", "New", "How to read the Bible with Jesus in the middle, fifteen common confusions about God, and where to start."),
    ("voice-and-calling", "2026-12-05", "New", "The master guide: hearing God, calling and purpose in one place, with every disputed claim graded."),
    ("what-held-up", "2026-12-04", "New", None),
    ("called", "2026-12-04", "New", None),
    ("received", "2026-11-29", "Updated", "Five short steps up top, and a five-part audio series."),
    ("hurt-for", "2026-11-11", "New", None),
    ("vine-and-branches", "2026-11-11", "New", None),
    ("firsthand", "2026-11-09", "New", None),
    ("pursue-or-wait", "2026-11-09", "New", None),
    ("rendered", "2026-11-09", "New", "Taylor Welch's layered model of gifts, laid out and checked."),
]
FRESH_SHOW = 7
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()


def find_piece(slug):
    """(shelf id, title, kind, blurb) for a slug, from the shelves or a card's companions."""
    for s in SHELVES:
        for c_slug, title, kind, blurb, x in s["cards"]:
            if slug_of(href(c_slug)) == slug:
                return s["id"], title, kind, blurb
            for a_s, a_t, a_n in x.get("also", []) + x.get("lenses", []):
                if "#" not in a_s and slug_of(href(a_s)) == slug:
                    return s["id"], a_t, a_n[:1].upper() + a_n[1:], ""
    raise KeyError(f"FRESH lists {slug}, which is on no shelf")


def fresh_row(art, names):
    items = []
    for i, (slug, date, mark, note) in enumerate(FRESH[:FRESH_SHOW]):
        shelf, title, kind, blurb = find_piece(slug)
        y, m, d = (int(v) for v in date.split("-"))
        when = f"{MONTHS[m - 1]} {d}"
        img = art_img(slug, art, "(max-width: 640px) 92vw, (max-width: 1080px) 46vw, 600px" if i == 0 else
                      "(max-width: 640px) 92vw, (max-width: 1080px) 46vw, 300px") or use(icon_for(slug, shelf), "art-icon")
        text = note or blurb
        items.append(
            f'<li class="fresh-card{" first" if i == 0 else ""}" data-shelf="{shelf}" style="{site_tone(slug, shelf, art)}">'
            f'<a href="{href(slug)}"><span class="fresh-art{"" if (slug in art or has_og(slug)) else " bare"}">{img}</span>'
            f'<span class="fresh-body"><span class="fresh-meta"><span class="fresh-mark m-{mark.lower()}">{e(mark)}</span>'
            f'<time datetime="{date}">{when}</time></span>'
            f'<span class="fresh-title">{site_mark(slug, shelf, "card-ic fresh-ic")}{e(title)}</span>'
            + (f'<span class="fresh-blurb">{e(text)}</span>' if text else "") +
            f'<span class="fresh-shelf">{use(SHELF_ICON.get(shelf, "rings"))}{e(names[shelf])} · {e(kind)}</span>'
            f'</span></a></li>')
    return ('<section class="fresh" id="new" aria-labelledby="h-new"><div class="shelf-in">'
            '<header class="fresh-head"><p class="fresh-eye"><span class="pulse" aria-hidden="true"></span>New and updated</p>'
            '<h2 id="h-new">Just added</h2>'
            '<p class="fresh-intro">The latest pieces, newest first. Each one also sits on its own shelf below.</p></header>'
            f'<ol class="fresh-list">{"".join(items)}</ol></div></section>')


HEADMETA = """<link rel="canonical" href="https://seeharder.com/">
<link rel="alternate" hreflang="en" href="https://seeharder.com/">
<link rel="alternate" hreflang="ru" href="https://seeharder.com/ru/">
<link rel="alternate" hreflang="x-default" href="https://seeharder.com/">
<meta property="og:type" content="website">
<meta property="og:site_name" content="See Harder">
<meta property="og:url" content="https://seeharder.com/">
<meta property="og:title" content="See Harder: field guides, Bible studies and visual essays">
<meta property="og:description" content="Field guides, visual essays and Bible studies from See Harder, shelved by what they are about.">
<meta property="og:image" content="https://seeharder.com/og/home.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">"""

REDIRECT = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>See Harder</title>
<meta name="robots" content="noindex">
<link rel="canonical" href="https://seeharder.com/">
<meta http-equiv="refresh" content="0; url=/">
<script>location.replace('/' + location.hash);</script>
</head>
<body><p>The home moved to <a href="/">See Harder</a>.</p></body>
</html>
"""


def all_slugs():
    """Every piece the home links to, for tools/shoot-heroes.mjs."""
    out = set()
    for s in SHELVES:
        for slug, _t, _k, _b, x in s["cards"]:
            out.add(slug)
            out.update(ls for ls, _lt, _ln in x.get("lenses", []))
            out.update(a[0] for a in x.get("also", []) if "#" not in a[0])
    for _h, items in ARCHIVE:
        out.update(slug for slug, _t, _n in items)
    return sorted(slug_of(href(s)) for s in out if slug_of(href(s)))


def build_next(total):
    art = load_art()
    names = {s["id"]: s["short"] for s in SHELVES}
    names["archive"] = "Archive"
    bays, sections, nav = [], [], []
    for i, s in enumerate(SHELVES):
        s["num"] = i
        nav.append(f'<a href="#{s["id"]}" data-shelf="{s["id"]}"><span class="dot"></span>{e(s["short"])}</a>')
        cards, books, count = [], [], 0
        for n, ((slug, title, kind, blurb, x), span) in enumerate(plan_next(s["cards"]), 1):
            cards.append(card_next(s, n, slug, title, kind, blurb, x, span, art, names, first=(i == 0 and n == 1)))
            books.append(book(s["id"], href(slug), title, kind, blurb, art, len(books)))
            for ls, lt, ln in x.get("lenses", []):
                books.append(book(s["id"], href(ls), lt, "Church history " + ln, blurb, art, len(books)))
            count += 1 + len([a for a in x.get("also", []) if "#" not in a[0]]) + len(x.get("lenses", []))
        piece = "piece" if count == 1 else "pieces"
        bays.append(f'<div class="bay" data-shelf="{s["id"]}"><div class="bay-books">{"".join(books)}</div>'
                    f'<a class="bay-label" href="#{s["id"]}"><b>{i:02d}</b>{e(s["short"])}</a></div>')
        sections.append(
            f'<section class="shelf" id="{s["id"]}" data-shelf="{s["id"]}" aria-labelledby="h-{s["id"]}"><div class="shelf-in">'
            f'<header class="shelf-head"><span class="shelf-num">{i:02d}</span>'
            f'<h2 id="h-{s["id"]}">{e(s["name"])}</h2>'
            f'<p class="shelf-intro">{e(s["intro"])}</p>'
            f'<span class="shelf-count">{count} {piece}</span></header>'
            f'<div class="cards">{"".join(cards)}</div></div></section>')

    arch_count = sum(len(g[1]) for g in ARCHIVE) - 2
    arch = ['<section class="shelf archive" id="archive" data-shelf="archive" aria-labelledby="h-archive"><div class="shelf-in">',
            f'<header class="shelf-head"><span class="shelf-num">{len(SHELVES):02d}</span><h2 id="h-archive">Archive</h2>'
            '<p class="shelf-intro">Earlier versions and side roads, kept as they were.</p>'
            f'<span class="shelf-count">{arch_count} pieces</span></header><div class="arch-grid">']
    abooks = []
    for gname, items in ARCHIVE:
        arch.append(f'<div class="arch-col" data-words="{e(gname.lower())}"><h3>{e(gname)}</h3><ul>')
        for slug, title, note in items:
            s_ = slug_of(href(slug)) if slug not in ("/", "/ru/", "/classic/") else ""
            thumb = (f'<span class="arch-art" style="--ac:{tone(s_, "archive", art)[0]}">'
                     f'{art_img(s_, art, "56px") or use(icon_for(s_, "archive"))}</span>') if s_ else ""
            arch.append(f'<li data-words="{e((title + " " + note).lower())}"><a href="{href(slug)}">{thumb}'
                        f'<span class="arch-t">{e(title)}</span><span class="arch-n">{e(note)}</span></a></li>')
            if s_:
                abooks.append(book("archive", href(slug), title, "Archive · " + note, gname, art, len(abooks)))
        arch.append("</ul></div>")
    arch.append("</div></div></section>")
    nav.append('<a href="#archive" data-shelf="archive"><span class="dot"></span>Archive</a>')
    bays.append(f'<div class="bay" data-shelf="archive"><div class="bay-books">{"".join(abooks)}</div>'
                f'<a class="bay-label" href="#archive"><b>{len(SHELVES):02d}</b>Archive</a></div>')

    def asset_version(name):
        import hashlib
        return hashlib.sha1(open(os.path.join(ROOT, "home", name), "rb").read()).hexdigest()[:8]

    live = NEXT_IS_HOME
    banner = "" if live else (
        '<p class="preview-bar">A preview of the new home. The current one stays at '
        '<a href="/home/">/home/</a> until this one replaces it.</p>')
    tpl = open(os.path.join(ROOT, "tools", "home-next-template.html"), encoding="utf-8").read()
    nav.insert(0, '<a href="#new" class="nav-new"><span class="dot"></span>New</a>')
    out = (tpl.replace("{{NAV}}", "".join(nav))
              .replace("{{FRESH}}", fresh_row(art, names))
              .replace("{{BAYS}}", "".join(bays))
              .replace("{{SHELVES}}", "".join(sections) + "".join(arch))
              .replace("{{SPRITE}}", sprite())
              .replace("{{BANNER}}", banner)
              .replace("{{ROBOTS}}", "" if live else '<meta name="robots" content="noindex">')
              .replace("{{BASE}}", "/home/")
              .replace("{{HOME}}", "/" if live else "/home/next/")
              .replace("{{HEADMETA}}", HEADMETA if live else "")
              .replace("{{TOTAL}}", str(total))
              .replace("{{SHELFCOUNT}}", str(len(SHELVES) + 1))
              .replace("{{CSSV}}", asset_version("next.css"))
              .replace("{{JSV}}", asset_version("next.js")))
    dest = os.path.join(ROOT, "index.html") if live else os.path.join(ROOT, "home", "next", "index.html")
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    open(dest, "w", encoding="utf-8").write(out)
    if live:  # the old preview address and the shelved V2's address both lead home now
        for old in ("home/next", "home"):
            open(os.path.join(ROOT, old, "index.html"), "w", encoding="utf-8").write(REDIRECT)
    print(f"{os.path.relpath(dest, ROOT)}: {total} pieces, {len(art)} with art")


if __name__ == "__main__":
    build()
