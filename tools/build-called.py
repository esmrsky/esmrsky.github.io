#!/usr/bin/env python3
"""Build /called/index.html, the hub's one place for purpose, calling, gifts and hearing God.

The English markup carries its Russian in data-ru attributes, as every hub page does, so
`python3 tools/build-ru.py called` can bake /called/ru/ from it. Content lives in this file
in English/Russian pairs; called.css and called.js hold the look and the behaviour.

Scripture quoted in full is NIV (English) and НРП (Russian), taken from verses already on
the hub (tools/called-verses.json); every other reference is linked and read by the
shared scripture popover.

OUT OF DATE: called/index.html has moved on. This script refuses to run unless REBUILD_CALLED=yes.
"""
from __future__ import annotations

import json
import os
from html import escape

if os.environ.get("REBUILD_CALLED") != "yes":
    raise SystemExit("Stopped: this script is behind the page. Running it would overwrite called/index.html, its Learn mode "
                     "and its newer Russian. Edit called/index.html and called/ru/index.html by hand.")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "called", "index.html")
VERSES = json.load(open(os.path.join(ROOT, "tools", "called-verses.json"), encoding="utf-8"))

RU_BOOK = {
    "Mark": "Мк", "Romans": "Рим", "1 Peter": "1 Пет", "1 Corinthians": "1 Кор",
    "Ephesians": "Еф", "John": "Ин", "Galatians": "Гал", "Exodus": "Исх",
}


def A(s: str) -> str:
    return escape(s, quote=True)


def RA(s: str) -> str:
    """A data-ru value is an HTML fragment: build-ru only turns &quot; back into a quote,
    so markup has to stay as markup and only the quotes and bare ampersands are escaped."""
    return s.replace("&", "&amp;").replace('"', "&quot;")


def el(tag: str, en: str, ru: str | None = None, attrs: str = "") -> str:
    a = (" " + attrs) if attrs else ""
    r = f' data-ru="{RA(ru)}"' if ru is not None else ""
    return f"<{tag}{a}{r}>{en}</{tag}>"


def ru_ref(ref: str) -> str:
    book, rest = ref.rsplit(" ", 1)
    return f"{RU_BOOK[book]} {rest}"


def verse(ref: str) -> str:
    v = VERSES[ref]
    return ('<blockquote class="verse">'
            + el("q", v["en"], v["ru"], 'class="esv-skip"')
            + el("cite", f"{ref} · NIV", f"{ru_ref(ref)} · НРП")
            + "</blockquote>")


def grade(kind: str) -> str:
    names = {
        "text": ("Scripture says", "Говорит Писание"),
        "measured": ("Measured", "Измерено"),
        "reading": ("A reading", "Толкование"),
        "contested": ("Contested", "Спорно"),
    }
    en, ru = names[kind]
    return el("span", en, ru, f'class="grade g-{kind}"')


def sec_head(num: str, label: tuple, h2: tuple, lede: tuple) -> str:
    return ('<header class="sec-head">'
            + f'<div class="sec-num"><b>{num}</b>' + el("span", *label) + "</div>"
            + el("h2", *h2) + el("p", *lede, 'class="lede"') + "</header>")


def sub_h(small: tuple, h: tuple, ident: str = "") -> str:
    i = f' id="{ident}"' if ident else ""
    return f'<h3 class="sub-h"{i}>' + el("small", *small) + el("span", *h) + "</h3>"


# ------------------------------------------------------------------------------------------
# 01 layers
# ------------------------------------------------------------------------------------------
LAYERS = [
    dict(id="someone", t=("Someone", "Тот, Кто зовёт"),
         s=("The caller, before the career", "Зовущий, а не карьера"),
         w=("Everyone · settled", "Для всех · решено"),
         h3=("Called by Someone before anything else", "Сначала призван Кем-то, а потом уже к чему-то"),
         q=("Who is calling?", "Кто зовёт?"),
         body=("Os Guinness calls this the primary calling: the call “by the Lord, to the Lord, for the Lord”, rooted in Jesus’ “Follow me.” Everything you do comes second and flows out of it. When the two get split, he warns, work becomes idolatry.",
               "Ос Гиннесс называет это первичным призванием: зов «Господом, к Господу, ради Господа», который начинается с «Следуй за Мной». Всё, что ты делаешь, вторично и вытекает отсюда. Если их разорвать, предупреждает он, работа становится идолом."),
         verse="Mark 3:14",
         dl=[(("Order", "Порядок"), ("With him first, then sent. The Twelve were appointed to be with him before they were sent out.", "Сначала с Ним, потом посланы. Двенадцать были избраны быть с Ним раньше, чем идти проповедовать.")),
             (("Changes?", "Меняется?"), ("No. This one is the same on your best and worst day.", "Нет. Он один и тот же в лучший и в худший твой день.")),
             (("Read more", "Подробнее"), ('<a href="/firsthand/">Firsthand</a>, <a href="/draw-near/">Draw Near</a>', '<a href="/firsthand/">Из первых уст</a>, <a href="/draw-near/ru/">Приблизьтесь</a>'))]),
    dict(id="purpose", t=("Common purpose", "Общая цель"),
         s=("What every life in Christ is for", "Для чего каждая жизнь во Христе"),
         w=("Everyone · settled", "Для всех · решено"),
         h3=("The purpose isn’t hidden, and it isn’t unique to you", "Цель не спрятана и не уникальна для тебя"),
         q=("What is any life in Christ for?", "Для чего вообще жизнь во Христе?"),
         body=("Love God, love your neighbour, and be made like Jesus along the way. Given puts it plainly: your gifts and your calling serve this purpose, and they never replace it. If you are anxious about “finding your purpose”, this layer is already found.",
               "Любить Бога, любить ближнего и по пути становиться похожим на Иисуса. На сайте «Дано» это сказано прямо: дары и призвание служат этой цели и никогда её не заменяют. Если ты тревожишься, что «не нашёл своё предназначение», этот слой уже найден."),
         verse="Romans 8:29",
         dl=[(("What it rules out", "Что исключает"), ("A purpose so private that only you can know it, or one that only counts once you find the right job.", "Цель настолько личную, что знаешь её только ты, или такую, которая начинает считаться только на «правильной» работе.")),
             (("Changes?", "Меняется?"), ("No.", "Нет.")),
             (("Read more", "Подробнее"), ('<a href="/given/#rings">Given, the three rings</a>', '<a href="/given/ru/#rings">Дано, три кольца</a>'))]),
    dict(id="gifts", t=("Gifts", "Дары"),
         s=("Grace taking a shape, for someone else", "Благодать, принявшая форму ради другого"),
         w=("Given · mostly stable", "Даны · в основном устойчивы"),
         h3=("Gifts are grace with a shape", "Дар есть благодать, принявшая форму"),
         q=("What has God put in your hands for others?", "Что Бог вложил тебе в руки ради других?"),
         body=("<i>Charisma</i> is built on <i>charis</i>, grace. The Spirit hands gifts out as he decides, so that other people are served. They are discovered mostly in use, and confirmed by the people they help. Rendered adds a hard point: a gift keeps working whatever state its owner is in, so the container matters as much as the gift.",
               "<i>Харизма</i> происходит от <i>харис</i>, благодать. Дух раздаёт дары, как Сам решает, чтобы служить другим. Их открывают в основном в деле, а подтверждают те, кому они помогли. «Проявлено» добавляет неудобную мысль: дар работает в любом состоянии своего носителя, поэтому сосуд важен не меньше дара."),
         verse="1 Peter 4:10",
         dl=[(("Changes?", "Меняется?"), ("The gifts stay (Romans 11:29). Which ones lead can shift with the season.", "Дары остаются (Рим 11:29). Какие из них ведущие, может меняться со временем.")),
             (("Read more", "Подробнее"), ('<a href="#gifts">Section 04 below</a>, <a href="/given/">Given</a>, <a href="/rendered/">Rendered</a>', '<a href="#gifts">Раздел 04 ниже</a>, <a href="/given/ru/">Дано</a>, <a href="/rendered/">Проявлено</a>'))]),
    dict(id="station", t=("Station", "Место"),
         s=("Where you have been placed", "Куда тебя поставили"),
         w=("Yours · changes", "Твоё · меняется"),
         h3=("Your station is already a calling", "Твоё нынешнее место уже призвание"),
         q=("Who is in front of you this week?", "Кто перед тобой на этой неделе?"),
         body=("Paul tells the Corinthians to live the life God assigned them where they were called. Luther built on this: the parent, the farmer and the magistrate each have a calling, and its point is the neighbour. Gene Veith sums Luther up as “God is hidden in vocation. Christ is hidden in our neighbors.”",
               "Павел говорит коринфянам жить той жизнью, которую им определил Господь, там, где их застал призыв. Лютер построил на этом учение о призвании: у родителя, земледельца и судьи есть своё призвание, и его смысл в ближнем. Джин Вейт подытоживает Лютера так: «Бог скрыт в призвании. Христос скрыт в наших ближних»."),
         verse="1 Corinthians 7:17",
         dl=[(("The test", "Проверка"), ("For one ordinary task this week, ask: who is served by this?", "Возьми одно обычное дело этой недели и спроси: кому оно служит?")),
             (("Changes?", "Меняется?"), ("Yes, with jobs, homes and seasons. It is still a calling while it lasts.", "Да, вместе с работой, домом и сезоном жизни. Но пока оно длится, это призвание.")),
             (("Read more", "Подробнее"), ('<a href="#pr-neighbour">The neighbour map, below</a>', '<a href="#pr-neighbour">Карта ближних, ниже</a>'))]),
    dict(id="assignment", t=("Assignment", "Поручение"),
         s=("The next step, for this season", "Следующий шаг на этот сезон"),
         w=("This season · changes often", "Этот сезон · меняется часто"),
         h3=("The assignment is the next step, not the whole map", "Поручение означает следующий шаг, а не всю карту"),
         q=("What is the next obedient step?", "Какой следующий шаг послушания?"),
         body=("God prepared good works in advance for us to walk in. In Scripture these usually come one step at a time: Paul’s team was stopped twice before the vision of Macedonia. The Same Fire’s pattern is “gift, then step, then more.” Even Elijah, flat out under a broom bush, was fed, rested, and then given his next assignment.",
               "Бог заранее приготовил добрые дела, чтобы мы их исполняли. В Писании они обычно приходят по одному шагу: команду Павла дважды остановили, прежде чем было видение о Македонии. В «Том же огне» схема такая: «дар, потом шаг, потом больше». Даже Илию, лежавшего без сил под кустом, сначала накормили, дали отдохнуть и только потом дали следующее поручение."),
         verse="Ephesians 2:10",
         dl=[(("Scenes", "Сцены"), ("Acts 16:6-10; 1 Kings 19:5-16", "Деян 16:6-10; 3 Цар 19:5-16")),
             (("Changes?", "Меняется?"), ("Often. This is the layer most people mean by “my calling”, and the one least able to carry that weight alone.", "Часто. Именно этот слой люди обычно называют «моим призванием», и именно он хуже всех выдерживает этот вес в одиночку.")),
             (("Read more", "Подробнее"), ('<a href="/same-fire/">The Same Fire</a>', '<a href="/same-fire/ru/">Тот же огонь</a>'))]),
]


def section_layers() -> str:
    out = ['<section class="band" id="layers" style="--accent:var(--ultra)"><div class="wrap">']
    out.append(sec_head("01", ("Five layers", "Пять слоёв"),
                        ("A calling has layers. Most of the anxiety comes from asking one layer to do another’s job.",
                         "У призвания есть слои. Почти вся тревога оттого, что от одного слоя ждут работы другого."),
                        ("Given drew three rings: purpose, calling, gifts. Add Luther’s stations and the Same Fire’s assignments and you get five, from the One who calls down to this week. Tap a layer.",
                         "На сайте «Дано» было три кольца: цель, призвание, дары. Добавь «места» Лютера и «поручения» из «Того же огня», и получится пять слоёв: от Того, Кто зовёт, до этой недели. Нажми на слой.")))
    out.append('<div class="stack-wrap"><ol class="stack">')
    for i, L in enumerate(LAYERS, 1):
        out.append(f'<li><button type="button" data-layer="{L["id"]}" aria-pressed="false" aria-controls="layer-{L["id"]}">'
                   f'<span class="ln">0{i}</span><span class="lt">' + el("span", *L["t"]) + el("small", *L["s"])
                   + "</span>" + el("span", *L["w"], 'class="lw"') + "</button></li>")
    out.append("</ol>")
    for L in LAYERS:
        dl = "".join(el("dt", *k) + el("dd", *v) for k, v in L["dl"])
        out.append(f'<div class="stack-panel" id="layer-{L["id"]}" tabindex="-1">'
                   + el("h3", *L["h3"]) + el("p", *L["q"], 'class="q"') + el("p", *L["body"])
                   + verse(L["verse"]) + f"<dl>{dl}</dl></div>")
    out.append(el("p", "The top two layers are the same for everyone and already settled. Trouble starts when the bottom layer is asked to carry the weight of the top: when one job, one role or one “word” has to prove you matter.",
                  "Два верхних слоя одинаковы для всех и уже решены. Беда начинается, когда нижний слой заставляют нести вес верхнего: когда одна работа, одна роль или одно «слово» должны доказать, что ты что-то значишь.",
                  'class="stack-note"'))
    out.append("</div></div></section>")
    return "\n".join(out)


# ------------------------------------------------------------------------------------------
# 02 approaches
# ------------------------------------------------------------------------------------------
FAMS = {
    "seek": (("Scripture and wisdom", "Писание и мудрость"), "var(--ultra)"),
    "listen": (("Listening", "Слушание"), "var(--plum)"),
    "self": (("Self-knowledge", "Самопознание"), "var(--ochre)"),
    "work": (("Research", "Исследования"), "var(--vir)"),
}
FIELDS = [("core", ("The claim", "Утверждение")), ("how", ("How you’d use it", "Как применять")),
          ("good", ("Gets right", "В чём право")), ("thin", ("Goes thin", "Где слабеет")),
          ("src", ("Read more", "Подробнее"))]

APPROACHES = [
    dict(id="dot", fam="seek", g="reading", x=76, y=93,
         t=("The one right path", "Единственный верный путь"),
         who=("The “traditional view” of God’s will, as Garry Friesen named it (1980)", "«Традиционный взгляд» на волю Божью, как его назвал Гэрри Фризен (1980)"),
         core=("God has an individual plan for each choice (job, spouse, city), and your task is to discover it through Scripture, inner leading, circumstances and counsel.", "У Бога есть личный план для каждого выбора (работа, супруг, город), и твоя задача его отыскать через Писание, внутреннее водительство, обстоятельства и советы."),
         how=("Pray, look for signs, wait for peace, watch which doors open.", "Молиться, искать знаки, ждать мира, смотреть, какие двери открываются."),
         good=("Expects God to be involved in ordinary life, and takes his guidance seriously.", "Ожидает, что Бог участвует в обычной жизни, и серьёзно относится к Его водительству."),
         thin=("It can freeze people in fear of missing the one target, and it tends to turn peace and circumstances into oracles.", "Может парализовать страхом промахнуться мимо единственной цели и превращает мир на сердце и обстоятельства в оракулы."),
         src=('<a href="#wrong">Pitfall 02, below</a>', '<a href="#wrong">Ошибка 02, ниже</a>')),
    dict(id="wisdom", fam="seek", g="contested", x=53, y=20,
         t=("The way of wisdom", "Путь мудрости"),
         who=("Garry Friesen, <i>Decision Making and the Will of God</i>", "Гэрри Фризен, «Принятие решений и воля Божья»"),
         core=("God’s will has a sovereign part (hidden until it happens) and a moral part (revealed in Scripture). There is no third, individual blueprint to find. Where Scripture is silent you are “free and responsible to choose”, and God gives wisdom to choose well.", "У воли Божьей есть суверенная часть (скрыта, пока не исполнится) и нравственная (открыта в Писании). Третьего, личного чертежа, который надо найти, нет. Там, где Писание молчит, ты «свободен и ответственен выбирать», и Бог даёт мудрость выбрать хорошо."),
         how=("Obey what is commanded, gather facts and counsel, choose what is wise, trust God with the outcome.", "Исполнять заповеданное, собрать факты и советы, выбрать мудрое, доверить Богу исход."),
         good=("Ends paralysis. Dignifies ordinary judgment and counsel.", "Снимает паралич. Возвращает достоинство обычному здравому смыслу и совету."),
         thin=("Critics say it leaves little room for God speaking personally, which many Scriptures and lives describe.", "Критики говорят, что здесь мало места для личной речи Бога, а о ней говорят многие места Писания и многие жизни."),
         src=('<a href="#pr-columns">The three columns practice</a>', '<a href="#pr-columns">Практика «три колонки»</a>')),
    dict(id="vocation", fam="seek", g="reading", x=67, y=6,
         t=("Every station a calling", "Каждое место есть призвание"),
         who=("Martin Luther; Os Guinness, <i>The Call</i> (1998)", "Мартин Лютер; Ос Гиннесс, «Призвание» (1998)"),
         core=("The primary call is to God himself. Secondary callings are the roles you answer with: parent, worker, neighbour, citizen. Each exists to love and serve the neighbour.", "Первичный зов обращён к Самому Богу. Вторичные призвания являются ролями, которыми ты отвечаешь: родитель, работник, сосед, гражданин. Каждая существует, чтобы любить ближнего и служить ему."),
         how=("Ask where God has already placed you and who your work serves.", "Спрашивать, куда Бог уже тебя поставил и кому служит твой труд."),
         good=("Removes the split between sacred and secular work. The plumber’s calling is real.", "Убирает раскол между «духовной» и «мирской» работой. Призвание сантехника настоящее."),
         thin=("Says less about when to change course, and can be used to bless a status quo.", "Мало говорит о том, когда менять курс, и им можно оправдать что угодно, как оно есть."),
         src=('<a href="#pr-neighbour">The neighbour map</a>', '<a href="#pr-neighbour">Карта ближних</a>')),
    dict(id="willard", fam="listen", g="reading", x=84, y=66,
         t=("A conversation with a friend", "Разговор с другом"),
         who=("Dallas Willard, <i>Hearing God</i>, building on F. B. Meyer", "Даллас Уиллард, «Слышать Бога», вслед за Ф. Б. Мейером"),
         core=("We are “meant to live in an ongoing conversation with God.” Guidance is a by-product of that friendship. God’s voice has a quality (quiet weight), a spirit (peace, goodwill, sweet reasonableness) and a content (always consistent with Scripture).", "Мы созданы «жить в непрерывном разговоре с Богом». Водительство вырастает из этой дружбы как побочный плод. У Божьего голоса есть качество (тихий вес), дух (мир, доброжелательность, кроткая разумность) и содержание (всегда согласное с Писанием)."),
         how=("Learn his voice the way you learn a friend’s: by time together, then by checking. Meyer’s three lights (inner impression, Scripture, circumstances) should line up before you act.", "Узнавать Его голос, как голос друга: через время вместе и проверку. Три светильника Мейера (внутреннее впечатление, Писание, обстоятельства) должны совпасть, прежде чем действовать."),
         good=("Personal and humble. Expects conversation, not a code to crack.", "Личный и смиренный подход. Ждёт разговора, а не шифра, который надо взломать."),
         thin=("Learning takes years, and in the early stages your own thoughts are easy to mistake for his.", "Учиться приходится годами, а поначалу свои мысли легко принять за Его."),
         src=('<a href="#voice">Section 03</a>', '<a href="#voice">Раздел 03</a>')),
    dict(id="ignatian", fam="listen", g="reading", x=60, y=73,
         t=("Discernment of spirits", "Различение духов"),
         who=("Ignatius of Loyola, <i>Spiritual Exercises</i>", "Игнатий Лойола, «Духовные упражнения»"),
         core=("Notice consolation (movement toward God, faith, hope, love) and desolation (darkness, disturbance) over time. Never make a change in desolation. Ignatius names three “times” for a big choice: unmistakable clarity, clarity through consolation and desolation, or calm reasoning.", "Замечать утешение (движение к Богу, вере, надежде, любви) и опустошение (тьму, смятение) в течение времени. Никогда ничего не менять в опустошении. Игнатий называет три «времени» для большого выбора: несомненная ясность, ясность через утешение и опустошение, спокойное рассуждение."),
         how=("A daily Examen; for big choices, imagine advising a stranger or looking back from your deathbed.", "Ежедневный экзамен совести; для больших решений представить, что советуешь незнакомцу или оглядываешься с конца жизни."),
         good=("Takes feelings seriously without making them the boss. Tested over five centuries.", "Серьёзно относится к чувствам, не делая их начальником. Проверено пятью веками."),
         thin=("Needs patience and ideally a guide. Can slide into endless introspection.", "Требует терпения и в идеале наставника. Может скатиться в бесконечный самоанализ."),
         src=('<a href="#pr-examen">The Examen, below</a>', '<a href="#pr-examen">Экзамен, ниже</a>')),
    dict(id="clearness", fam="listen", g="reading", x=46, y=60,
         t=("A clearness committee", "Комитет ясности"),
         who=("Quakers since the 1660s; Parker Palmer", "Квакеры с 1660-х; Паркер Палмер"),
         core=("A person facing a decision invites four or five trusted people for two hours. They may only ask honest, open questions, ones whose answer they couldn’t predict. No advice, no fixing. Silence is welcome.", "Человек перед решением приглашает четыре-пять надёжных людей на два часа. Им можно только задавать честные открытые вопросы, ответ на которые они не могут предугадать. Никаких советов, никаких исправлений. Молчание приветствуется."),
         how=("Write a one-page statement of the question beforehand. Keep everything confidential afterwards.", "Заранее написать страницу о своём вопросе. После встречи всё остаётся в тайне."),
         good=("Community discernment without anyone taking control.", "Общинное различение без того, чтобы кто-то брал власть."),
         thin=("Only as good as the group’s restraint. Nobody can tell you what the Spirit said.", "Хорош ровно настолько, насколько сдержанна группа. Никто не может сказать тебе, что сказал Дух."),
         src=('<a href="#pr-clearness">How to run one</a>', '<a href="#pr-clearness">Как провести</a>')),
    dict(id="virkler", fam="listen", g="contested", x=92, y=82,
         t=("Two-way journaling", "Двусторонний дневник"),
         who=("Mark Virkler, <i>4 Keys to Hearing God’s Voice</i>", "Марк Вирклер, «Четыре ключа к тому, чтобы слышать голос Бога»"),
         core=("God’s voice often comes as spontaneous thoughts. Be still, look for vision, recognise the flow, and write it down.", "Голос Бога часто приходит как спонтанные мысли. Успокоиться, искать видения, узнавать этот поток и записывать."),
         how=("Write a question, wait, write what comes, then test it with Scripture and a mature friend.", "Записать вопрос, подождать, записать пришедшее, затем проверить Писанием и зрелым другом."),
         good=("Concrete and learnable. Widely practised in charismatic churches.", "Конкретно, этому можно научиться. Широко практикуется в харизматических церквях."),
         thin=("Writing impressions as God’s first-person speech risks putting words in his mouth; some critics call it divination. If you use it, write in the third person and test.", "Записывать впечатления от первого лица Бога значит рисковать вложить в Его уста свои слова; некоторые критики называют это гаданием. Если пользуешься, пиши от третьего лица и проверяй."),
         src=('<a href="#weigh">The weigher, section 03</a>', '<a href="#weigh">Весы, раздел 03</a>')),
    dict(id="buechner", fam="self", g="reading", x=36, y=34,
         t=("Gladness meets hunger", "Радость встречает голод"),
         who=("Frederick Buechner, <i>Wishful Thinking</i> (1973)", "Фредерик Бюкнер, «Желаемое» (1973)"),
         core=("“The place God calls you to is the place where your deep gladness and the world’s deep hunger meet.” Gladness without real service misses; service that leaves you bored and depressed probably misses too.", "«Место, куда зовёт тебя Бог, там, где встречаются твоя глубокая радость и глубокий голод мира». Радость без настоящего служения мимо; служение, от которого скучно и тяжело, вероятно, тоже мимо."),
         how=("Two columns: what leaves you glad, and needs that make you ache. Look for where they cross.", "Две колонки: что тебя радует и какие нужды болят. Ищи, где они пересекаются."),
         good=("Joins joy and need instead of setting them against each other.", "Соединяет радость и нужду, а не противопоставляет их."),
         thin=("Gladness can flatter. A compass, not a map.", "Радость может льстить. Это компас, а не карта."),
         src=('<a href="#pr-gladness">The two columns</a>', '<a href="#pr-gladness">Две колонки</a>')),
    dict(id="inventory", fam="self", g="contested", x=16, y=53,
         t=("Gift inventories", "Тесты на дары"),
         who=("Questionnaires used in many churches", "Опросники, которые используют многие церкви"),
         core=("Answer a set of questions and get a ranked list of your spiritual gifts, so you know where to serve.", "Ответить на вопросы и получить рейтинг своих духовных даров, чтобы знать, где служить."),
         how=("Take one as a conversation starter, then test it by serving.", "Пройти как повод для разговора, а потом проверить служением."),
         good=("Gives people words for what they notice in themselves.", "Даёт слова тому, что люди в себе замечают."),
         thin=("Little evidence they measure what they claim. Given notes the Spirit gives as he decides, so no test can predict 1 Corinthians 12.", "Мало данных, что они измеряют заявленное. «Дано» напоминает: Дух раздаёт, как Ему угодно, поэтому никакой тест не предскажет дары из 1 Кор 12."),
         src=('<a href="/given/">Given</a>', '<a href="/given/ru/">Дано</a>')),
    dict(id="rendered", fam="self", g="reading", x=22, y=47,
         t=("The layered stack", "Стек слоёв"),
         who=("Taylor Welch, as read on Rendered", "Тейлор Уэлч, как разобрано в «Проявлено»"),
         core=("A gift can only come out the way the layers above it allow: freedom, story, house, seed, and a first-instinct domain. Hunt the gift by what breaks your heart.", "Дар проявляется только так, как позволяют слои над ним: свобода, история, дом, семя и домен первого инстинкта. Ищи дар по тому, что разбивает тебе сердце."),
         how=("Ask how you use a gift (skill) and why (motive). Clean the motive in the moment.", "Спрашивать, как ты используешь дар (навык) и зачем (мотив). Очищать мотив в моменте."),
         good=("Holds motive, history and wiring together. Strong on the gift turned bound.", "Держит вместе мотив, историю и устройство. Сильно про связанный, искривлённый дар."),
         thin=("Some claims go past the evidence, such as bloodline curses written in DNA and personality “cemented” by eight.", "Часть утверждений идёт дальше данных, например проклятия рода в ДНК и личность, «застывшая» к восьми годам."),
         src=('<a href="/rendered/">Rendered</a>', '<a href="/rendered/">Проявлено</a>')),
    dict(id="tribes", fam="self", g="contested", x=28, y=41,
         t=("Twelve tribal patterns", "Двенадцать колен"),
         who=("Convergence Atlas and Twelve, from Taylor Welch’s teaching", "«Атлас схождения» и «Двенадцать», по учению Тейлора Уэлча"),
         core=("Jacob’s and Moses’ blessings read as twelve patterns, each with a calling and a pressure point where it bends: Judah’s authority, Issachar’s discernment, Gad’s protection.", "Благословения Иакова и Моисея прочитаны как двенадцать образов, у каждого призвание и точка давления, где он гнётся: власть Иуды, разумение Иссахара, защита Гада."),
         how=("Use the twelve as a mirror for strengths and the way each one bends under pressure.", "Использовать двенадцать как зеркало: сильные стороны и то, как каждая гнётся под давлением."),
         good=("Vivid, memorable language for gifts and shadows, rooted in Scripture’s own images.", "Яркий, запоминающийся язык для даров и теней, укоренённый в образах самого Писания."),
         thin=("The blessings are prophecies about peoples, not personality types, and the 27-item diagnostic is unvalidated.", "Благословения являются пророчествами о народах, а не типами личности, а диагностика из 27 вопросов не проверена."),
         src=('<a href="#tribes">Section 04</a>, <a href="/twelve/">Twelve</a>', '<a href="#tribes">Раздел 04</a>, <a href="/twelve/ru/">Двенадцать</a>')),
    dict(id="craft", fam="work", g="measured", x=10, y=12,
         t=("Calling as a way of working", "Призвание как способ работать"),
         who=("Wrzesniewski; Bunderson and Thompson; Dik and Duffy", "Вжесневски; Бандерсон и Томпсон; Дик и Даффи"),
         core=("Calling is partly an orientation you bring to work, and it can be built. People in the same role split between job, career and calling, and the benefit comes from living a calling, not just sensing one.", "Призвание отчасти зависит от отношения, с которым ты подходишь к работе, и это отношение можно выстроить. Люди на одной и той же должности делятся на «работу», «карьеру» и «призвание», а польза идёт от того, чтобы жить призванием, а не просто его ощущать."),
         how=("Job crafting: change one task, one relationship and how you describe the work’s purpose.", "Перекраивание работы: изменить одну задачу, одни отношения и то, как ты описываешь смысл работы."),
         good=("Measured, and it gives you levers you can pull this month.", "Измерено и даёт рычаги, которые можно повернуть уже в этом месяце."),
         thin=("Silent about God. A strong calling can also be used to justify underpay and overwork.", "Молчит о Боге. Сильным призванием можно оправдать недоплату и переработку."),
         src=('<a href="#research">Section 05</a>', '<a href="#research">Раздел 05</a>')),
    dict(id="develop", fam="work", g="measured", x=4, y=27,
         t=("Develop it, don’t find it", "Развивать, а не искать"),
         who=("O’Keefe, Dweck and Walton (2018)", "О’Киф, Двек и Уолтон (2018)"),
         core=("People who believe passions are found, not built, show less interest outside their current interests and drop new ones faster when they get hard.", "Люди, которые верят, что страсть находят, а не выращивают, меньше интересуются чем-то новым и быстрее бросают новое, когда становится трудно."),
         how=("Give one adjacent area thirty days of practice and notice when the difficulty dip hits.", "Дать одной соседней области тридцать дней практики и заметить, когда наступит провал трудности."),
         good=("Removes the myth of a hidden passion waiting to be discovered.", "Снимает миф о спрятанной страсти, которая ждёт, когда её найдут."),
         thin=("Lab studies with modest samples. One strand of a bigger picture.", "Лабораторные исследования на небольших выборках. Одна нить большой картины."),
         src=('<a href="#research">Section 05</a>', '<a href="#research">Раздел 05</a>')),
]


def section_approaches() -> str:
    out = ['<section class="band tint" id="approaches" style="--accent:var(--plum)"><div class="wrap">']
    out.append(sec_head("02", ("Approaches", "Подходы"),
                        ("Thirteen answers to “how would I know?”, side by side",
                         "Тринадцать ответов на вопрос «как мне узнать?», рядом"),
                        ("They don’t all disagree. Some differ on where the answer comes from, others on what kind of answer to expect. Filter by family, tap a number on the two lines, or pick any two to compare.",
                         "Они не все спорят друг с другом. Одни расходятся в том, откуда приходит ответ, другие в том, какого ответа ждать. Фильтруй по семействам, нажимай на номер на двух шкалах или выбери любые два для сравнения.")))
    # axes
    ax = [
        (("Inside you", "Внутри тебя"), ("Outside you", "Вне тебя"), "x",
         ("Where each approach looks first for the answer.", "Где каждый подход в первую очередь ищет ответ.")),
        (("A way of living", "Образ жизни"), ("A specific path", "Конкретный путь"), "y",
         ("What kind of answer it expects to find.", "Какой ответ он ожидает найти.")),
    ]
    out.append('<div class="axes" aria-label="Where the approaches sit" data-ru-aria-label="Где находятся подходы">')
    for left, right, key, cap in ax:
        pts = []
        for i, a in enumerate(APPROACHES, 1):
            name_en, name_ru = a["t"]
            pts.append(f'<button class="pt" type="button" data-fam="{a["fam"]}" data-for="ap-{a["id"]}" '
                       f'style="left:{a[key]}%;--c:{FAMS[a["fam"]][1]}" aria-label="{A(str(i) + ". " + name_en)}" '
                       f'data-ru-aria-label="{A(str(i) + ". " + name_ru)}">{i}</button>')
        out.append('<figure class="axis" style="margin:0"><div class="ends">' + el("span", *left) + el("span", *right)
                   + '</div><div class="bar">' + "".join(pts) + "</div>"
                   + el("figcaption", *cap, 'class="cap"') + "</figure>")
    out.append("</div>")
    # chips
    out.append('<ul class="fam-legend">')
    out.append('<li><button class="chip fam-chip" type="button" data-fam="all" aria-pressed="true">'
               + el("span", "All thirteen", "Все тринадцать") + "</button></li>")
    for k, ((en, ru), c) in FAMS.items():
        out.append(f'<li><button class="chip fam-chip" type="button" data-fam="{k}" aria-pressed="false" style="--c:{c}"><i></i>'
                   + el("span", en, ru) + "</button></li>")
    out.append("</ul>")
    out.append('<div class="legend">' + grade("measured") + el("span", "research", "исследования")
               + grade("reading") + el("span", "a theological reading", "богословское толкование")
               + grade("contested") + el("span", "disputed among Christians or scholars", "спорно среди христиан или учёных") + "</div>")
    out.append('<div class="ap-grid">')
    for i, a in enumerate(APPROACHES, 1):
        (fen, fru), c = FAMS[a["fam"]]
        rows = []
        for key, (len_, lru) in FIELDS[1:]:
            rows.append(el("dt", len_, lru) + el("dd", *a[key], f'data-f="{key}" data-label="{A(len_)}" data-ru-data-label="{A(lru)}"'))
        out.append(f'<article class="ap" id="ap-{a["id"]}" data-fam="{a["fam"]}" style="--c:{c}">'
                   + el("div", f"{i:02d} · {fen}", f"{i:02d} · {fru}", 'class="fam"')
                   + el("h3", *a["t"]) + el("p", *a["who"], 'class="who"')
                   + el("p", *a["core"], f'class="core" data-f="core" data-label="The claim" data-ru-data-label="Утверждение"')
                   + "<details>" + el("summary", "How to use it, strengths, limits", "Как применять, сильные и слабые стороны")
                   + "<dl>" + "".join(rows) + "</dl></details>"
                   + '<div class="meta">' + grade(a["g"])
                   + el("button", "Compare", "Сравнить", 'class="pick" type="button" aria-pressed="false"')
                   + "</div></article>")
    out.append("</div>")
    out.append(el("p", "Pick “Compare” on any two cards to see them side by side here.",
                  "Нажми «Сравнить» на любых двух карточках, и они появятся здесь рядом.", 'class="cmp-hint" id="cmpHint"'))
    out.append('<div class="compare" id="compare" hidden aria-live="polite"><div class="cmp-head">'
               + el("b", "Side by side", "Рядом")
               + el("button", "Clear", "Очистить", 'class="btn" type="button" id="cmpClear"')
               + '</div><div style="overflow-x:auto"><table class="cmp-table" id="cmpTable"></table></div></div>')
    out.append("</div></section>")
    return "\n".join(out)


# ------------------------------------------------------------------------------------------
# 03 voice
# ------------------------------------------------------------------------------------------
ICONS = {
    "book": '<path d="M4 5.5C4 4.7 4.7 4 5.5 4H11v16H5.5A1.5 1.5 0 0 1 4 18.5zM20 5.5c0-.8-.7-1.5-1.5-1.5H13v16h5.5c.8 0 1.5-.7 1.5-1.5z"/>',
    "whisper": '<path d="M4 12h3M9 8v8M13 5v14M17 9v6M21 12h-1"/>',
    "peace": '<path d="M12 3v18M4 9h16M7 9l-3 7h6zM17 9l-3 7h6z"/>',
    "people": '<circle cx="8" cy="8" r="3"/><circle cx="16" cy="8" r="3"/><path d="M2 20c0-3.3 2.7-6 6-6s6 2.7 6 6M14 14.3c.6-.2 1.3-.3 2-.3 3.3 0 6 2.7 6 6"/>',
    "door": '<path d="M5 21V4h10v17M15 6l4 1v13l-4 1M12 13h.01"/>',
    "moon": '<path d="M20 14.5A8 8 0 1 1 9.5 4a6.5 6.5 0 0 0 10.5 10.5z"/>',
    "check": '<path d="M12 3l7 3v6c0 4.5-3 7.7-7 9-4-1.3-7-4.5-7-9V6z"/><path d="M9 12l2 2 4-4"/>',
    "question": '<circle cx="12" cy="12" r="9"/><path d="M9.5 9.5a2.5 2.5 0 1 1 3.5 2.3c-.6.3-1 .9-1 1.6V14M12 17h.01"/>',
}


def icon(k: str) -> str:
    return ('<svg class="ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" '
            f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICONS[k]}</svg>')


CHANNELS = [
    ("book", ("Scripture", "Писание"),
     ("The main way he speaks, and the test for every other way. Read as letters from a person, not a rulebook.", "Главный способ Его речи и мерило для всех остальных. Читать как письма от Личности, а не как свод правил."),
     ('<span class="ref">2 Timothy 3:16</span> · <span class="ref">Luke 24:32</span>', '<span class="ref">2 Тим 3:16</span> · <span class="ref">Лк 24:32</span>')),
    ("whisper", ("A quiet inner nudge", "Тихий внутренний толчок"),
     ("A thought you didn’t produce, a verse that suddenly lands, a name that comes to mind. Elijah heard what Hebrew calls “a sound of thin silence.”", "Мысль, которую ты не производил, стих, который вдруг попадает в сердце, имя, пришедшее на ум. Илия услышал то, что по-еврейски звучит как «звук тонкой тишины»."),
     ('<span class="ref">1 Kings 19:12</span> · <span class="ref">Romans 8:16</span>', '<span class="ref">3 Цар 19:12</span> · <span class="ref">Рим 8:16</span>')),
    ("peace", ("Peace", "Мир"),
     ("One witness among several, not a yes-or-no oracle. Colossians 3:15 is written to a body, so peace a community shares weighs more than peace only you feel.", "Один свидетель среди нескольких, а не оракул «да или нет». Кол 3:15 обращено к телу, поэтому мир, разделённый общиной, весит больше, чем мир, который чувствуешь только ты."),
     ('<span class="ref">Colossians 3:15</span> · <span class="ref">Philippians 4:7</span>', '<span class="ref">Кол 3:15</span> · <span class="ref">Флп 4:7</span>')),
    ("people", ("Other believers", "Другие верующие"),
     ("“It seemed good to the Holy Spirit and to us.” Others confirm and weigh; they don’t replace your own hearing.", "«Святому Духу и нам было угодно». Другие подтверждают и взвешивают, но не заменяют твоего собственного слышания."),
     ('<span class="ref">Acts 15:28</span> · <span class="ref">1 Corinthians 14:29</span>', '<span class="ref">Деян 15:28</span> · <span class="ref">1 Кор 14:29</span>')),
    ("door", ("Doors and circumstances", "Двери и обстоятельства"),
     ("Part of the conversation, rarely the whole of it. Paul’s team met two closed doors before Macedonia, and read them together.", "Часть разговора, но редко весь разговор. Команда Павла встретила две закрытые двери до Македонии и истолковала их вместе."),
     ('<span class="ref">Acts 16:6-10</span>', '<span class="ref">Деян 16:6-10</span>')),
    ("moon", ("Dreams and visions", "Сны и видения"),
     ("Promised to sons, daughters, young and old. Treated in Scripture as real and always in need of interpretation and testing.", "Обещаны сыновьям, дочерям, молодым и старым. В Писании они настоящие, но всегда требуют толкования и проверки."),
     ('<span class="ref">Acts 2:17</span> · <span class="ref">Acts 16:9</span>', '<span class="ref">Деян 2:17</span> · <span class="ref">Деян 16:9</span>')),
    ("check", ("Conscience", "Совесть"),
     ("The small check before the message you’d regret. Paul’s conscience “confirms it through the Holy Spirit.” It can be trained, and it can be wounded.", "Маленький стоп перед сообщением, о котором пожалеешь. Совесть Павла «свидетельствует в Духе Святом». Её можно воспитать, и её можно ранить."),
     ('<span class="ref">Romans 9:1</span> · <span class="ref">1 Timothy 1:5</span>', '<span class="ref">Рим 9:1</span> · <span class="ref">1 Тим 1:5</span>')),
    ("question", ("Questions", "Вопросы"),
     ("God often speaks by asking. “Where are you?” “What are you doing here, Elijah?” A question you can’t shake may be the word.", "Бог часто говорит вопросами. «Где ты?» «Что ты здесь делаешь, Илия?» Вопрос, от которого не отвязаться, сам может быть словом."),
     ('<span class="ref">Genesis 3:9</span> · <span class="ref">1 Kings 19:9</span>', '<span class="ref">Быт 3:9</span> · <span class="ref">3 Цар 19:9</span>')),
]

TESTS = [
    (("Scripture", "Писание"), ("Does it agree with what Scripture plainly says? God does not contradict what he has already said.", "Согласно ли это с ясным словом Писания? Бог не противоречит тому, что уже сказал."), "1 John 4:1 · Acts 17:11", "1 Ин 4:1 · Деян 17:11"),
    (("His character", "Его характер"), ("Does it sound like Jesus? His tone, not only his words: kind, clear, never crushing.", "Похоже ли это на Иисуса? Не только слова, но тон: добрый, ясный, никогда не раздавливающий."), "1 John 4:2", "1 Ин 4:2"),
    (("Fruit", "Плод"), ("Would acting on it grow love, joy, peace and humility, or fear, pride and isolation?", "Если поступить так, вырастут любовь, радость, мир и смирение или страх, гордость и одиночество?"), "Galatians 5:22-23", "Гал 5:22-23"),
    (("Counsel", "Совет"), ("Have you told someone who loves you and is free to disagree? What did they say?", "Ты рассказал тому, кто тебя любит и свободен не согласиться? Что он сказал?"), "Proverbs 15:22", "Притч 15:22"),
    (("Time", "Время"), ("Has it survived a week and a few nights’ sleep? A real witness doesn’t evaporate when you slow down.", "Пережило ли это неделю и несколько ночей сна? Настоящее свидетельство не испаряется, когда ты замедляешься."), "1 Thessalonians 5:21", "1 Фес 5:21"),
    (("Doors", "Двери"), ("Do ordinary means and circumstances line up without you forcing them?", "Совпадают ли обычные средства и обстоятельства, без того чтобы ты их продавливал?"), "Acts 16:6-10", "Деян 16:6-10"),
    (("Motive", "Мотив"), ("Would you be just as willing to hear the opposite? Does it flatter you, or does it correct you first?", "Был бы ты так же готов услышать противоположное? Это тебе льстит или сначала исправляет?"), "Jeremiah 17:9", "Иер 17:9"),
]

READS = [
    ("wait", ("Keep going", "Продолжай"), ("Answer at least four of the seven. You can leave one as “not sure”.", "Ответь хотя бы на четыре из семи. Можно оставить «не уверен».")),
    ("stop", ("Don’t act on this", "Не действуй на основании этого"),
     ("It fails Scripture or God’s character, or more than one test. Whatever this is, it isn’t asking you to act. Bring it to someone you trust and let it go if it keeps failing.", "Оно не проходит проверку Писанием или Божьим характером либо больше одной проверки. Что бы это ни было, оно не зовёт тебя действовать. Принеси это тому, кому доверяешь, и отпусти, если оно и дальше не проходит.")),
    ("slow", ("Slow down", "Замедлись"),
     ("One test came back no. Find out why before you move. Often the missing piece is counsel or time.", "Одна проверка дала «нет». Выясни почему, прежде чем двигаться. Часто не хватает совета или времени.")),
    ("hold", ("Hold it loosely and keep testing", "Держи это легко и продолжай проверять"),
     ("Nothing fails, but too much is still unclear. Take a small, reversible step if one exists, and look again in a week.", "Ничего не провалено, но многое ещё неясно. Если есть маленький обратимый шаг, сделай его и посмотри снова через неделю.")),
    ("walk", ("Take the next small step", "Сделай следующий маленький шаг"),
     ("It passes most tests and it has survived time. Take one obedient step and watch the fruit. You still don’t need to say “God told me.”", "Оно проходит большинство проверок и выдержало время. Сделай один шаг послушания и смотри на плод. Говорить «Бог мне сказал» всё равно не обязательно.")),
]


def section_voice() -> str:
    out = ['<section class="band" id="voice" style="--accent:var(--plum)"><div class="wrap">']
    out.append(sec_head("03", ("His voice", "Его голос"),
                        ("How God speaks, how hearing is learned, and how to weigh what you heard",
                         "Как говорит Бог, как учатся слышать и как взвесить услышанное"),
                        ("Firsthand, Spirit·Soul·Body, The Word and A Word in Season each covered part of this. Here it is whole: eight channels, why hearing is learned, where it lands in you, and a tool for one impression you’re carrying right now.",
                         "«Из первых уст», «Дух·душа·тело», «Слово» и «Слово вовремя» охватывали каждый свою часть. Здесь всё вместе: восемь каналов, почему слышанию учатся, где оно отзывается в тебе, и инструмент для одного впечатления, которое ты носишь прямо сейчас.")))
    out.append('<div class="split"><div class="main prose">')
    out.append(el("p", "Most people who say “God never speaks to me” are expecting thunder. Elijah found God was not in the wind, the earthquake or the fire, but in a whisper. Jesus frames hearing as belonging, not technique: his sheep know his voice because they live near him. And friends, unlike servants, are told what he is doing.",
                  "Большинство тех, кто говорит «Бог никогда со мной не говорит», ждут грома. Илия обнаружил, что Бог не в ветре, не в землетрясении и не в огне, а в тихом веянии. Иисус описывает слышание как принадлежность, а не технику: Его овцы знают Его голос, потому что живут рядом с Ним. А друзьям, в отличие от слуг, Он говорит, что делает."))
    out.append(verse("John 15:15"))
    out.append("</div></div>")
    out.append(sub_h(("Eight channels", "Восемь каналов"), ("How he speaks", "Как Он говорит")))
    out.append('<div class="ch-grid">')
    for ic, h, p, eg in CHANNELS:
        out.append('<article class="ch">' + icon(ic) + el("h3", *h) + el("p", *p) + el("p", *eg, 'class="eg"') + "</article>")
    out.append("</div>")
    out.append(el("p", "<b>Where we land on peace.</b> Firsthand and Spirit·Soul·Body treat peace as the umpire; The Word says “peace is not permission.” Both are right about something. The word in Colossians 3:15 does mean umpire, and it is spoken to “members of one body”, so here peace counts as one witness, strongest when others share it.",
                  "<b>Что мы думаем о мире.</b> «Из первых уст» и «Дух·душа·тело» называют мир судьёй; «Слово» говорит, что «мир не равен разрешению». Обе стороны в чём-то правы. Слово в Кол 3:15 действительно значит «судья», но сказано оно «членам одного тела», поэтому здесь мир считается одним свидетелем, и он сильнее всего, когда его разделяют другие.",
                  'class="caveat" style="border-left-color:var(--plum)"'))
    # learned
    out.append(sub_h(("Hearing is learned", "Слышанию учатся"), ("Nobody starts out able to tell", "Никто не умеет различать с самого начала")))
    out.append('<div class="learnt">')
    learnt = [
        ("var(--ultra)", grade("text"), ("Samuel needed Eli", "Самуилу был нужен Илий"),
         ("Samuel “did not yet know the Lord” and mistook God’s voice for Eli’s three times. The older man recognised what was happening and taught him to answer: “Speak, for your servant is listening.” Recognising the voice is learned, usually with help.",
          "Самуил «ещё не знал Господа» и трижды принял голос Бога за голос Илия. Старший понял, что происходит, и научил его ответить: «Говори, ибо слушает раб Твой». Узнавать голос учатся, обычно с чьей-то помощью."),
         ('<span class="ref">1 Samuel 3:7-10</span>', '<span class="ref">1 Цар 3:7-10</span>')),
        ("var(--vir)", grade("measured"), ("Practice changes what you notice", "Практика меняет то, что ты замечаешь"),
         ("Anthropologist Tanya Luhrmann found that evangelicals learn, through imaginative prayer, to recognise some thoughts as God’s, “like their mom’s voice on the phone.” In a randomized trial, prayer practice made inner imagery more vivid. The research cannot say whether the voice is God; she says plainly it doesn’t try.",
          "Антрополог Таня Лурман обнаружила, что евангельские христиане через молитву воображения учатся узнавать некоторые мысли как Божьи, «как голос мамы по телефону». В рандомизированном исследовании молитвенная практика сделала внутренние образы ярче. Наука не может сказать, Бог ли это говорит, и Лурман прямо говорит, что и не пытается."),
         ("<i>When God Talks Back</i> (2012); Luhrmann and Morgain, <i>Ethos</i> (2012)", "«Когда Бог отвечает» (2012); Лурман и Моргейн, <i>Ethos</i> (2012)")),
        ("var(--plum)", grade("reading"), ("Quality, spirit, content", "Качество, дух, содержание"),
         ("Dallas Willard’s three marks: God’s voice carries quiet weight rather than nagging pressure; it comes in a spirit of peace and goodwill; and its content always fits Scripture. F. B. Meyer’s three lights, inner impression, Scripture and circumstances, should line up before you act.",
          "Три признака по Далласу Уилларду: Божий голос несёт тихий вес, а не назойливое давление; он приходит в духе мира и доброжелательности; его содержание всегда согласно с Писанием. Три светильника Ф. Б. Мейера, внутреннее впечатление, Писание и обстоятельства, должны совпасть, прежде чем действовать."),
         ("Willard, <i>Hearing God</i>; Meyer, <i>The Secret of Guidance</i>", "Уиллард, «Слышать Бога»; Мейер, «Тайна водительства»")),
    ]
    for c, g, h, p, s in learnt:
        out.append(f'<article style="--c:{c}">' + g + el("h4", *h) + el("p", *p) + el("p", *s, 'class="eg" style="font-family:var(--sans);font-size:13px;color:var(--ink-3)"') + "</article>")
    out.append("</div>")
    # spirit soul body
    out.append(sub_h(("Spirit, soul, body", "Дух, душа, тело"), ("Where it lands in you, and what drowns it out", "Где это отзывается в тебе и что это заглушает")))
    ssb = [
        ("var(--ultra)", ("Spirit", "Дух"), ("Hears", "Слышит"),
         ("Conscience, intuition, communion. The quiet room with a window. It rarely shouts, never panics, and doesn’t need you to decide this second.", "Совесть, интуиция, общение. Тихая комната с окном. Он редко кричит, никогда не паникует и не требует решения в эту секунду.")),
        ("var(--verm)", ("Soul", "Душа"), ("Interprets, and can counterfeit", "Толкует и может подделывать"),
         ("Mind, will, emotions. Certainty is a feeling, and feelings live here, so strong conviction and strong emotion look the same in the moment.", "Ум, воля, эмоции. Уверенность сама является чувством, а чувства живут здесь, поэтому в моменте сильное убеждение и сильная эмоция выглядят одинаково.")),
        ("var(--ochre)", ("Body", "Тело"), ("Makes the noise", "Создаёт шум"),
         ("Sleep debt and stress feel a lot like distance from God. Sometimes the most spiritual thing available to you is going to bed.", "Недосып и стресс очень похожи на отдалённость от Бога. Иногда самое духовное, что тебе доступно, это лечь спать.")),
    ]
    out.append('<div class="ssb">')
    for c, h, r, p in ssb:
        out.append(f'<div style="--c:{c}">' + el("span", *r, 'class="role"') + el("h4", *h) + el("p", *p) + "</div>")
    out.append("</div>")
    vs = [
        (("Loud and urgent: now or never", "Громко и срочно: сейчас или никогда"), ("Quiet and patient: survives a night’s sleep", "Тихо и терпеливо: переживает ночь сна")),
        (("Rises with a crowd, fades alone", "Растёт в толпе, гаснет наедине"), ("Steady whether or not anyone agrees", "Устойчиво, согласен кто-то или нет")),
        (("Feels wonderful, leaves you drained", "Чудесно на вкус, потом опустошает"), ("May cost you something, leaves you settled", "Может чего-то стоить, но оставляет покой")),
        (("Flatters you: you’re the hero", "Льстит: ты герой истории"), ("Often corrects you first", "Часто сначала исправляет тебя")),
        (("Can’t stand being tested", "Не выносит проверки"), ("Welcomes the test", "Рад проверке")),
    ]
    out.append('<div class="vs" role="table" aria-label="Soul excitement or Spirit witness" data-ru-aria-label="Возбуждение души или свидетельство Духа">'
               '<div class="vs-row vs-head" role="row">' + el("span", "Soul excitement", "Возбуждение души", 'role="columnheader"')
               + el("span", "Spirit witness", "Свидетельство Духа", 'role="columnheader"') + "</div>")
    for a, b in vs:
        out.append('<div class="vs-row" role="row">' + el("span", *a, 'role="cell"') + el("span", *b, 'role="cell"') + "</div>")
    out.append("</div>")
    out.append(el("p", "From Spirit·Soul·Body, whose cheapest test still stands: wait a week and tell one wise person.",
                  "Из «Дух·душа·тело», где самая дешёвая проверка по-прежнему в силе: подожди неделю и расскажи одному мудрому человеку.",
                  'class="cmp-hint"'))
    # weigher
    out.append(sub_h(("A tool", "Инструмент"), ("Weigh one thing you think you heard", "Взвесь одно, что ты, кажется, услышал"), "weigh"))
    out.append('<div class="weigh"><div class="weigh-form">')
    out.append(el("label", "What do you sense? Write it in the third person: “I sensed that…”, not as God’s own words.",
                  "Что ты ощущаешь? Запиши от третьего лица: «Мне показалось, что…», а не как слова Самого Бога.", 'class="lbl" for="weighNote"'))
    out.append('<textarea id="weighNote" rows="3" placeholder="I sensed that…" data-ru-placeholder="Мне показалось, что…"></textarea>')
    for i, (h, tx, ref, rref) in enumerate(TESTS, 1):
        out.append('<div class="test" role="group" aria-labelledby="tq' + str(i) + '"><div class="tq">'
                   + f'<span class="tn">0{i}</span>' + el("h4", *h, f'id="tq{i}"') + "</div>"
                   + el("p", tx[0] + f' <span class="ref">{ref}</span>', tx[1] + f' <span class="ref">{rref}</span>', 'class="tx"')
                   + '<div class="seg">'
                   + el("button", "Yes", "Да", 'type="button" data-v="2" aria-pressed="false"')
                   + el("button", "Not sure", "Не уверен", 'type="button" data-v="1" aria-pressed="false"')
                   + el("button", "No", "Нет", 'type="button" data-v="0" aria-pressed="false"')
                   + "</div></div>")
    out.append("</div>")
    out.append('<div class="weigh-out"><div class="verdict" aria-live="polite">'
               + '<span class="k">' + el("span", "Reading", "Итог") + ' · <span id="weighCount">0 / 7</span></span>'
               + '<div class="bars" aria-hidden="true">' + "<i></i>" * 7 + "</div>")
    for key, h, p in READS:
        out.append(f'<div data-read="{key}"' + ("" if key == "wait" else " hidden") + ">" + el("h3", *h) + el("p", *p) + "</div>")
    out.append(el("p", "This never tells you God said something. It helps you notice whether an impression passes the tests the church has always used. Saved only in this browser.",
                  "Этот инструмент никогда не скажет, что Бог что-то сказал. Он помогает заметить, проходит ли впечатление проверки, которыми церковь пользовалась всегда. Хранится только в этом браузере.",
                  'class="fine"'))
    out.append(el("button", "Clear", "Очистить", 'class="btn" type="button" id="weighClear" style="margin-top:12px;color:#efece4;border-color:rgba(239,236,228,.5)"'))
    out.append("</div></div></div>")
    out.append("</div></section>")
    return "\n".join(out)


# ------------------------------------------------------------------------------------------
# 04 gifts, wiring, tribes, bloodlines
# ------------------------------------------------------------------------------------------
GIFT_LISTS = [
    (("Romans 12:6-8", "Рим 12:6-8"), ("Grace given to each, used in proportion to faith", "Благодать, данная каждому, по мере веры"),
     [("Prophesying", "Пророчество"), ("Serving", "Служение"), ("Teaching", "Учительство"), ("Encouraging", "Ободрение"),
      ("Giving", "Даяние"), ("Leading", "Руководство"), ("Mercy", "Милосердие")]),
    (("1 Corinthians 12:8-10, 28", "1 Кор 12:8-10, 28"), ("Given by the Spirit “just as he determines”", "Даны Духом, «как Ему угодно»"),
     [("Wisdom", "Мудрость"), ("Knowledge", "Знание"), ("Faith", "Вера"), ("Healing", "Исцеление"), ("Miracles", "Чудеса"),
      ("Prophecy", "Пророчество"), ("Distinguishing spirits", "Различение духов"), ("Tongues", "Языки"),
      ("Interpretation", "Истолкование"), ("Helping", "Помощь"), ("Guidance", "Управление")]),
    (("Ephesians 4:11", "Еф 4:11"), ("People given to equip the church", "Люди, данные, чтобы подготовить церковь"),
     [("Apostles", "Апостолы"), ("Prophets", "Пророки"), ("Evangelists", "Благовестники"), ("Pastors", "Пастыри"), ("Teachers", "Учители")]),
    (("1 Peter 4:10-11", "1 Пет 4:10-11"), ("Two broad kinds, both for serving others", "Два широких вида, оба для служения другим"),
     [("Speaking", "Слово"), ("Serving", "Служение")]),
]

RENDERED = [
    ("var(--verm)", ("Freedom", "Свобода"), ("Is the gift used, or is it used to feel safe, special or chosen?", "Дар используется или им пользуются, чтобы чувствовать себя в безопасности, особенным, избранным?")),
    ("var(--plum)", ("Story", "История"), ("The running account told by others and yourself (Hebrew <i>toledot</i>).", "Текущий рассказ о тебе, твой и чужой (еврейское <i>толедот</i>).")),
    ("var(--ultra)", ("House", "Дом"), ("Nurture. Early experience unlocks or mutes what you were given.", "Воспитание. Ранний опыт открывает или приглушает данное тебе.")),
    ("var(--ochre)", ("Seed", "Семя"), ("Nature and temperament. Welch adds bloodline here; see the checks below.", "Природа и темперамент. Уэлч добавляет сюда род; см. проверку ниже.")),
    ("var(--vir)", ("Domain", "Домен"), ("Your first move: strategic, executing, relating or influencing (the same four as Gallup’s).", "Твой первый ход: стратегия, исполнение, отношения или влияние (те же четыре, что у Gallup).")),
    ("#121b6b", ("Gift", "Дар"), ("Welch’s ten, of which he profiles a top three. The order moves with the season.", "Десять даров по Уэлчу, из них он смотрит три ведущих. Их порядок меняется с сезоном.")),
]

TRIBES = [
    ("asher", "Asher", "Асир", ("The Host", "Хозяин"), "var(--ochre)",
     ("Worship that becomes hospitality", "Поклонение, которое становится гостеприимством"),
     ("People-pleasing, numbing, carrying everyone’s mood.", "Угождение людям, заглушение чувств, ответственность за настроение всех."),
     ("Don’t fix their mood. Let someone stay disappointed with you.", "Не чини чужое настроение. Позволь кому-то остаться тобой недовольным."),
     "Genesis 49:20 · Deuteronomy 33:24-25", "Быт 49:20 · Втор 33:24-25"),
    ("gad", "Gad", "Гад", ("The Raider", "Воин"), "var(--verm)",
     ("Protection that knows how to rest", "Защита, которая умеет отдыхать"),
     ("Workaholism and control, often right after a victory.", "Трудоголизм и контроль, часто сразу после победы."),
     ("Delegate something that might fail, and take a Sabbath while it does.", "Поручи что-то, что может не получиться, и отдыхай в субботу, пока оно идёт."),
     "Genesis 49:19 · 1 Kings 19:4-18", "Быт 49:19 · 3 Цар 19:4-18"),
    ("reuben", "Reuben", "Рувим", ("The Firstborn", "Первенец"), "var(--plum)",
     ("Pioneering energy under stewardship", "Энергия первопроходца под управлением"),
     ("Impulse and self-sabotage at maximum strain and minimum accountability.", "Импульсивность и самосаботаж при максимальном напряжении и минимальной подотчётности."),
     ("Call your accountability person. Endure the ordinary middle.", "Позвони тому, перед кем ты подотчётен. Вытерпи обычную середину пути."),
     "Genesis 49:3-4 · 1 Corinthians 9:24-27", "Быт 49:3-4 · 1 Кор 9:24-27"),
    ("naphtali", "Naphtali", "Неффалим", ("The Deer", "Лань"), "var(--vir)",
     ("Liberation that learns to stay", "Свобода, которая учится оставаться"),
     ("Escape and isolation; accountability feels like a cage.", "Бегство и изоляция; подотчётность кажется клеткой."),
     ("Don’t pack, quit or send the exit text. Stay until the cage becomes a door.", "Не собирай вещи, не увольняйся, не отправляй прощальное сообщение. Останься, пока клетка не станет дверью."),
     "Genesis 49:21 · Mark 5:15-20", "Быт 49:21 · Мк 5:15-20"),
    ("judah", "Judah", "Иуда", ("The Lion", "Лев"), "var(--ultra)",
     ("Authority that spends itself for others", "Власть, которая тратит себя ради других"),
     ("Pride and performance in the idle season after a win.", "Гордость и показуха в праздное время после победы."),
     ("Deflect credit publicly. Keep a Nathan close enough to tell you the truth.", "Публично отдавай заслуги другим. Держи рядом Нафана, который скажет правду."),
     "Genesis 49:8-12 · Luke 22:25-27", "Быт 49:8-12 · Лк 22:25-27"),
    ("joseph", "Joseph", "Иосиф", ("The Bull", "Телец"), "var(--vir)",
     ("Fruitful systems with an open heart", "Плодоносные системы с открытым сердцем"),
     ("Isolation and unforgiveness; closeness triggers the vault door.", "Изоляция и непрощение; близость захлопывает дверь сейфа."),
     ("Say “I’m feeling defensive right now.” Lower the ledger while you can settle it.", "Скажи: «Сейчас я защищаюсь». Закрой счёт, пока ещё можешь его погасить."),
     "Genesis 49:22-26 · Genesis 50:20-21", "Быт 49:22-26 · Быт 50:20-21"),
    ("benjamin", "Benjamin", "Вениамин", ("The Wolf", "Волк"), "var(--verm)",
     ("Intensity placed under commission", "Сила, поставленная под поручение"),
     ("Anger and suspicion; an ally’s slight reads as treason.", "Гнев и подозрительность; промах союзника кажется изменой."),
     ("Ask: is this an enemy, or an ally who made a mistake? Call a 24-hour ceasefire.", "Спроси: это враг или союзник, который ошибся? Объяви перемирие на сутки."),
     "Genesis 49:27 · Acts 9:1-22", "Быт 49:27 · Деян 9:1-22"),
    ("simeon", "Simeon", "Симеон", ("The Blade", "Клинок"), "var(--plum)",
     ("Zeal governed by mercy", "Ревность, управляемая милостью"),
     ("A real offence met with a response far bigger than it.", "Настоящая обида, на которую отвечают несоразмерно."),
     ("Don’t publish the critique. Pray for the person’s restoration.", "Не публикуй критику. Молись о восстановлении этого человека."),
     "Genesis 49:5-7 · James 1:19-20", "Быт 49:5-7 · Иак 1:19-20"),
    ("zebulun", "Zebulun", "Завулон", ("The Merchant", "Купец"), "var(--ochre)",
     ("Multiplication with open hands", "Умножение с открытыми руками"),
     ("Scarcity and hoarding when a number dips.", "Страх нехватки и накопительство, когда цифры падают."),
     ("Give something away at the exact moment fear says to hoard.", "Отдай что-то именно в тот момент, когда страх велит копить."),
     "Genesis 49:13 · 2 Corinthians 9:6-11", "Быт 49:13 · 2 Кор 9:6-11"),
    ("levi", "Levi", "Левий", ("The Priest", "Священник"), "var(--ultra)",
     ("Truth joined to presence", "Истина, соединённая с присутствием"),
     ("Legalism and judgment; the correction reflex fires first.", "Законничество и осуждение; рефлекс исправлять срабатывает первым."),
     ("Ask a sincere question about the person’s heart before saying anything about their wording.", "Задай искренний вопрос о сердце человека, прежде чем говорить о его формулировках."),
     "Deuteronomy 33:8-11 · Matthew 23:23-28", "Втор 33:8-11 · Мф 23:23-28"),
    ("issachar", "Issachar", "Иссахар", ("The Sage", "Мудрец"), "var(--vir)",
     ("Wisdom that lands in action", "Мудрость, которая превращается в действие"),
     ("Overthinking and passivity at the point of decision.", "Чрезмерное обдумывание и пассивность в момент решения."),
     ("Take one reversible action now. Move at seventy percent information.", "Сделай одно обратимое действие сейчас. Двигайся, имея семьдесят процентов информации."),
     "1 Chronicles 12:32 · James 1:5-6", "1 Пар 12:32 · Иак 1:5-6"),
    ("dan", "Dan", "Дан", ("The Judge", "Судья"), "var(--verm)",
     ("Judgment that repairs what it names", "Суд, который исправляет то, что называет"),
     ("Cynicism and division; accurate critique makes contempt feel righteous.", "Цинизм и разделение; точная критика делает презрение праведным на вид."),
     ("Name one good thing first. Match every critique with something you’ll build.", "Сначала назови одно хорошее. На каждую критику предложи, что ты построишь."),
     "Genesis 49:16-18 · 2 Samuel 12:1-13", "Быт 49:16-18 · 2 Цар 12:1-13"),
]


def section_gifts() -> str:
    out = ['<section class="band tint" id="gifts" style="--accent:var(--ochre)"><div class="wrap">']
    out.append(sec_head("04", ("Gifts and wiring", "Дары и устройство"),
                        ("Gifts, wiring and bloodlines: what’s given, what’s shaped, and what’s only claimed",
                         "Дары, устройство и род: что дано, что сформировано, а что лишь утверждается"),
                        ("Three earlier projects looked at this from different heights. Given read the gift lists from the texts up. Rendered stacked the layers above a gift. The atlases mapped twelve tribal patterns. Here they sit together, each marked for how much weight it can bear.",
                         "Три прежних проекта смотрели на это с разной высоты. «Дано» читало списки даров от самих текстов. «Проявлено» сложило слои над даром. Атласы описали двенадцать образов колен. Здесь они стоят рядом, и у каждого отмечено, какой вес он выдерживает.")))
    out.append(sub_h(("Scripture says", "Говорит Писание"), ("The four gift lists", "Четыре списка даров")))
    out.append('<div class="gl">')
    for (ref, rref), (fr, frr), items in GIFT_LISTS:
        lis = "".join(el("li", a, b) for a, b in items)
        out.append("<article>" + el("h4", f'<span class="ref">{ref}</span>', f'<span class="ref">{rref}</span>')
                   + el("p", fr, frr, 'class="frame"') + f"<ul>{lis}</ul></article>")
    out.append("</div>")
    out.append(verse("Romans 11:29"))
    out.append(sub_h(("A reading", "Толкование"), ("Rendered: what sits above a gift", "«Проявлено»: что стоит над даром")))
    out.append('<div class="layers">')
    for i, (c, h, d) in enumerate(RENDERED, 1):
        out.append(f'<div style="--c:{c}"><span class="n">0{i}</span>' + el("b", *h) + el("span", *d) + "</div>")
    out.append("</div>")
    out.append(el("p", "<b>Checked on Rendered:</b> the four domains really are Gallup’s four. Personality is not “cemented” by eight; it keeps changing, most between twenty and forty (Roberts, Walton and Viechtbauer, 2006). “Hunt the gift by what breaks your heart” is Welch’s heuristic, useful and untested.",
                  "<b>Проверено в «Проявлено»:</b> четыре домена действительно те же, что у Gallup. Личность не «застывает» к восьми годам; она продолжает меняться, больше всего между двадцатью и сорока (Робертс, Уолтон и Вихтбауэр, 2006). Совет «ищи дар по тому, что разбивает тебе сердце» остаётся эвристикой Уэлча, полезной и непроверенной.",
                  'class="caveat"'))
    # tribes
    out.append(sub_h(("Contested", "Спорно"), ("Twelve tribal patterns, read as a mirror", "Двенадцать колен как зеркало"), "tribes"))
    out.append(el("p", "<b>How to hold these.</b> Jacob’s and Moses’ blessings are prophecies about peoples, not descriptions of temperaments, and nothing here says anything about your ancestry. Read as a mirror, the twelve give sharp language for a strength and the way it bends under pressure. Pick the one that stings.",
                  "<b>Как это держать.</b> Благословения Иакова и Моисея являются пророчествами о народах, а не описанием темпераментов, и ничто здесь ничего не говорит о твоём происхождении. Как зеркало двенадцать дают точный язык для силы и того, как она гнётся под давлением. Выбери тот, что колет.",
                  'class="caveat"'))
    out.append('<div class="tribes">')
    for i, (tid, en, ru, img, c, *_rest) in enumerate(TRIBES, 1):
        out.append(f'<button class="tribe" type="button" data-tribe="{tid}" aria-pressed="false" aria-controls="tribe-{tid}" style="--c:{c}">'
                   + f'<span class="tn">{i:02d}</span>' + el("b", en, ru) + el("span", *img) + "</button>")
    out.append("</div>")
    for tid, en, ru, img, c, calling, pressure, way, refs, rrefs in TRIBES:
        out.append(f'<div class="tribe-panel" id="tribe-{tid}" tabindex="-1" style="--c:{c}">'
                   + el("h4", f"{en} · {calling[0]}", f"{ru} · {calling[1]}")
                   + '<div class="tp-a">' + el("p", f"<b>Under pressure.</b> {pressure[0]}", f"<b>Под давлением.</b> {pressure[1]}")
                   + el("p", f'<span class="ref">{refs}</span>', f'<span class="ref">{rrefs}</span>', 'class="k" style="text-transform:none;letter-spacing:0;font-size:13px"') + "</div>"
                   + '<div class="tp-b">' + el("p", f"<b>The way through.</b> {way[0]}", f"<b>Путь насквозь.</b> {way[1]}")
                   + el("p", f'Full dossier, cases and the diagnostic: <a href="/twelve/">Twelve</a>.',
                        f'Полное досье, случаи и диагностика: <a href="/twelve/ru/">Двенадцать</a>.') + "</div></div>")
    # bloodlines
    out.append(sub_h(("Honestly", "Честно"), ("Bloodlines: what passes down, and what doesn’t", "Род: что передаётся, а что нет")))
    trio = [
        ("var(--ultra)", grade("text"), ("Consequences, not guilt", "Последствия, но не вина"),
         ("Exodus 20:5-6 says the effects of sin reach children; Ezekiel 18:20 says the guilt doesn’t. New birth is “not of natural descent” but of God, and the blessing side of Exodus 20 runs a thousand generations.",
          "Исх 20:5-6 говорит, что последствия греха доходят до детей; Иез 18:20 говорит, что вина не переходит. Новое рождение «не от крови», а от Бога, а сторона благословения в Исх 20 простирается на тысячу поколений.")),
        ("var(--vir)", grade("measured"), ("Patterns travel by learning", "Шаблоны передаются через научение"),
         ("Families pass on habits, fears and ways of coping through example, environment and story. That curses are carried in DNA is not established: transgenerational epigenetic inheritance has not been shown in humans (Heard and Martienssen, <i>Cell</i>, 2014).",
          "Семьи передают привычки, страхи и способы справляться через пример, среду и рассказы. Что проклятия передаются в ДНК, не установлено: межпоколенческое эпигенетическое наследование у людей не доказано (Хёрд и Мартиенссен, <i>Cell</i>, 2014).")),
        ("var(--ochre)", grade("reading"), ("What to actually do", "Что делать на деле"),
         ("Name the pattern you can see in your family. Repent of your own part in it. Then break it in practice, where it shows up this week. You don’t need to diagnose a curse to do any of that.",
          "Назови шаблон, который видишь в своей семье. Покайся в своей доле. А потом разрывай его на практике, там, где он проявляется на этой неделе. Для этого не нужно диагностировать проклятие.")),
    ]
    out.append('<div class="trio">')
    for c, g, h, p in trio:
        out.append(f'<article style="--c:{c}">' + g + el("h4", *h) + el("p", *p) + "</article>")
    out.append("</div>")
    out.append(verse("John 1:13"))
    out.append("</div></section>")
    return "\n".join(out)


# ------------------------------------------------------------------------------------------
# 05 research
# ------------------------------------------------------------------------------------------
FINDS = [
    ("measured", "var(--vir)", ("⅓", "⅓"), ("Same job, three relationships to it", "Одна работа, три отношения к ней"),
     ("196 employees split clearly into Job, Career and Calling orientations, and occupation didn’t explain it: 24 administrative assistants in the same role split roughly evenly.", "196 сотрудников чётко разделились на ориентации «работа», «карьера» и «призвание», и профессия этого не объясняла: 24 секретаря на одной и той же должности разделились примерно поровну."),
     ("Calling is partly how you hold the work, not only which work you hold.", "Призвание отчасти в том, как ты держишь работу, а не только в том, какую работу ты держишь."),
     ('Wrzesniewski et al., <i>J. Research in Personality</i> (1997). <a href="https://works.swarthmore.edu/fac-psychology/193" target="_blank" rel="noopener">Source</a>', 'Вжесневски и др., <i>J. Research in Personality</i> (1997). <a href="https://works.swarthmore.edu/fac-psychology/193" target="_blank" rel="noopener">Источник</a>')),
    ("measured", "var(--verm)", ("2 edges", "2 лезвия"), ("A calling binds as well as ennobles", "Призвание и возвышает, и связывает"),
     ("Zookeepers with a strong calling found deep meaning, and also treated work as a moral duty, gave up pay and personal time, and became open to exploitation.", "Смотрители зоопарков с сильным призванием находили глубокий смысл, но также считали работу нравственным долгом, жертвовали деньгами и личным временем и становились уязвимы для эксплуатации."),
     ("A calling is not a reason to accept being used.", "Призвание не повод соглашаться, чтобы тобой пользовались."),
     ('Bunderson and Thompson, <i>Administrative Science Quarterly</i> (2009). <a href="https://profiles.wustl.edu/en/publications/the-call-of-the-wild-zookeepers-callings-and-the-double-edged-swo/" target="_blank" rel="noopener">Source</a>', 'Бандерсон и Томпсон, <i>Administrative Science Quarterly</i> (2009). <a href="https://profiles.wustl.edu/en/publications/the-call-of-the-wild-zookeepers-callings-and-the-double-edged-swo/" target="_blank" rel="noopener">Источник</a>')),
    ("measured", "var(--ultra)", ("Living > sensing", "Жить > ощущать"), ("Sensing a calling isn’t what helps", "Помогает не ощущение призвания"),
     ("In 553 working adults, perceiving a calling had no direct link to life satisfaction. The benefit ran entirely through living it out in actual work.", "У 553 работающих взрослых само ощущение призвания не было напрямую связано с удовлетворённостью жизнью. Вся польза шла через то, чтобы жить им в реальной работе."),
     ("Close the gap this week rather than waiting for a clearer sense.", "Сокращай разрыв на этой неделе, а не жди более ясного ощущения."),
     ('Duffy, Allan, Autin and Bott, <i>J. Counseling Psychology</i> (2013)', 'Даффи, Аллан, Отин и Ботт, <i>J. Counseling Psychology</i> (2013)')),
    ("measured", "var(--plum)", ("7 yrs", "7 лет"), ("Strong callings ignore discouraging mentors", "Сильное призвание не слышит отговаривающих наставников"),
     ("450 musicians followed for seven years: those with a stronger sense of calling were more likely to disregard a trusted mentor’s discouraging advice, and the tendency lasted.", "450 музыкантов в течение семи лет: те, у кого чувство призвания было сильнее, чаще пропускали мимо ушей отговаривающий совет доверенного наставника, и эта склонность сохранялась."),
     ("The stronger you feel it, the more you need counsel you can’t overrule.", "Чем сильнее ты это ощущаешь, тем нужнее совет, который ты не можешь отменить."),
     ('Dobrow and Tosti-Kharas (2012). <a href="https://researchonline.lse.ac.uk/id/eprint/59409" target="_blank" rel="noopener">Source</a>', 'Доброу и Тости-Харас (2012). <a href="https://researchonline.lse.ac.uk/id/eprint/59409" target="_blank" rel="noopener">Источник</a>')),
    ("measured", "var(--ochre)", ("5 studies", "5 исследований"), ("Passions are developed, not found", "Страсть выращивают, а не находят"),
     ("A “fixed” belief about interest predicted less curiosity outside current interests, an expectation of limitless motivation, and faster loss of interest when things got hard. Two of the studies were experiments; samples were modest.", "«Фиксированная» вера в интересы предсказывала меньше любопытства к новому, ожидание безграничной мотивации и более быстрое угасание интереса, когда становилось трудно. Два исследования были экспериментами; выборки небольшие."),
     ("Expect a dip. It is not a sign you chose wrong.", "Ожидай спада. Это не знак, что ты выбрал неправильно."),
     ('O’Keefe, Dweck and Walton, <i>Psychological Science</i> (2018). <a href="https://pmc.ncbi.nlm.nih.gov/articles/PMC6180666" target="_blank" rel="noopener">Source</a>', 'О’Киф, Двек и Уолтон, <i>Psychological Science</i> (2018). <a href="https://pmc.ncbi.nlm.nih.gov/articles/PMC6180666" target="_blank" rel="noopener">Источник</a>')),
    ("measured", "var(--vir)", ("3 levers", "3 рычага"), ("You can reshape the job you have", "Нынешнюю работу можно переделать"),
     ("People change their tasks, their relationships at work, and how they see the work, and the meaning of the job changes with it.", "Люди меняют свои задачи, отношения на работе и то, как видят свой труд, и вместе с этим меняется смысл работы."),
     ("Change one task, one relationship and one description this month.", "В этом месяце измени одну задачу, одни отношения и одно описание."),
     ('Wrzesniewski and Dutton, <i>Academy of Management Review</i> (2001), a theory paper; Berg, Grant and Johnson (2010)', 'Вжесневски и Даттон, <i>Academy of Management Review</i> (2001), теоретическая статья; Берг, Грант и Джонсон (2010)')),
    ("measured", "var(--ultra)", ("2 dials", "2 шкалы"), ("Having meaning and searching for it are different", "Иметь смысл и искать его не одно и то же"),
     ("The Meaning in Life Questionnaire measures presence of meaning and search for meaning separately. You can have both, or neither.", "Опросник смысла жизни отдельно измеряет наличие смысла и поиск смысла. Может быть и то и другое, а может не быть ни того ни другого."),
     ("Searching is not proof that you have nothing.", "Поиск не доказывает, что у тебя ничего нет."),
     ('Steger et al. (2006). <a href="https://ppc.sas.upenn.edu/node/213" target="_blank" rel="noopener">The questionnaire</a>', 'Стегер и др. (2006). <a href="https://ppc.sas.upenn.edu/node/213" target="_blank" rel="noopener">Опросник</a>')),
    ("measured", "var(--plum)", ("1 in 5", "1 из 5"), ("Purpose is rare in the young", "У молодых цель встречается редко"),
     ("In William Damon’s survey of about 1,200 people aged 12 to 26, about one in five had found something meaningful to dedicate themselves to. Most were still looking. (Figure as reported in the press.)", "В опросе Уильяма Дэймона около 1200 человек от 12 до 26 лет примерно каждый пятый нашёл то, чему хочет себя посвятить. Большинство ещё искали. (Цифра по сообщениям прессы.)"),
     ("Looking is the normal state, not a failure.", "Искать нормально, это не провал."),
     ('Damon, Menon and Bronk (2003); <i>Education Week</i> (2008)', 'Дэймон, Менон и Бронк (2003); <i>Education Week</i> (2008)')),
    ("measured", "var(--verm)", ("2.4×", "2,4×"), ("Purpose goes with longer life, but read carefully", "Цель связана с более долгой жизнью, но читать надо осторожно"),
     ("In 6,985 adults over 50, the lowest-purpose group had about 2.4 times the mortality of the highest. Both big studies are observational, so they can’t show purpose causes longer life; illness can lower purpose too.", "У 6985 взрослых старше 50 лет в группе с самым низким чувством цели смертность была примерно в 2,4 раза выше, чем в группе с самым высоким. Оба больших исследования наблюдательные, поэтому не доказывают, что цель продлевает жизнь; болезнь тоже может снижать чувство цели."),
     ("Purpose matters. Don’t sell it as a health cure.", "Цель важна. Не продавай её как лекарство."),
     ('Hill and Turiano, <i>Psychological Science</i> (2014); Alimujiang et al., <i>JAMA Network Open</i> (2019)', 'Хилл и Турьяно, <i>Psychological Science</i> (2014); Алимуцзян и др., <i>JAMA Network Open</i> (2019)')),
    ("reading", "var(--ochre)", ("2014", "2014"), ("The ikigai Venn diagram isn’t Japanese", "Диаграмма икигай не японская"),
     ("In Japan, <i>ikigai</i> means what makes life worth living, often small daily things. The four-circle chart began as Andrés Zuzunaga’s “Propósito” diagram; Marc Winn put the word ikigai on it in a 2014 blog post.", "В Японии <i>икигай</i> значит то, ради чего стоит жить, часто мелочи каждого дня. Схема из четырёх кругов возникла как диаграмма «Propósito» Андреса Сусунаги; Марк Уинн подписал её словом «икигай» в блоге в 2014 году."),
     ("Use it as a career heuristic, if at all, not as ancient wisdom.", "Если и пользоваться, то как карьерной эвристикой, а не древней мудростью."),
     ('History via <a href="https://ikigaitribe.com/ikigai/ikigai-misunderstood/" target="_blank" rel="noopener">Ikigai Tribe</a>; Winn’s post not read directly', 'История по <a href="https://ikigaitribe.com/ikigai/ikigai-misunderstood/" target="_blank" rel="noopener">Ikigai Tribe</a>; сам пост Уинна не прочитан')),
    ("reading", "var(--ultra)", ("3 paths", "3 пути"), ("Frankl: meaning by doing, receiving, enduring", "Франкл: смысл в деле, в принятии, в стойкости"),
     ("Viktor Frankl named three avenues to meaning: something you make or do, something you receive (beauty, truth, a person’s love), and the stance you take toward suffering you can’t avoid. Therapies built on it have some trial support; the three paths themselves are untested.", "Виктор Франкл назвал три пути к смыслу: то, что ты создаёшь или делаешь; то, что получаешь (красота, истина, любовь человека); и отношение, которое ты выбираешь к неизбежному страданию. У терапий на этой основе есть некоторая поддержка в испытаниях; сами три пути не проверены."),
     ("A hard season can still be full of meaning.", "Тяжёлый сезон всё равно может быть полон смысла."),
     ('<i>Man’s Search for Meaning</i> (1946), read via a secondary source', '«Человек в поисках смысла» (1946), по вторичному источнику')),
]


def section_research() -> str:
    out = ['<section class="band" id="research" style="--accent:var(--vir)"><div class="wrap">']
    out.append(sec_head("05", ("Research", "Исследования"),
                        ("What the research actually measured, and what it can’t tell you",
                         "Что исследования действительно измерили и чего они сказать не могут"),
                        ("Psychologists have studied calling and purpose for about thirty years. None of it can say whether God is calling you. Some of it is very good at showing where people go wrong.",
                         "Психологи изучают призвание и цель около тридцати лет. Ничто из этого не может сказать, зовёт ли тебя Бог. Но кое-что очень хорошо показывает, где люди ошибаются.")))
    out.append('<div class="finds">')
    for g, c, big, h, p, so, src in FINDS:
        out.append(f'<article class="find" style="--c:{c}">' + el("div", *big, 'class="big"') + el("h3", *h)
                   + el("p", *p) + el("p", "<b>So</b>" + so[0], "<b>Значит</b>" + so[1], 'class="so"')
                   + '<div class="src">' + grade(g) + " " + el("span", *src) + "</div></article>")
    out.append("</div></div></section>")
    return "\n".join(out)


# ------------------------------------------------------------------------------------------
# 06 practices
# ------------------------------------------------------------------------------------------
PRACTICES = [
    ("examen", "var(--plum)", ("Ignatian · 10 min a night", "Игнатий · 10 минут вечером"), ("The Examen, for two weeks", "Экзамен, две недели"),
     ("When you can’t tell which way your heart is moving.", "Когда не понимаешь, куда движется твоё сердце."),
     [("Get still and remember God is present.", "Успокойся и вспомни, что Бог рядом."),
      ("Run back through the day with gratitude.", "Пройди по дню с благодарностью."),
      ("Note the strongest consolation and the strongest desolation.", "Отметь самое сильное утешение и самое сильное опустошение."),
      ("Pray from one moment. Look at tomorrow.", "Помолись из одного момента. Посмотри на завтра."),
      ("After fourteen nights, look for the pattern. Never decide in a desolate week.", "Через четырнадцать вечеров ищи закономерность. Никогда не решай в неделю опустошения.")],
     ("Spiritual Exercises, rules 5 and 10", "«Духовные упражнения», правила 5 и 10")),
    ("samuel", "var(--ultra)", ("Scripture · 5 min", "Писание · 5 минут"), ("Samuel’s line, and an Eli", "Слова Самуила и свой Илий"),
     ("When God feels silent, or you want to start listening.", "Когда Бог кажется молчащим или ты хочешь начать слушать."),
     [("Pray: “Speak, Lord, for your servant is listening.”", "Помолись: «Говори, Господи, ибо слушает раб Твой»."),
      ("Sit in silence for five minutes. Don’t rate it.", "Посиди в тишине пять минут. Не оценивай."),
      ("Write down anything that came, in the third person.", "Запиши, что пришло, от третьего лица."),
      ("Show it to someone older in faith and weigh it together.", "Покажи кому-то старше в вере и взвесьте вместе.")],
     ("1 Samuel 3; Firsthand", "1 Цар 3; «Из первых уст»")),
    ("week", "var(--verm)", ("Spirit·Soul·Body · 1 week", "Дух·душа·тело · 1 неделя"), ("Wait a week, tell one wise person", "Подожди неделю, расскажи одному мудрому"),
     ("When something feels urgent and spiritual at the same time.", "Когда что-то кажется одновременно срочным и духовным."),
     [("Write the impression down with today’s date.", "Запиши впечатление с сегодняшней датой."),
      ("Sleep on it for seven nights.", "Проспи с этим семь ночей."),
      ("Tell one person who loves you and is free to disagree.", "Расскажи одному человеку, который любит тебя и свободен не согласиться."),
      ("Run it through the weigher above.", "Пропусти через весы выше.")],
     ("The cheapest test in the world", "Самая дешёвая проверка на свете")),
    ("columns", "var(--ultra)", ("Friesen · 20 min", "Фризен · 20 минут"), ("Three columns for one decision", "Три колонки для одного решения"),
     ("When a choice has you frozen.", "Когда выбор тебя парализовал."),
     [("Column one: what God has clearly commanded that bears on it.", "Колонка первая: что Бог ясно заповедал по этому поводу."),
      ("Column two: what is morally neutral, where you’re free.", "Колонка вторая: что нравственно нейтрально, где ты свободен."),
      ("Column three: what wisdom says (facts, counsel, gifts, circumstances).", "Колонка третья: что говорит мудрость (факты, советы, дары, обстоятельства)."),
      ("Notice how much of your anxiety sits in column two.", "Заметь, сколько твоей тревоги живёт во второй колонке.")],
     ("Decision Making and the Will of God", "«Принятие решений и воля Божья»")),
    ("clearness", "var(--plum)", ("Quaker · 2 hours", "Квакеры · 2 часа"), ("A clearness committee", "Комитет ясности"),
     ("For a big decision, when you need others without being steered.", "Для большого решения, когда нужны другие, но без того, чтобы тобой управляли."),
     [("Write one page: the question, background, hunches.", "Напиши одну страницу: вопрос, предыстория, догадки."),
      ("Invite four or five people you trust for two hours.", "Пригласи четыре-пять человек, которым доверяешь, на два часа."),
      ("One rule: honest, open questions only. No advice.", "Одно правило: только честные открытые вопросы. Никаких советов."),
      ("Welcome silence. End with affirmation. Keep it all confidential.", "Приветствуй молчание. Закончи ободрением. Всё остаётся в тайне.")],
     ("Parker Palmer", "Паркер Палмер")),
    ("three", "var(--ochre)", ("Given · a month", "Дано · месяц"), ("Ask three people", "Спроси троих"),
     ("When you want to know your gifts from outside your own head.", "Когда хочешь узнать свои дары не только изнутри своей головы."),
     [("Ask family, a close friend and someone who has seen you at work.", "Спроси родственника, близкого друга и того, кто видел тебя в работе."),
      ("“What did you see? Where did it help? Where did it miss?”", "«Что ты видел? Где это помогло? Где промахнулось?»"),
      ("Both of you see it: confirmed. They see it and you don’t: hidden.", "Видите оба: подтверждено. Они видят, а ты нет: скрыто."),
      ("You sense it and they haven’t seen it: unexpressed, often waiting on courage.", "Ты ощущаешь, а они не видели: не проявлено, часто ждёт смелости.")],
     ("Given, next steps", "«Дано», следующие шаги")),
    ("serve", "var(--vir)", ("Given · 90 days", "Дано · 90 дней"), ("Serve in one real need", "Служи в одной настоящей нужде"),
     ("When reflecting has stopped helping.", "Когда размышления перестали помогать."),
     [("Pick one need you keep noticing.", "Выбери одну нужду, которую ты всё время замечаешь."),
      ("Serve in it every week for ninety days.", "Служи в ней каждую неделю девяносто дней."),
      ("Write down when someone says “that helped.”", "Записывай, когда кто-то говорит: «это помогло»."),
      ("At the end, review it with a pastor or mature friend.", "В конце обсуди это с пастором или зрелым другом.")],
     ("Gifts are discovered mostly in use", "Дары открываются в основном в деле")),
    ("neighbour", "var(--ultra)", ("Luther · 15 min", "Лютер · 15 минут"), ("The neighbour map", "Карта ближних"),
     ("When your ordinary life doesn’t feel like a calling.", "Когда обычная жизнь не похожа на призвание."),
     [("List every station you hold: work, home, church, street.", "Перечисли все свои места: работа, дом, церковь, улица."),
      ("Under each, name the people who receive your work this week.", "Под каждым назови людей, которые получают твой труд на этой неделе."),
      ("Pick one ordinary task and ask: who is served by this?", "Возьми одно обычное дело и спроси: кому оно служит?")],
     ("Luther via Gene Veith", "Лютер в изложении Джина Вейта")),
    ("craft", "var(--vir)", ("Research · a month", "Исследования · месяц"), ("Craft the job you have", "Перекрои нынешнюю работу"),
     ("When work feels like only a job.", "Когда работа кажется просто работой."),
     [("Task: add or reshape one task toward what you do well.", "Задача: добавь или измени одну задачу в сторону того, что у тебя получается."),
      ("Relationship: change who you serve or learn from.", "Отношения: измени, кому служишь или у кого учишься."),
      ("Reframe: write one sentence on who your work is really for.", "Переосмысление: напиши одно предложение о том, для кого на самом деле твой труд.")],
     ("Wrzesniewski and Dutton", "Вжесневски и Даттон")),
    ("gladness", "var(--ochre)", ("Buechner · 15 min", "Бюкнер · 15 минут"), ("Gladness and hunger", "Радость и голод"),
     ("When you don’t know what you’re for.", "Когда не знаешь, для чего ты."),
     [("Column one: what leaves you glad, not just entertained.", "Колонка первая: что тебя радует, а не просто развлекает."),
      ("Column two: needs you keep noticing that make you ache.", "Колонка вторая: нужды, которые ты всё время замечаешь и которые болят."),
      ("Draw lines where they meet. Test one line by serving.", "Проведи линии там, где они встречаются. Проверь одну линию служением.")],
     ("Wishful Thinking", "«Желаемое»")),
    ("describe", "var(--plum)", ("Rendered · 10 min", "Проявлено · 10 минут"), ("Ask God to describe you", "Попроси Бога описать тебя"),
     ("When you’ve taken every test and still don’t know who you are.", "Когда прошёл все тесты и всё равно не знаешь, кто ты."),
     [("Pray: “If you were describing me to a friend, what would you say?”", "Помолись: «Если бы Ты описывал меня другу, что бы Ты сказал?»"),
      ("Write what comes, in the third person.", "Запиши, что пришло, от третьего лица."),
      ("Test it like anything else. Conviction leads to repentance, never to shame.", "Проверь, как всё остальное. Обличение ведёт к покаянию, а не к стыду."),
      ("No profile, including this page, gets the last word on who you are.", "Никакой профиль, включая эту страницу, не говорит последнего слова о том, кто ты.")],
     ("Rendered; Given; 1 Thessalonians 5:21", "«Проявлено»; «Дано»; 1 Фес 5:21")),
    ("ten", "var(--verm)", ("Ikigai, properly · 5 min", "Настоящее икигай · 5 минут"), ("Ten small things", "Десять мелочей"),
     ("When “purpose” feels too big to touch.", "Когда «предназначение» кажется слишком большим, чтобы к нему прикоснуться."),
     [("List ten small things that made this week worth living.", "Перечисли десять мелочей, ради которых стоило жить на этой неделе."),
      ("Thank God for each by name.", "Поблагодари Бога за каждую по имени."),
      ("Notice which ones involved someone else.", "Заметь, в каких из них был кто-то ещё.")],
     ("Kamiya and Mogi, via Ikigai Tribe", "Камия и Моги, по Ikigai Tribe")),
]

SITS = [
    ("decision", ("I have a decision to make", "Мне нужно принять решение"),
     ("Sort what’s commanded from what’s free, watch your heart for two weeks, then let others ask the questions.", "Отдели заповеданное от свободного, понаблюдай за сердцем две недели, а потом пусть другие задают вопросы."),
     ["columns", "examen", "clearness"]),
    ("purpose", ("I don’t know what I’m for", "Я не знаю, для чего я"),
     ("Start with who is already in front of you, serve one real need, then let others tell you what they saw.", "Начни с тех, кто уже перед тобой, послужи одной настоящей нужде, а потом пусть другие скажут, что видели."),
     ["neighbour", "serve", "three"]),
    ("heard", ("I think God said something", "Кажется, Бог что-то сказал"),
     ("Slow it down, weigh it, and say it out loud to someone older in faith.", "Замедлись, взвесь и скажи это вслух кому-то старше в вере."),
     ["week", "WEIGH", "samuel"]),
    ("silent", ("God feels silent", "Бог кажется молчащим"),
     ("Check the body first, then make room to listen, and look back over the days for what you missed.", "Сначала проверь тело, потом освободи место для слушания и посмотри назад по дням, что ты пропустил."),
     ["SSB", "samuel", "examen"]),
    ("job", ("My work feels like only a job", "Моя работа просто работа"),
     ("Change what you can inside the job, see who it serves, and look for where gladness and need cross.", "Измени то, что можно внутри работы, посмотри, кому она служит, и найди, где пересекаются радость и нужда."),
     ["craft", "neighbour", "gladness"]),
    ("gifts", ("I want to find my gifts", "Я хочу найти свои дары"),
     ("Serve first, ask others second, and let God have the last description.", "Сначала служи, потом спрашивай других, а последнее описание оставь Богу."),
     ["serve", "three", "describe"]),
]


def section_practice() -> str:
    pr = {p[0]: p for p in PRACTICES}
    extra = {
        "WEIGH": ("#weigh", ("The weigher", "Весы"), ("Seven tests, one reading", "Семь проверок, один итог")),
        "SSB": ("/spirit-soul-body/", ("Which layer is this?", "Какой это слой?"), ("Spirit·Soul·Body’s outside-in check", "Проверка снаружи внутрь из «Дух·душа·тело»")),
    }
    out = ['<section class="band tint" id="practice" style="--accent:var(--verm)"><div class="wrap">']
    out.append(sec_head("06", ("Practices", "Практики"),
                        ("Twelve practices you can start this week",
                         "Двенадцать практик, которые можно начать на этой неделе"),
                        ("Pulled from every source above, each with a time cost and steps. Not sure where to start? Pick where you are.",
                         "Собраны из всех источников выше, у каждой указано время и шаги. Не знаешь, с чего начать? Выбери, где ты сейчас.")))
    out.append('<div class="finder">' + el("p", "Start here", "Начни здесь", 'class="k"') + el("h3", "Where are you right now?", "Где ты сейчас?") + '<div class="sits">')
    for sid, lab, _w, _r in SITS:
        out.append(el("button", *lab, f'type="button" data-sit="{sid}" aria-pressed="false" aria-controls="route-{sid}"'))
    out.append("</div>")
    for sid, _lab, why, route in SITS:
        cells = []
        for n, key in enumerate(route, 1):
            st = el("span", f"Step {n}", f"Шаг {n}", 'class="st"')
            if key in extra:
                href, b, d = extra[key]
                cells.append(f'<a href="{href}">' + st + el("b", *b) + el("span", *d, 'class="d"') + "</a>")
            else:
                p = pr[key]
                cells.append(f'<a href="#pr-{key}">' + st + el("b", *p[3]) + el("span", *p[4], 'class="d"') + "</a>")
        out.append(f'<div class="route" id="route-{sid}" hidden>' + el("p", *why, 'class="route-why"') + "".join(cells) + "</div>")
    out.append("</div>")
    out.append('<div class="pr-grid">')
    for pid, c, row, h, fo, steps, frm in PRACTICES:
        ol = "".join(el("li", a, b) for a, b in steps)
        out.append(f'<article class="pr" id="pr-{pid}" style="--c:{c}"><div class="row">' + el("span", *row, 'class="t"') + "</div>"
                   + el("h3", *h) + el("p", *fo, 'class="for"') + f"<ol>{ol}</ol>"
                   + el("p", *frm, 'class="from"') + "</article>")
    out.append("</div></div></section>")
    return "\n".join(out)


# ------------------------------------------------------------------------------------------
# 07 where it goes wrong
# ------------------------------------------------------------------------------------------
WRONGS = [
    (("“God told me” overrules everyone", "«Бог мне сказал» перекрывает всех"),
     ("Scripture puts private words under community weighing, and Ignatius warns that the enemy, like a false lover, wants things kept secret. Musicians with the strongest callings were the most likely to ignore a mentor’s warning.", "Писание ставит личные слова под взвешивание общиной, а Игнатий предупреждает, что враг, как ложный возлюбленный, хочет держать всё в тайне. Музыканты с самым сильным призванием чаще всех пропускали предупреждение наставника."),
     ("Say “I sensed”, not “God said”, and give one person the right to say no.", "Говори «мне показалось», а не «Бог сказал», и дай одному человеку право сказать «нет».")),
    (("Fear of missing the one dot", "Страх промахнуться мимо единственной точки"),
     ("Treating God’s will as one hidden target can freeze every decision. The idea that a passion is found, not grown, does the same to interests.", "Если считать волю Божью одной спрятанной мишенью, можно заморозить любое решение. Мысль, что страсть находят, а не выращивают, делает то же самое с интересами."),
     ("Obey what is clear, then choose wisely in the freedom that’s left.", "Исполняй ясное, а в оставшейся свободе выбирай мудро.")),
    (("Calling as a reason to be used", "Призвание как повод тобой пользоваться"),
     ("A strong calling can justify underpay, overwork and an employer’s demands. Unanswered callings carry their own regret and stress.", "Сильное призвание может оправдывать недоплату, переработку и требования работодателя. У неисполненных призваний свои сожаления и стресс."),
     ("List what your calling costs you, and mark what was taken without consent.", "Перечисли, чего тебе стоит призвание, и отметь, что у тебя взяли без согласия.")),
    (("Sensing instead of living", "Ощущать вместо того, чтобы жить"),
     ("Feeling called brings no benefit unless it is lived out. Endless searching can replace faithfulness where you already are.", "Чувство призвания ничего не даёт, если им не жить. Бесконечный поиск может заменить верность там, где ты уже есть."),
     ("Rate “I sense a calling” and “I’m living it this week.” Work on the gap.", "Оцени «я ощущаю призвание» и «я живу им на этой неделе». Работай с разрывом.")),
    (("Deciding in desolation", "Решать в опустошении"),
     ("Big changes made in fear, exhaustion or despair. Elijah got food and sleep before he got a new assignment.", "Большие перемены, сделанные в страхе, изнеможении или отчаянии. Илия сначала получил еду и сон, а потом новое поручение."),
     ("In a dark week, change nothing big. Sleep, eat, tell someone.", "В тёмную неделю не меняй ничего большого. Спи, ешь, расскажи кому-нибудь.")),
    (("Fleeces as manipulation", "Руно как манипуляция"),
     ("Gideon asked for signs after God had already spoken, and knew it. Chance events treated as binding become a way to make God say what you want.", "Гедеон просил знаков, когда Бог уже сказал, и знал это. Случайности, принятые за обязательные знаки, становятся способом заставить Бога сказать то, что хочешь ты."),
     ("If he has already spoken, the next step is trust, not another test.", "Если Он уже сказал, следующим шагом будет доверие, а не новая проверка.")),
    (("Your thoughts in God’s voice", "Свои мысли голосом Бога"),
     ("Writing impressions as God’s own first-person words, then treating them as authoritative.", "Записывать впечатления от первого лица Бога, а потом считать их авторитетными."),
     ("Third person, then the seven tests, then a friend.", "Третье лицо, потом семь проверок, потом друг.")),
    (("Bloodline fatalism", "Родовой фатализм"),
     ("Treating family patterns as an inherited verdict, or as curses written in DNA, which Scripture and research both decline to say.", "Считать семейные шаблоны унаследованным приговором или проклятиями, записанными в ДНК, хотя ни Писание, ни исследования этого не утверждают."),
     ("Name the pattern, own your part, break it in practice.", "Назови шаблон, признай свою долю, разрывай его на практике.")),
    (("Selling certainty", "Продавать уверенность"),
     ("Promising health from purpose, or proof of God from practice. The purpose studies are correlational; Luhrmann’s work can’t settle the source of a voice.", "Обещать здоровье от наличия цели или доказательство Бога от практики. Исследования цели корреляционные; работа Лурман не может решить, откуда голос."),
     ("Say what is measured, what is believed, and which is which.", "Говори, что измерено, во что верят и где что.")),
]


def section_wrong() -> str:
    out = ['<section class="band" id="wrong" style="--accent:var(--verm)"><div class="wrap">']
    out.append(sec_head("07", ("Pitfalls", "Ошибки"),
                        ("Nine ways this goes wrong", "Девять способов всё испортить"),
                        ("Every approach above has a way of going bad. These are the common ones, each with the smallest fix we know.",
                         "У каждого подхода выше есть свой способ испортиться. Вот самые частые, и у каждой самое маленькое известное нам исправление.")))
    out.append('<div class="wrongs">')
    for i, (h, p, fix) in enumerate(WRONGS, 1):
        out.append('<article class="wrong">' + f'<span class="x">{i:02d}</span>' + el("h3", *h) + el("p", *p)
                   + el("p", "<b>Instead</b>" + fix[0], "<b>Вместо</b>" + fix[1], 'class="fix"') + "</article>")
    out.append("</div></div></section>")
    return "\n".join(out)


# ------------------------------------------------------------------------------------------
# 08 library
# ------------------------------------------------------------------------------------------
LIB = [
    ("/given/", "/given/ru/", "var(--ochre)", ("Gifts · careful", "Дары · аккуратно"), ("Given", "Дано"),
     ("The four gift lists, eight case files, free and bound forms of ten gifts, six questions with no score.", "Четыре списка даров, восемь досье, свободная и связанная форма десяти даров, шесть вопросов без баллов.")),
    ("/rendered/", "/rendered/", "var(--verm)", ("Gifts · a teacher’s model", "Дары · модель учителя"), ("Rendered", "Проявлено"),
     ("Taylor Welch’s layers above a gift, with every strong claim checked.", "Слои Тейлора Уэлча над даром, каждое сильное утверждение проверено.")),
    ("/twelve/", "/twelve/ru/", "var(--plum)", ("Tribes · newest atlas", "Колена · новейший атлас"), ("Twelve", "Двенадцать"),
     ("The twelve patterns with evidence-tagged cases and the 27-item diagnostic. Hold as interpretation.", "Двенадцать образов со случаями, помеченными по доказательности, и диагностикой из 27 вопросов. Держать как толкование.")),
    ("/the-atlas/", "/the-atlas/", "var(--plum)", ("Tribes · original instrument", "Колена · исходный инструмент"), ("Convergence Atlas", "Атлас схождения"),
     ("The earlier calling instrument, with bloodline dossiers. Its “legal access” language goes past what Scripture says.", "Ранний инструмент призвания с родовыми досье. Его язык «законного доступа» идёт дальше Писания.")),
    ("/same-fire/", "/same-fire/ru/", "var(--verm)", ("Favor and assignment", "Благоволение и поручение"), ("The Same Fire", "Тот же огонь"),
     ("Favor is not approval. Gift, then step, then more. The assignment that survives collapse.", "Благоволение не равно одобрению. Дар, потом шаг, потом больше. Поручение, которое переживает крах.")),
    ("/firsthand/", "/firsthand/", "var(--ultra)", ("Voice · relationship", "Голос · отношения"), ("Firsthand", "Из первых уст"),
     ("From faith you were told to a God you know: the trade at the mountain, seven verbs, five filters.", "От веры, о которой тебе рассказали, к Богу, которого знаешь: обмен у горы, семь глаголов, пять фильтров.")),
    ("/spirit-soul-body/", "/spirit-soul-body/ru/", "var(--ultra)", ("Voice · where it lands", "Голос · где отзывается"), ("Spirit · Soul · Body", "Дух · душа · тело"),
     ("Soul feeling or Spirit witness, and the outside-in check. Some neuroscience claims there are unlabelled.", "Чувство души или свидетельство Духа и проверка снаружи внутрь. Часть нейронаучных утверждений там без пометок.")),
    ("/the-word/", "/the-word/ru/", "var(--ultra)", ("Voice · testing", "Голос · проверка"), ("The Word", "Слово"),
     ("From perception to faith to fruit. Where “peace is not permission” comes from.", "От восприятия к вере и плоду. Отсюда «мир не равен разрешению».")),
    ("/word-in-season/", "/word-in-season/ru/", "var(--vir)", ("Voice · staying with a word", "Голос · оставаться со словом"), ("A Word in Season", "Слово вовремя"),
     ("Resonance as a signal of where to stay, not proof of what is true.", "Отклик как знак, где остановиться, а не доказательство истины.")),
    ("/draw-near/", "/draw-near/ru/", "var(--vir)", ("Voice · nearness", "Голос · близость"), ("Draw Near", "Приблизьтесь"),
     ("Servants get instructions, friends get plans. Hearing as relational depth.", "Слуги получают указания, друзья узнают замыслы. Слышание как глубина отношений.")),
    ("/the-thread/", "/the-thread/ru/", "var(--ochre)", ("Bible · field manual", "Библия · полевое руководство"), ("The Thread", "Нить"),
     ("Willard and Virkler in brief, and a test list for what you hear.", "Уиллард и Вирклер вкратце и список проверок для услышанного.")),
    ("/atlas-v2/", "/atlas-v2/ru/", "var(--ochre)", ("Archive", "Архив"), ("Atlas v9", "Атлас v9"),
     ("The most maximal version of the tribes, kept for comparison. Read the newer ones first.", "Самая расширенная версия колен, оставлена для сравнения. Сначала читай более новые.")),
]


def section_library() -> str:
    out = ['<section class="band tint" id="library"><div class="wrap">']
    out.append(sec_head("08", ("Library", "Библиотека"),
                        ("Where each piece came from", "Откуда взялся каждый кусок"),
                        ("This page draws on twelve earlier projects. They stay as they were; open any of them for the full version.",
                         "Эта страница опирается на двенадцать прежних проектов. Они остаются как были; открой любой, чтобы увидеть полную версию.")))
    out.append('<div class="lib">')
    for href, ruhref, c, lk, b, d in LIB:
        out.append(f'<a href="{href}" data-ru-href="{ruhref}" style="--c:{c}">' + el("span", *lk, 'class="lk"') + el("b", *b)
                   + el("span", *d, 'class="d"') + el("span", "Open", "Открыть", 'class="go"') + "</a>")
    out.append("</div></div></section>")
    return "\n".join(out)


# ------------------------------------------------------------------------------------------
# learn mode
# ------------------------------------------------------------------------------------------
LEARN = {
    "en": {
        "page": "called", "title": "Called", "url": "https://seeharder.com/called/",
        "checkpoints": [
            {"id": "called-1", "in": "#layers", "q": "Which two layers of a calling are the same for everyone, and why does that matter for anxiety?",
             "a": "Someone (the One who calls) and the common purpose (love God, love neighbour, be made like Jesus). They're already settled, so the anxious search is only ever about the lower layers, which were never meant to prove you matter."},
            {"id": "called-2", "in": "#approaches", "q": "Friesen and Willard disagree. What exactly about?",
             "a": "Whether God has an individual plan for each choice that he speaks to you about. Friesen says no: obey the moral will and choose wisely in freedom. Willard says God speaks personally in an ongoing conversation, tested by Scripture."},
            {"id": "called-3", "in": "#voice", "q": "Why does this page treat peace as one witness rather than the umpire?",
             "a": "Colossians 3:15 does use the umpire word, but it's spoken to members of one body. Private peace is also hard to tell from relief or comfort, so it counts most when others share it."},
            {"id": "called-4", "in": "#gifts", "q": "What does Scripture say passes down a family line, and what doesn't?",
             "a": "Consequences can reach children (Exodus 20:5-6); guilt does not (Ezekiel 18:20). Research finds patterns pass through learning and environment, and curses carried in DNA aren't established."},
            {"id": "called-5", "in": "#research", "q": "Does sensing a calling make people more satisfied with life?",
             "a": "Not by itself. In Duffy and colleagues' study the benefit ran entirely through living the calling out in actual work."},
            {"id": "called-6", "in": "#wrong", "q": "What did the musicians study find about people with strong callings?",
             "a": "They were more likely to ignore a trusted mentor's discouraging advice, for years. The stronger the sense, the more you need counsel you can't overrule."},
        ],
        "close": {"after": "#library", "keyIdeas": [
            "A calling has layers: Someone, common purpose, gifts, station, assignment. The top two are settled for everyone.",
            "Approaches differ on where the answer comes from and on what kind of answer to expect.",
            "Hearing God is learned, like Samuel with Eli, and is weighed by Scripture, character, fruit, counsel and time.",
            "Tribal patterns are a mirror, not a diagnosis; bloodlines pass consequences and habits, not guilt.",
            "Research says living a calling helps, sensing one doesn't by itself, and a strong calling can be exploited.",
        ], "mixed": [
            {"id": "called-m1", "q": "Someone says God told them to quit their job tomorrow and won't discuss it. Name two tests it skips.",
             "a": "Counsel (no one is allowed to weigh it) and time (it hasn't survived a week). Probably motive too, if it can't stand being tested."},
            {"id": "called-m2", "q": "Where did the four-circle ikigai diagram come from?",
             "a": "Andrés Zuzunaga's Spanish purpose diagram, relabelled ikigai by Marc Winn in a 2014 blog post. In Japan the word means smaller everyday reasons to live."},
            {"id": "called-m3", "q": "What is a clearness committee allowed to do, and not do?",
             "a": "Ask honest, open questions whose answers they can't predict, and keep silence. No advice, no fixing, and everything stays confidential."},
        ]},
    },
    "ru": {
        "page": "called", "title": "Призваны", "url": "https://seeharder.com/called/ru/",
        "checkpoints": [
            {"id": "called-1", "in": "#layers", "q": "Какие два слоя призвания одинаковы для всех и почему это важно для тревоги?",
             "a": "Тот, Кто зовёт, и общая цель (любить Бога, любить ближнего, становиться похожим на Иисуса). Они уже решены, поэтому тревожный поиск всегда касается только нижних слоёв, которые никогда не должны были доказывать, что ты что-то значишь."},
            {"id": "called-2", "in": "#approaches", "q": "Фризен и Уиллард расходятся. В чём именно?",
             "a": "Есть ли у Бога личный план для каждого выбора, о котором Он тебе говорит. Фризен говорит нет: исполняй нравственную волю и мудро выбирай в свободе. Уиллард говорит, что Бог лично говорит в непрерывном разговоре, проверяемом Писанием."},
            {"id": "called-3", "in": "#voice", "q": "Почему эта страница считает мир одним свидетелем, а не судьёй?",
             "a": "В Кол 3:15 действительно слово «судья», но обращено оно к членам одного тела. Личный мир трудно отличить от облегчения или комфорта, поэтому он весит больше всего, когда его разделяют другие."},
            {"id": "called-4", "in": "#gifts", "q": "Что, по Писанию, передаётся по роду, а что нет?",
             "a": "Последствия могут доходить до детей (Исх 20:5-6); вина нет (Иез 18:20). Исследования находят, что шаблоны передаются через научение и среду, а проклятия в ДНК не установлены."},
            {"id": "called-5", "in": "#research", "q": "Делает ли ощущение призвания людей довольнее жизнью?",
             "a": "Само по себе нет. В исследовании Даффи и коллег польза целиком шла через то, чтобы жить призванием в реальной работе."},
            {"id": "called-6", "in": "#wrong", "q": "Что показало исследование музыкантов о людях с сильным призванием?",
             "a": "Они чаще годами пропускали мимо ушей отговаривающий совет доверенного наставника. Чем сильнее ощущение, тем нужнее совет, который ты не можешь отменить."},
        ],
        "close": {"after": "#library", "keyIdeas": [
            "У призвания есть слои: Тот, Кто зовёт, общая цель, дары, место, поручение. Два верхних решены для всех.",
            "Подходы расходятся в том, откуда приходит ответ и какого ответа ждать.",
            "Слышать Бога учатся, как Самуил с Илием, и услышанное взвешивают Писанием, характером, плодом, советом и временем.",
            "Образы колен служат зеркалом, а не диагнозом; род передаёт последствия и привычки, но не вину.",
            "Исследования говорят: жить призванием полезно, само ощущение мало что даёт, а сильным призванием можно злоупотребить.",
        ], "mixed": [
            {"id": "called-m1", "q": "Человек говорит, что Бог велел ему завтра уволиться, и не хочет это обсуждать. Назови две пропущенные проверки.",
             "a": "Совет (никому не позволено это взвесить) и время (не прошло и недели). Вероятно, и мотив, если это не выносит проверки."},
            {"id": "called-m2", "q": "Откуда взялась диаграмма икигай из четырёх кругов?",
             "a": "Из испанской диаграммы цели Андреса Сусунаги, которую Марк Уинн в 2014 году подписал словом «икигай». В Японии это слово значит более мелкие повседневные причины жить."},
            {"id": "called-m3", "q": "Что можно и чего нельзя делать комитету ясности?",
             "a": "Задавать честные открытые вопросы, ответ на которые нельзя предугадать, и молчать. Никаких советов, никаких исправлений, и всё остаётся в тайне."},
        ]},
    },
}
for k in ("en", "ru"):
    LEARN[k].update({"toggle": {"before": "#toggle-slot", "className": "tog", "label": True},
                     "buttonClass": "btn", "note": {"after": "#standfirst"}})


# ------------------------------------------------------------------------------------------
# page
# ------------------------------------------------------------------------------------------
HEAD = """<!DOCTYPE html>
<html lang="en" data-lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<!-- lang-alt:start -->
<!-- lang-alt:end -->
<meta name="color-scheme" content="light dark">
<title data-ru="Призваны · цель, призвание и голос Бога">Called · purpose, calling and the voice of God</title>
<meta name="description" content="Purpose, calling, gifts, bloodlines and hearing God's voice in one place: thirteen approaches side by side, eight ways God speaks, a tool to weigh what you heard, what research measured, and twelve practices." data-ru-content="Цель, призвание, дары, род и слышание Божьего голоса в одном месте: тринадцать подходов рядом, восемь способов, которыми говорит Бог, инструмент, чтобы взвесить услышанное, что измерили исследования, и двенадцать практик.">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Crect width='64' height='64' rx='14' fill='%23121b6b'/%3E%3Cpath d='M18 46V22M28 46V16M38 46V26M48 46V20' stroke='%23f0b445' stroke-width='6' stroke-linecap='round'/%3E%3Ccircle cx='48' cy='46' r='5' fill='%23ff7650'/%3E%3C/svg%3E">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Golos+Text:wght@400..900&family=Piazzolla:ital,opsz,wght@0,8..30,300..900;1,8..30,300..900&family=Martian+Mono:wght@400;600&display=swap">
<script>try{var t=localStorage.getItem("esmrsky-theme");if(t==="light"||t==="dark")document.documentElement.setAttribute("data-theme",t)}catch(e){} try{if(localStorage.getItem("esmrsky-learn")==="off")document.documentElement.setAttribute("data-learn","off")}catch(e){}</script>
<link rel="stylesheet" href="/assets/learn-mode.css">
<link rel="stylesheet" href="/called/called.css">
</head>
<body>
"""

TOC = [("layers", "Layers", "Слои"), ("approaches", "Approaches", "Подходы"), ("voice", "His voice", "Голос"),
       ("gifts", "Gifts", "Дары"), ("research", "Research", "Наука"), ("practice", "Practices", "Практики"),
       ("wrong", "Pitfalls", "Ошибки"), ("library", "Library", "Библиотека")]


def topbar() -> str:
    toc = "".join(f'<a href="#{i}" data-ru="{A(r)}">{e}</a>' for i, e, r in TOC)
    return ('<header class="topbar"><a class="brand" href="/" data-ru-href="/ru/"><span class="brand-home">See Harder / </span>'
            + el("b", "Called", "Призваны") + "</a>"
            + f'<nav aria-label="Sections" data-ru-aria-label="Разделы"><div class="toc">{toc}</div>'
            + '<span id="toggle-slot"></span>'
            + '<button class="tog" type="button" id="themeToggle" aria-label="Switch light or dark" data-ru-aria-label="Светлая или тёмная тема">'
            + '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><circle cx="12" cy="12" r="8"/><path d="M12 4a8 8 0 0 0 0 16z" fill="currentColor"/></svg></button>'
            + '<div class="lang-switch" role="group" aria-label="Language" data-ru-aria-label="Язык">'
            + '<a class="lang-opt" href="/called/" data-ru-href="/called/" lang="en" hreflang="en" aria-current="page" data-ru-aria-current="false">EN</a>'
            + '<span class="lang-sep" aria-hidden="true">·</span>'
            + '<a class="lang-opt" href="/called/ru/" data-ru-href="/called/ru/" lang="ru" hreflang="ru" data-ru-aria-current="page">RU</a></div>'
            + "</nav></header>")


def hero() -> str:
    tiles = [
        ("#layers", "01", ("Who calls", "Кто зовёт"), ("Five layers, from Someone to this week", "Пять слоёв: от Того, Кто зовёт, до этой недели")),
        ("#approaches", "02", ("Ways of knowing", "Способы узнать"), ("Thirteen approaches, side by side", "Тринадцать подходов рядом")),
        ("#voice", "03", ("His voice", "Его голос"), ("How God speaks, and a tool to weigh it", "Как говорит Бог и инструмент, чтобы взвесить")),
        ("#practice", "06", ("Practice", "Практика"), ("Pick where you are, get a route", "Выбери, где ты, и получи маршрут")),
    ]
    t = "".join(f'<li><a href="{h}"><span class="n">{n}</span>' + el("b", *b) + el("span", *d, 'class="d"') + "</a></li>"
                for h, n, b, d in tiles)
    return ('<section class="hero"><div class="hero-in">'
            + el("p", "Purpose · calling · gifts · the voice of God", "Цель · призвание · дары · голос Бога", 'class="eyebrow" style="grid-column:1/-1"')
            + el("h1", 'Called<span class="dot">.</span>', 'Призваны<span class="dot">.</span>')
            + el("p", "Everything See Harder has explored about purpose, calling, gifts, bloodlines and hearing God, brought into one place: the different approaches side by side, what research actually measured, what is only someone’s reading, and practices you can start this week.",
                 "Всё, что собрано на See Harder о цели, призвании, дарах, роде и слышании Бога, в одном месте: разные подходы рядом, что исследования действительно измерили, что лишь чьё-то толкование, и практики, которые можно начать на этой неделе.",
                 'class="standfirst" id="standfirst"')
            + '<div class="etym">' + el("span", "One root", "Один корень", 'class="k"')
            + "<dl><dt>vox</dt>" + el("dd", "a voice", "голос") + "<dt>vocare</dt>" + el("dd", "to call", "звать")
            + "<dt>vocatio</dt>" + el("dd", "a summons, a calling", "призыв, призвание") + "</dl>"
            + el("p", "A vocation is a voice before it is a career: someone saying your name.",
                 "По-русски так же: призвание от «звать». Прежде чем стать делом жизни, оно уже чей-то голос, который зовёт тебя по имени.")
            + "</div>"
            + f'<ol class="hero-map">{t}</ol>'
            + "</div></section>")


def footer() -> str:
    return ('<footer class="foot"><div class="wrap">'
            + el("p", 'Part of <a href="/">See Harder</a>. Gathered from Given, Rendered, Twelve, the Convergence Atlases, The Same Fire, Firsthand, Spirit·Soul·Body, The Word, A Word in Season, Draw Near and The Thread, plus new research checked in December 2026. Each research card links the page it was checked against. Your answers in the weigher stay in this browser.',
                 'Часть <a href="/ru/">See Harder</a>. Собрано из «Дано», «Проявлено», «Двенадцати», атласов схождения, «Того же огня», «Из первых уст», «Дух·душа·тело», «Слова», «Слова вовремя», «Приблизьтесь» и «Нити», а также из нового исследования, проверенного в декабре 2026 года. Каждая карточка исследования ведёт на страницу, по которой её проверяли. Твои ответы на весах остаются в этом браузере.')
            + el("p", 'Scripture quotations marked NIV are taken from the Holy Bible, New International Version®, NIV®. Copyright © 1973, 1978, 1984, 2011 by <a href="https://www.biblica.com/permissions/" target="_blank" rel="noopener">Biblica, Inc.</a> Used by permission. All rights reserved worldwide.',
                 'Цитаты из Писания с пометкой NIV взяты из Holy Bible, New International Version®, NIV®. Copyright © 1973, 1978, 1984, 2011 <a href="https://www.biblica.com/permissions/" target="_blank" rel="noopener">Biblica, Inc.</a> Используется с разрешения. Все права защищены во всём мире. Русский текст Писания приводится по Новому русскому переводу (НРП®) © Biblica, Inc.® Используется по разрешению правообладателя.')
            + "</div></footer>")


def build() -> str:
    parts = [HEAD, topbar(), "<main>", hero(), section_layers(), section_approaches(), section_voice(),
             section_gifts(), section_research(), section_practice(), section_wrong(), section_library(), "</main>",
             footer()]
    parts.append('<script type="application/json" id="learn-data">' + json.dumps(LEARN["en"], ensure_ascii=False) + "</script>")
    parts.append('<script type="application/json" id="learn-data-ru">' + json.dumps(LEARN["ru"], ensure_ascii=False) + "</script>")
    parts.append('<script src="/assets/learn-mode.js"></script>')
    parts.append('<script src="/assets/scripture-popover.js"></script>')
    parts.append('<script>(function(){var S=window.EsmrskyScripture;if(S)S.init({key:"called",scan:".band p, .band li, .band dd, .band cite, .band .ref, .band h4",versions:["NIV","NASB","ESV","KJV","NLT"]});})();</script>')
    parts.append('<script src="/called/called.js"></script>')
    parts.append("</body>\n</html>\n")
    return "\n".join(parts)


if __name__ == "__main__":
    html = build()
    for bad in ("—",):
        en_only = html
        if bad in en_only:
            # Russian НРП quotations keep their own dashes; flag anything else.
            import re
            hits = [m.start() for m in re.finditer(bad, en_only)]
            print(f"note: {len(hits)} em dashes (expected only inside НРП quotes)")
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(html)
    print("wrote", OUT, len(html), "bytes")
