/* ==========================================================================
   LEARN MODE, shared by the studies. Off until the reader turns it on.

   HOW TO WRITE ONE (about six items a page, in both languages)

   What the reader meets, in order:
     1. one quiet line under the opening: "Want this to stick?"
     2. one guess, before the section that settles it
     3. three pauses, each after the part that answers it
     4. say it back, one case to try, one question to sit with, and a verse if
        the page turns on one
     5. the pauses and the case again, after 2, 7 and 30 days

   Rules for the words
     - The answer is already on the page. Never add a claim the page doesn't make.
     - One idea per question. Answer it in one to three short sentences.
     - Ask about the argument, not a number or a name.
     - Somebody who just read that part should usually get it.
     - A choice that misses must be something a real person would think. Say why
       each one misses, and never call it wrong.
     - "sit" has no answer. It is never graded, saved or brought back.
     - Say "you", plainly. No praise, no score, no "correct!".
     - Put a pause where everybody reads. If the full story is in a closed
       section, the pause goes after it, and the short version on the main path
       must be enough to answer it. Point "again" at the section.
     - Don't ask for a picture that is still on the screen.
     - Russian is written, not translated: same ids, same idea, easy words. Quote
       the Bible from the translation that page uses, word for word.
     - Ids are for good. Changing one forgets where every reader was.

   What goes in the page

   In <head>, after the page's styles (turns Learn mode on before first paint if
   the reader chose it, and holds the place of the return card):

     <link rel="stylesheet" href="/assets/learn-mode.css?v=2">
     <script>(function(r,p){r.setAttribute("data-learn","off");try{var s=localStorage,n=Date.now(),q,k;
     if(s.getItem("esmrsky-learn")==="on"){r.removeAttribute("data-learn");
     if(s.getItem("esmrsky-later")!==new Date().toDateString()){q=JSON.parse(s.getItem("esmrsky-review")||"{}");
     for(k in q)if(q[k].page===p&&q[k].due<=n)r.setAttribute("data-ln-due","")}}}catch(e){}
     if(location.hash==="#review")r.setAttribute("data-ln-due","open")})(document.documentElement,"PAGE")</script>

   At the top of <body>, where the return card opens:
     <div class="ln-review" id="review"></div>

   At the end, after the scripture reader and before the page's own script:
     <script type="application/json" id="learn-data">{ ... }</script>
     <script type="application/json" id="learn-data-ru">{ ... }</script>
     <script src="/assets/learn-mode.js?v=2"></script>   (raise v when these files change)

   The data ("v": 2 is what picks this format):

     { "v": 2, "page": "judgment", "title": "Judgment",
       "start": { "after": "#hero" },             where the one line and the guess go
       "toggle": { "before": "#themeBtn", "className": "theme-btn" },     optional, a
                                                  switch in the page's bar, only while on
       "guess": { "q": "", "options": ["", "", ""], "correct": 1, "a": "the reason",
                  "reveal": { "after": "#where-the-page-says-it" } },
       "checkpoints": [
         { "id": "jg-1", "type": "say", "after": "#x", "q": "", "a": "",
           "again": "#x", "againLabel": "Read her story" },
         { "id": "lp-3", "type": "order", "after": "#y", "q": "", "a": "",
           "options": ["first", "second", "third"] } ],       in the right order; shuffled here
       "close": {
         "after": "#last", "className": "band", "wrapClass": "shell", "headClass": "big",
         "say": "A friend asks ... What would you say?",
         "keyIdeas": ["", "", ""],                 three or four
         "case": { "id": "jg-c1", "q": "", "options": ["", "", ""], "correct": 0,
                   "why": ["why this one", "why not this one", "why not this one"] },
         "sit": "One question, no answer.",
         "plan": { "if": "the ache comes at night" } },       optional, habit pages
       "verse": { "ref": "John 7:24", "text": "", "version": "NIV" } }        optional

     "after", "before" and "in" (at the end of) take any selector.
     Put "className" on an item to give its card one of the page's own classes.

   What it keeps, on the reader's own device and nowhere else:
     esmrsky-learn    "on" or "off"
     esmrsky-review   per question: { page, step, due, lapses }. No words, ever, so
                      English and Russian share it.
     esmrsky-later    the day the reader said "Not now"
   The library home can say which studies have questions waiting: learn-waiting.js.
   "#review" on the end of the address opens the questions with nothing saved.

   The look is the page's: map its colors and type onto the --ln-* properties
   listed in learn-mode.css.

   --------------------------------------------------------------------------
   THE OLDER FORMAT (no "v"), for the pages that have not been moved yet
   --------------------------------------------------------------------------
   A page opts in with one inline block of data:

     <script type="application/json" id="learn-data">{ … }</script>
     <script src="/assets/learn-mode.js"></script>   (after the page's markup,
                                                       before its own script)

   The script adds the graduation-cap switch to the page's bar, puts each
   checkpoint at the end of the section it names, and builds the "close it and
   explain it" block. Load it synchronously: the checkpoints have to be in the
   page before the page's own script measures sections.

   Data:
     page, title, url           what the AI grading prompt names
     toggle  { before, className, label }   where the switch goes, which of
             the page's own button classes it wears, and whether its word shows
     buttonClass                the page's own class for plain buttons
     note    { after }          the "learn mode is on/off" line
     checkpoints [{ id, in, q, a, deep }]   `in` is a section; the checkpoint
             goes at the end of its .wrap. `after` (any selector) works instead.
             `deep: true` labels it "A deeper question" and leaves it out of
             the count.
     close   { after, wrapClass, keyIdeas: [], mixed: [{ id, q, a }] }
     apostrophe  "'" on a page set with straight apostrophes (default ’)

   Russian: on a page built with <html data-lang="ru"> (tools/build-ru.py) the
   switch, labels and prompt read in Russian, and the data comes from a second
   block, <script type="application/json" id="learn-data-ru">, when the page has
   one (same shape, Russian text). Everywhere else nothing changes.

   These pages are on until the reader turns them off. The choice is the same
   esmrsky-learn. Everything works without storage.
   ========================================================================== */
(function () {
  "use strict";
  var d = document, root = d.documentElement, KEY = "esmrsky-learn";
  var RU = root.getAttribute("data-lang") === "ru";
  var t = function (en, ru) { return RU ? ru : en; };
  var src = (RU && d.getElementById("learn-data-ru")) || d.getElementById("learn-data");
  if (!src) return;
  var D;
  try { D = JSON.parse(src.textContent); } catch (e) { return; }
  forgetWords();

  var load = function () { try { return localStorage.getItem(KEY); } catch (e) { return null; } };
  var save = function (v) { try { localStorage.setItem(KEY, v); } catch (e) {} };
  var $ = function (s, r) { return (r || d).querySelector(s); };
  var $$ = function (s, r) { return [].slice.call((r || d).querySelectorAll(s)); };
  function esc(s) { return String(s == null ? "" : s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }
  function el(html) { var t = d.createElement("template"); t.innerHTML = html.trim(); return t.content.firstElementChild; }
  function placeAfter(node, sel) {
    var ref = sel && $(sel);
    if (!ref) return false;
    ref.parentNode.insertBefore(node, ref.nextSibling);
    return true;
  }
  function placeIn(node, sel) {
    var sec = sel && $(sel);
    if (!sec) return false;
    var host = $(":scope > .wrap", sec) || sec;
    host.appendChild(node);
    return true;
  }

  var CAP = '<svg class="lm-cap" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M2 9.5 12 4.5l10 5-10 5z"/><path d="M6 11.5v4.6c0 1.5 2.7 2.9 6 2.9s6-1.4 6-2.9v-4.6"/><path d="M22 9.5v5.5"/></svg>';
  if (D.v === 2) { study(); return; }

  var btnClass = D.buttonClass || "";
  var A = D.apostrophe || "\u2019";
  /* A checkpoint marked "deep" sits inside folded detail (a page's Go deeper).
     It is labeled on its own and left out of the count, so a reader who never
     opens the detail still sees "1 of N" through N with no gaps. */
  var total = (D.checkpoints || []).filter(function (c) { return !c.deep; }).length;

  /* ---- checkpoints -------------------------------------------------------- */
  function checkpoint(c, label) {
    return el(
      '<aside class="lm-cp esv-skip" data-cp="' + esc(c.id) + '" aria-label="' + esc(label) + '">' +
        '<p class="lm-head">' + CAP + '<span>' + esc(label) + '</span></p>' +
        '<p class="lm-q" id="lm-q-' + esc(c.id) + '">' + esc(c.q) + '</p>' +
        '<textarea class="lm-a" rows="2" aria-labelledby="lm-q-' + esc(c.id) + '" placeholder="' + t("Your answer. Saying it in your head counts.", "Твой ответ. Ответить про себя тоже считается.") + '"></textarea>' +
        '<div class="lm-row"><button class="lm-btn ' + esc(btnClass) + '" type="button" data-lm-reveal>' + t("I" + A + "ve answered. Show me.", "Ответ готов. Покажи") + '</button></div>' +
        '<div class="lm-ans" tabindex="-1" hidden><p class="lm-k">' + t("The page" + A + "s answer", "Ответ страницы") + '</p><p>' + esc(c.a) + '</p></div>' +
      '</aside>'
    );
  }
  var k = 0;
  (D.checkpoints || []).forEach(function (c) {
    var node = checkpoint(c, c.deep ? t("A deeper question", "Вопрос поглубже") : t("Checkpoint ", "Вопрос ") + (++k) + t(" of ", " из ") + total);
    if (!placeIn(node, c["in"])) placeAfter(node, c.after);
  });

  /* ---- the note under the opening ---------------------------------------- */
  if (D.note) {
    placeAfter(el(
      '<p class="lm-note" role="note">' + CAP +
        '<span class="lm-on">' + t('<b>Learn mode is on.</b> ' + total + ' questions will ask before they tell, and the end has a place to explain the page from memory. Answer first, even in your head, then reveal. Turn it off with the cap at the top.',
          '<b>Режим учёбы включён.</b> Вопросов на странице: ' + total + '. Они спрашивают раньше, чем рассказывают, а в конце можно пересказать страницу по памяти. Сначала ответь, хотя бы про себя, потом открывай ответ. Выключить режим можно шапочкой вверху.') + '</span>' +
        '<span class="lm-off">' + t('<b>Learn mode is off.</b> The page reads straight through. Tap the cap at the top to bring the questions back.',
          '<b>Режим учёбы выключен.</b> Страница читается подряд. Нажми на шапочку вверху, чтобы вернуть вопросы.') + '</span>' +
      '</p>'
    ), D.note.after);
  }

  /* ---- close it and explain it ------------------------------------------- */
  var C = D.close;
  if (C) {
    var url = D.url || location.href.split("#")[0];
    var ideas = (C.keyIdeas || []).map(function (t) {
      return '<li><label><input type="checkbox"> <span>' + esc(t) + '</span></label></li>';
    }).join("");
    var box = el(
      '<section class="lm-close esv-skip" id="learn-close" aria-labelledby="lm-close-h">' +
        '<div class="' + esc(C.wrapClass || "") + ' lm-close-in">' +
          '<p class="lm-head">' + CAP + '<span>' + t('Learn mode', 'Режим учёбы') + '</span></p>' +
          '<h2 id="lm-close-h">' + t('Now close it and explain it', 'А теперь закрой и перескажи') + '</h2>' +
          '<p class="lm-lede">' + t('Don' + A + 't scroll up. In three or four sentences, write what you' + A + 'd tell a friend about this page. Then compare it with the page' + A + 's version.',
            'Не листай наверх. Напиши в трёх-четырёх предложениях, как объяснить эту страницу другу. Потом сравни со страницей.') + '</p>' +
          '<div class="lm-panel">' +
            '<label class="lm-k" for="lm-recall">' + t('From memory', 'По памяти') + '</label>' +
            '<textarea class="lm-recall" id="lm-recall" placeholder="' + t('The main idea is…', 'Главная мысль в том, что…') + '"></textarea>' +
            '<div class="lm-row"><button class="lm-btn ' + esc(btnClass) + '" type="button" data-lm-compare>' + t('Compare with the page', 'Сравнить со страницей') + '</button></div>' +
            '<div class="lm-compare" tabindex="-1" hidden>' +
              '<p>' + t('<b>Tick the ones you had</b>, even in other words.', '<b>Отметь то, что у тебя было</b>, пусть и другими словами.') + '</p>' +
              '<ul class="lm-ideas">' + ideas + '</ul>' +
              '<p class="lm-score" aria-live="polite"></p>' +
              '<p class="lm-k">' + t('Or have an AI grade it', 'Или попроси ИИ оценить') + '</p>' +
              '<pre class="lm-prompt" id="lm-prompt"></pre>' +
              '<div class="lm-row"><button class="lm-btn ' + esc(btnClass) + '" type="button" data-lm-copy>' + t('Copy the prompt', 'Скопировать запрос') + '</button><span class="lm-copied" aria-live="polite"></span></div>' +
            '</div>' +
          '</div>' +
          ((C.mixed || []).length ? t('<h3 class="lm-sub">Two that cross the sections</h3><p class="lm-lede">These join ideas from different parts of the page. They are harder on purpose.</p>',
            '<h3 class="lm-sub">Два вопроса на стыке разделов</h3><p class="lm-lede">Они связывают мысли из разных частей страницы, поэтому нарочно сложнее.</p>') : '') +
        '</div>' +
      '</section>'
    );
    var inner = $(".lm-close-in", box);
    (C.mixed || []).forEach(function (c, i) {
      inner.appendChild(checkpoint(c, t("Across the page ", "На стыке разделов ") + (i + 1) + t(" of ", " из ") + C.mixed.length));
    });
    if (placeAfter(box, C.after)) {
      var recall = $("#lm-recall", box), prompt = $("#lm-prompt", box);
      var promptText = function () {
        var mine = recall.value.trim();
        if (RU) return "Вот мой пересказ страницы «" + (D.title || d.title) + "» (" + url + "), написанный по памяти. " +
          "Оцени его только по этой странице. Перечисли главные мысли, которые в нём есть, те, что пропущены, и то, что в нём неверно. " +
          "Потом задай мне один вопрос о пропущенной мысли.\n\nМой пересказ:\n" + (mine || "[вставь его сюда]");
        return "Here is my summary of the page “" + (D.title || d.title) + "” at " + url + ", written from memory. " +
          "Grade it against the page only. List the main ideas I captured, the ones I missed, and anything I got wrong. " +
          "Then ask me one question about the idea I missed.\n\nMy summary:\n" + (mine || "[paste it here]");
      };
      var syncPrompt = function () { prompt.textContent = promptText(); };
      syncPrompt();
      recall.addEventListener("input", syncPrompt);

      $("[data-lm-compare]", box).addEventListener("click", function () {
        var cmp = $(".lm-compare", box);
        cmp.hidden = false;
        this.hidden = true;
        cmp.focus({ preventScroll: true });
      });
      var boxes = $$(".lm-ideas input", box), score = $(".lm-score", box);
      boxes.forEach(function (b) {
        b.addEventListener("change", function () {
          var n = boxes.filter(function (x) { return x.checked; }).length;
          score.textContent = !n ? "" : RU
            ? "У тебя " + n + " из " + boxes.length + "." + (n === boxes.length ? " Всё." : " К пропущенному и стоит вернуться.")
            : "You had " + n + " of " + boxes.length + "." + (n === boxes.length ? " All of it." : " The ones you missed are the ones to come back to.");
        });
      });
      var copied = $(".lm-copied", box);
      $("[data-lm-copy]", box).addEventListener("click", function () {
        var text = promptText();
        var done = function () { copied.textContent = t("Copied", "Скопировано"); setTimeout(function () { copied.textContent = ""; }, 2200); };
        var fallback = function () {
          var ta = d.createElement("textarea");
          ta.value = text; ta.setAttribute("aria-hidden", "true");
          ta.style.cssText = "position:fixed;top:0;left:0;opacity:0";
          d.body.appendChild(ta); ta.select();
          try { d.execCommand("copy"); } catch (e) {}
          d.body.removeChild(ta); done();
        };
        if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(text).then(done, fallback);
        else fallback();
      });
    }
  }

  /* ---- reveal ------------------------------------------------------------- */
  d.addEventListener("click", function (e) {
    var b = e.target.closest && e.target.closest("[data-lm-reveal]");
    if (!b) return;
    var cp = b.closest(".lm-cp"), ans = $(".lm-ans", cp);
    /* ease the checkpoint to its new height, then fade the answer in, instead
       of snapping (reduced motion: snap) */
    var from = cp.getBoundingClientRect().height;
    ans.hidden = false;
    b.parentNode.hidden = true;
    cp.classList.add("is-open");
    if (cp.animate && !matchMedia("(prefers-reduced-motion: reduce)").matches) {
      var to = cp.getBoundingClientRect().height;
      cp.style.overflow = "hidden"; cp.style.boxSizing = "border-box";
      cp.animate({ height: [from + "px", to + "px"] }, { duration: 340, easing: "cubic-bezier(.22,.68,.28,1)" })
        .onfinish = function () { cp.style.overflow = ""; cp.style.boxSizing = ""; };
      ans.animate({ opacity: [0, 1] }, { duration: 300, delay: 80, easing: "ease", fill: "backwards" });
    }
    ans.focus({ preventScroll: true });
  });

  /* ---- the switch --------------------------------------------------------- */
  var T = D.toggle || {};
  var tog = el(
    '<button class="lm-toggle ' + esc(T.className || "") + '" type="button" aria-pressed="true" aria-label="' + t('Learn mode', 'Режим учёбы') + '" title="' + t('Learn mode: questions that ask before they tell', 'Режим учёбы: вопросы, которые спрашивают раньше, чем рассказывают') + '">' +
      CAP + (T.label ? '<span class="lm-lab">' + t('Learn', 'Учёба') + '</span>' : '') +
    '</button>'
  );
  var before = T.before && $(T.before);
  if (before) before.parentNode.insertBefore(tog, before);
  else { tog.classList.add("lm-float"); d.body.appendChild(tog); }

  function set(on) {
    if (on) root.removeAttribute("data-learn"); else root.setAttribute("data-learn", "off");
    tog.setAttribute("aria-pressed", on ? "true" : "false");
  }
  set(load() !== "off");
  tog.addEventListener("click", function () {
    var on = root.getAttribute("data-learn") === "off";
    set(on);
    save(on ? "on" : "off");
  });

  /* ======================================================================
     The current format ("v": 2)
     ====================================================================== */

  /* Older entries kept the question and the answer as text. Keep the dates,
     drop the words. */
  function forgetWords() {
    try {
      var q = JSON.parse(localStorage.getItem("esmrsky-review") || "{}"), dirty = false;
      Object.keys(q).forEach(function (id) {
        if (q[id] && ("q" in q[id] || "a" in q[id])) { delete q[id].q; delete q[id].a; dirty = true; }
      });
      if (dirty) localStorage.setItem("esmrsky-review", JSON.stringify(q));
    } catch (e) {}
  }

  function study() {
    var QUEUE = "esmrsky-review", LATER = "esmrsky-later", STEPS = [2, 7, 30], MOST = 5;
    var PAGE = D.page, points = D.checkpoints || [], close = D.close || {};
    var EASE = "cubic-bezier(.23,1,.32,1)";
    var still = function () { return matchMedia("(prefers-reduced-motion: reduce)").matches; };
    var phone = matchMedia("(pointer: coarse) and (max-width: 600px)").matches;
    var uid = 0, A2 = D.apostrophe || "\u2019";
    var CHECK = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><path d="m5.5 12.5 4.3 4.3 8.7-9.3"/></svg>';

    /* ---- what is kept --------------------------------------------------- */
    var keeps = (function () {
      try { localStorage.setItem("esmrsky-try", "1"); localStorage.removeItem("esmrsky-try"); return true; } catch (e) { return false; }
    })();
    var memory = {};              // stands in for this visit when storage is blocked
    function queue() {
      if (!keeps) return memory;
      try { var q = JSON.parse(localStorage.getItem(QUEUE) || "{}"); return q && typeof q === "object" ? q : {}; } catch (e) { return {}; }
    }
    function store(id, entry) {
      var q = queue(); q[id] = entry;
      if (keeps) try { localStorage.setItem(QUEUE, JSON.stringify(q)); } catch (e) { keeps = false; memory = q; }
    }
    /* days are counted from midnight, so a reminder at any hour finds them ready */
    function day(n) { var x = new Date(); return new Date(x.getFullYear(), x.getMonth(), x.getDate() + n).getTime(); }
    function due(e) { return !!e && typeof e.due === "number" && e.due <= Date.now(); }

    /* Had it: one step on (2, 7, 30 days, then done). Not yet: one step back,
       and again in 2 days. Changing the answer in the same visit starts over
       from where the question was before. */
    var before = {};
    function grade(id, had, review) {
      if (!(id in before)) before[id] = queue()[id] || null;
      var was = before[id], e;
      if (!was) {
        e = review && had ? { page: PAGE, step: 1, due: day(STEPS[1]), lapses: 0 }
          : { page: PAGE, step: 0, due: day(STEPS[0]), lapses: had ? 0 : 1 };
      } else if (had) {
        var next = was.step + 1;
        if (!due(was)) e = was;                       // early, or already done: the date stands
        else if (next >= STEPS.length) e = { page: PAGE, step: STEPS.length, lapses: was.lapses || 0 };
        else e = { page: PAGE, step: next, due: day(STEPS[next]), lapses: was.lapses || 0 };
      } else {
        e = { page: PAGE, step: Math.max(0, Math.min(was.step, STEPS.length - 1) - 1), due: day(STEPS[0]), lapses: (was.lapses || 0) + 1 };
      }
      store(id, e);
      return e;
    }

    function many(n, one, few, lots) {
      var a = n % 10, b = n % 100;
      return n + " " + (a === 1 && b !== 11 ? one : a > 1 && a < 5 && (b < 12 || b > 14) ? few : lots);
    }
    function when(e) {
      if (typeof e.due !== "number") return "";
      var n = Math.max(1, Math.round((e.due - day(0)) / 864e5));
      return n === 1 ? t("tomorrow", "завтра") : t("in " + n + " days", "через " + many(n, "день", "дня", "дней"));
    }
    function date(ms) { return new Date(ms).toLocaleDateString(RU ? "ru-RU" : "en-US", { month: "long", day: "numeric" }); }
    function told(e, had) {
      if (!keeps) return had ? t("Good.", "Хорошо.") : t("No rush.", "Не беда.");
      if (e.step >= STEPS.length) return t("You know this one. It won" + A2 + "t come back.", "Это ты знаешь. Больше не вернётся.");
      return (had ? "" : t("No rush. ", "Не беда. ")) + t("It comes back ", "Вернётся ") + when(e) + ".";
    }

    /* ---- small moves ---------------------------------------------------- */
    /* One height change, and what is new fades in. Nothing else moves. */
    function ease(box, change, fresh) {
      if (still() || !box.animate || !box.isConnected) { change(); return; }
      var from = box.getBoundingClientRect().height;
      change();
      var to = box.getBoundingClientRect().height;
      if (Math.abs(to - from) > 1) {
        box.style.overflow = "clip";
        box.animate({ height: [from + "px", to + "px"] }, { duration: 360, easing: EASE }).onfinish = function () { box.style.overflow = ""; };
      }
      [].concat(fresh || []).forEach(function (n) {
        if (n) n.animate({ opacity: [0, 1] }, { duration: 320, delay: 60, easing: "ease", fill: "backwards" });
      });
    }
    /* Turning it on or off adds or takes cards above the reader. Hold the line
       they are on. */
    function hold(change) {
      var y = innerHeight * .4, mark = null;
      (d.elementsFromPoint ? d.elementsFromPoint(innerWidth / 2, y) : []).some(function (n) {
        if (n === root || n === d.body || n.closest("[class*='ln-']") || n.getBoundingClientRect().height > innerHeight * 1.5) return false;
        var p = getComputedStyle(n).position;
        if (p === "fixed" || p === "sticky") return false;
        mark = n; return true;
      });
      var at = mark && mark.getBoundingClientRect().top;
      root.style.overflowAnchor = "none";
      change();
      if (mark && mark.getClientRects().length) {
        var moved = mark.getBoundingClientRect().top - at;
        if (Math.abs(moved) > 1) scrollTo({ top: scrollY + moved, behavior: "instant" });
      }
      root.style.overflowAnchor = "";
    }
    function place(node, where) {
      var ref, w = where || {};
      try {
        if (w.after && (ref = $(w.after))) { ref.parentNode.insertBefore(node, ref.nextSibling); return true; }
        if (w.before && (ref = $(w.before))) { ref.parentNode.insertBefore(node, ref); return true; }
        if (w["in"] && (ref = $(w["in"]))) { ref.appendChild(node); return true; }
      } catch (e) {}
      return false;
    }
    /* Bible references in an answer open in the page's own verse reader. */
    function verses(node) {
      var go = function () { var R = window.EsmrskyScripture; if (R && R.linkTextNodes && R.getVersion && R.getVersion()) R.linkTextNodes(node); };
      if (d.readyState === "loading") d.addEventListener("DOMContentLoaded", go); else go();
    }

    /* ---- one question, wherever it is asked ------------------------------ */
    /* o: label, review (on a return visit), last (one more try), asked (already
       answered on an earlier visit), then(had) */
    function ask(c, o) {
      var id = "ln-" + (++uid), type = c.type || (c.options ? "choose" : "say");
      var card = el('<div class="ln-card ' + esc(c.className || "") + '" role="group" aria-labelledby="' + id + '" data-ln="' + esc(c.id) + '">' +
        '<p class="ln-label">' + esc(o.label) + '</p><p class="ln-q" id="' + id + '">' + esc(c.q) + '</p><div class="ln-body"></div></div>');
      var body = $(".ln-body", card);
      var said = el('<p class="ln-said" aria-live="polite"></p>');
      var back = c.again && !o.last ? el('<p class="ln-foot"><a class="ln-link" href="' + esc(c.again) + '">' + esc(c.againLabel || t("Read that part again", "Перечитать это место")) + '</a></p>') : null;
      var say = function (text) { said.textContent = text; if (text && !still() && said.animate) said.animate({ opacity: [0, 1] }, { duration: 260, easing: "ease" }); };
      var mark = function (had) {
        var e = grade(c.id, had, o.review);
        say(told(e, had));
        if (o.then) o.then(had);
      };

      if (type === "choose") {
        said.textContent = o.asked || t("Pick one.", "Выбери что-то одно.");
        choices(c, body, mark);
        body.appendChild(said);
      }
      else {
        var ans = el('<div class="ln-ans" tabindex="-1" hidden><p>' + esc(c.a) + '</p></div>');
        var row = el('<div class="ln-row"></div>');
        var show = el('<button type="button" class="ln-btn is-main">' + t("Show the answer", "Показать ответ") + '</button>');
        var rate = ['<button type="button" class="ln-btn" aria-pressed="false">' + t("I had it", "Получилось") + '</button>', '<button type="button" class="ln-btn" aria-pressed="false">' + t("Not yet", "Пока нет") + '</button>'].map(el);
        var open = function () {
          ease(card, function () {
            ans.hidden = false; show.remove();
            row.hidden = !!(o.asked || o.last);
            if (!row.hidden) {
              rate.forEach(function (b) { row.appendChild(b); });
              said.textContent = t("Did you have it?", "Получилось ответить?");
              body.insertBefore(said, row);
            }
            if (back) body.appendChild(back);
          }, [ans, said, back].concat(rate));
          ans.focus({ preventScroll: true });
        };
        rate.forEach(function (b, i) {
          b.addEventListener("click", function () {
            rate.forEach(function (x) { x.setAttribute("aria-pressed", x === b ? "true" : "false"); });
            mark(i === 0);
          });
        });
        var line = type === "order" ? inOrder(c, open) : null;
        show.addEventListener("click", function () { if (line) line.settle(); open(); });
        if (line) body.appendChild(line);
        else if (!o.asked) body.appendChild(field(id));
        row.appendChild(show);
        if (o.asked) { said.textContent = o.asked; body.appendChild(said); }
        body.appendChild(ans); body.appendChild(row);
        verses(ans);
      }
      return card;
    }

    function field(label) {
      var f = el('<textarea class="ln-field" rows="1" aria-labelledby="' + label + '" placeholder="' + t("Say it in your head, or type it here", "Ответь про себя или напиши здесь") + '"></textarea>');
      if (!(window.CSS && CSS.supports && CSS.supports("field-sizing", "content")))
        f.addEventListener("input", function () { f.style.height = "auto"; f.style.height = f.scrollHeight + "px"; });
      return f;
    }

    function choices(c, body, mark) {
      var list = el('<ul class="ln-opts"></ul>'), picked = false;
      (c.options || []).forEach(function (text, i) {
        var li = el('<li><button type="button" class="ln-opt"><span class="ln-dot" aria-hidden="true"></span><span class="ln-t">' + esc(text) + '</span></button><p class="ln-why" hidden>' + esc((c.why || [])[i] || "") + '</p></li>');
        verses($(".ln-why", li));
        $("button", li).addEventListener("click", function () {
          if (picked) return;
          picked = true;
          ease(list, function () {
            list.classList.add("is-done");
            $$("li", list).forEach(function (x, j) {
              $(".ln-why", x).hidden = false;
              $("button", x).setAttribute("aria-disabled", "true");
              if (j === i) { x.classList.add("is-mine"); $("button", x).appendChild(el('<span class="ln-tag">' + t("Your pick", "Твой выбор") + '</span>')); }
              if (j === c.correct) { x.classList.add("is-it"); $(".ln-dot", x).innerHTML = CHECK; $(".ln-t", x).appendChild(el('<span class="ln-sr"> ' + t("(the answer)", "(это ответ)") + '</span>')); }
            });
          }, $$(".ln-why", list));
          mark(i === c.correct);
        });
        list.appendChild(li);
      });
      body.appendChild(list);
    }

    /* Tap them in order; tap one again to take it back. The last tap glides the
       list into the right order and opens the answer. */
    function inOrder(c, open) {
      var n = c.options.length, at = [], done = false, items = [];
      var box = el('<div><p class="ln-hint">' + t("Tap them in order.", "Нажимай по порядку.") + '</p><ol class="ln-opts ln-order"></ol></div>'), list = $("ol", box);
      var mix = c.options.map(function (x, i) { return i; });
      do {
        for (var i = n - 1; i > 0; i--) { var r = Math.floor(Math.random() * (i + 1)), x = mix[i]; mix[i] = mix[r]; mix[r] = x; }
      } while (n > 1 && mix[0] === 0);
      mix.forEach(function (k) {
        var li = items[k] = el('<li><button type="button" class="ln-opt"><span class="ln-dot is-num"></span><span class="ln-t">' + esc(c.options[k]) + '</span></button></li>');
        list.appendChild(li);
        $("button", li).addEventListener("click", function () {
          if (done) return;
          var was = at.indexOf(k);
          if (was > -1) at.splice(was, 1); else at.push(k);
          items.forEach(function (m, j) {
            var p = at.indexOf(j);
            $(".ln-dot", m).textContent = p > -1 ? p + 1 : "";
            m.classList.toggle("is-set", p > -1);
          });
          if (at.length === n) { done = true; setTimeout(function () { box.settle(); open(); }, still() ? 0 : 420); }
        });
      });
      box.settle = function () {
        done = true;
        var from = items.map(function (m) { return m.getBoundingClientRect().top; });
        items.forEach(function (m, k) {
          var mine = at.indexOf(k), b = $("button", m);
          list.appendChild(m);
          m.classList.add("is-set");
          b.setAttribute("aria-disabled", "true");
          $(".ln-dot", m).textContent = k + 1;
          if (mine > -1 && mine !== k) b.appendChild(el('<span class="ln-tag">' + t("You had ", "У тебя ") + (mine + 1) + '</span>'));
        });
        if (!still()) items.forEach(function (m, k) {
          var by = from[k] - m.getBoundingClientRect().top;
          if (by && m.animate) m.animate({ transform: ["translateY(" + by + "px)", "none"] }, { duration: 420, easing: EASE });
        });
      };
      return box;
    }

    /* ---- the switch ------------------------------------------------------ */
    var bar = null;
    function isOn() { return root.getAttribute("data-learn") !== "off"; }
    function turn(on) {
      if (on) root.removeAttribute("data-learn"); else root.setAttribute("data-learn", "off");
      save(on ? "on" : "off");
    }
    if (D.toggle) {
      bar = el('<button type="button" class="ln-toggle ' + esc(D.toggle.className || "") + '" aria-label="' + t("Turn Learn mode off", "Выключить режим учёбы") + '">' + CAP + '<span>' + t("Learn", "Учёба") + '</span></button>');
      place(bar, D.toggle);
      bar.addEventListener("click", function () { hold(function () { turn(false); }); });
    }

    /* ---- the one line, and the guess ------------------------------------- */
    var begun = Object.keys(queue()).some(function (k) { return queue()[k] && queue()[k].page === PAGE; });
    var start = el('<div class="ln-start">' +
      '<p class="ln-line ln-is-off">' + CAP + '<span>' + t("Want this to stick?", "Хочешь это запомнить?") + ' <button type="button" class="ln-link">' + t("Turn on Learn mode", "Включи режим учёбы") + '</button>. <span>' + t("A few extra minutes.", "Ещё несколько минут.") + '</span></span></p>' +
      '<div class="ln-is-on" tabindex="-1"><p class="ln-line">' + CAP + '<span>' + t("Learn mode is on.", "Режим учёбы включён.") + ' <button type="button" class="ln-link">' + t("Turn it off", "Выключить") + '</button></span></p></div>' +
      '</div>');
    var onBox = $(".ln-is-on", start);
    $(".ln-is-off button", start).addEventListener("click", function () {
      ease(start, function () { turn(true); }, onBox);
      onBox.focus({ preventScroll: true });
    });
    $("button", onBox).addEventListener("click", function () {
      ease(start, function () { turn(false); });
      $(".ln-is-off button", start).focus({ preventScroll: true });
    });
    place(start, D.start);

    var G = D.guess;
    if (G && !begun) {
      var gid = "ln-" + (++uid), hint = t("A guess is enough.", "Достаточно просто угадать.");
      var gcard = el('<div class="ln-card ln-guess ' + esc(G.className || "") + '" role="group" aria-labelledby="' + gid + '"><p class="ln-label">' + t("Before you read", "Перед чтением") + '</p><p class="ln-q" id="' + gid + '">' + esc(G.q) + '</p><ul class="ln-opts"></ul><p class="ln-hint" aria-live="polite">' + hint + '</p></div>');
      var told2 = el('<div class="ln-told" hidden><p><b></b> <span>' + esc(G.a) + '</span></p></div>');
      G.options.forEach(function (text, i) {
        var li = el('<li><button type="button" class="ln-opt" aria-pressed="false"><span class="ln-dot" aria-hidden="true"></span><span class="ln-t">' + esc(text) + '</span></button></li>');
        $("button", li).addEventListener("click", function () {
          $$(".ln-opt", gcard).forEach(function (b, j) { b.setAttribute("aria-pressed", i === j ? "true" : "false"); });
          $(".ln-hint", gcard).textContent = t("You" + A2 + "ll see as you read.", "Ответ встретится по ходу чтения.");
          $("b", told2).textContent = t("You guessed: ", "Твоя догадка: ") + text.charAt(0).toLowerCase() + text.slice(1) + ".";
          told2.hidden = false;
        });
        $(".ln-opts", gcard).appendChild(li);
      });
      verses(told2);
      onBox.appendChild(gcard);
      place(told2, G.reveal);
    }

    /* ---- the pauses ------------------------------------------------------- */
    var missed = [], tries = {};
    function earlier(c) {
      var e = queue()[c.id];
      if (!e || due(e)) return "";
      return typeof e.due === "number" ? t("Answered. It comes back ", "Отвечено. Вернётся ") + date(e.due) + "." : t("Answered, and you know it.", "Это ты уже знаешь.");
    }
    points.forEach(function (c, i) {
      var node = ask(c, {
        label: t("Pause " + (i + 1) + " of " + points.length, "Пауза " + (i + 1) + " из " + points.length),
        asked: earlier(c),
        then: function (had) {
          missed = missed.filter(function (x) { return x !== c; });
          if (!had) missed.push(c);
          finish();
        }
      });
      node.classList.add("ln-pause");
      place(node, c);
    });

    /* ---- the ending ------------------------------------------------------- */
    var end = null;
    if (close.after || close["in"] || close.before) {
      end = el('<section class="ln-end ' + esc(close.className || "") + '" aria-labelledby="ln-end-h"><div class="' + esc(close.wrapClass || "") + '">' +
        '<h2 class="' + esc(close.headClass || "") + '" id="ln-end-h">' + t("Before you go", "Напоследок") + '</h2></div></section>');
      var host = end.firstChild;

      /* say it back */
      if (close.say) {
        var sid = "ln-" + (++uid);
        var sb = el('<div class="ln-card" role="group" aria-labelledby="' + sid + '"><p class="ln-label">' + t("Say it back", "Перескажи своими словами") + '</p><p class="ln-q" id="' + sid + '">' + esc(close.say) + '</p><div class="ln-body"></div></div>');
        var ib = $(".ln-body", sb), show = el('<button type="button" class="ln-btn is-main">' + t("Show the main ideas", "Показать главные мысли") + '</button>');
        var ideas = el('<div class="ln-ideas" tabindex="-1" hidden><p class="ln-hint" aria-live="polite">' + t("Tap the ones you had.", "Отметь то, что у тебя было.") + '</p><ul class="ln-opts"></ul></div>');
        (close.keyIdeas || []).forEach(function (text) {
          var li = el('<li><button type="button" class="ln-opt" aria-pressed="false"><span class="ln-dot is-check" aria-hidden="true">' + CHECK + '</span><span class="ln-t">' + esc(text) + '</span></button></li>');
          $("button", li).addEventListener("click", function () {
            this.setAttribute("aria-pressed", this.getAttribute("aria-pressed") === "true" ? "false" : "true");
            var all = $$(".ln-opt", ideas), n = all.filter(function (b) { return b.getAttribute("aria-pressed") === "true"; }).length;
            $(".ln-hint", ideas).textContent = !n ? t("Tap the ones you had.", "Отметь то, что у тебя было.")
              : n < all.length ? t("The rest are worth another look.", "К остальным стоит вернуться.") : t("That" + A2 + "s all of it.", "Это всё главное.");
          });
          $("ul", ideas).appendChild(li);
        });
        show.addEventListener("click", function () {
          ease(sb, function () { ideas.hidden = false; row.remove(); }, ideas);
          ideas.focus({ preventScroll: true });
        });
        var row = el('<div class="ln-row"></div>'); row.appendChild(show);
        ib.appendChild(field(sid)); ib.appendChild(row); ib.appendChild(ideas);
        host.appendChild(sb);
      }

      /* one case */
      if (close["case"]) host.appendChild(ask(close["case"], { label: t("Try it", "Попробуй на примере"), asked: earlier(close["case"]), then: function () { finish(); } }));

      /* one question with no answer */
      if (close.sit) {
        var sit = el('<div class="ln-card ln-sit"><p class="ln-label">' + t("Sit with it", "Побудь с этим") + '</p><p class="ln-q">' + esc(close.sit) + '</p><p class="ln-hint">' + t("No answer needed.", "Отвечать не нужно.") + '</p></div>');
        if (close.plan) sit.appendChild(plan(close.plan));
        host.appendChild(sit);
      }
      if (D.verse) host.appendChild(verseCard(D.verse));
      var fin = el('<div class="ln-card ln-fin"></div>');
      host.appendChild(fin);
      place(end, close);
    }

    /* "If ___ happens, I will ___" */
    function plan(p) {
      var box = el('<div class="ln-plan"><button type="button" class="ln-link" aria-expanded="false">' + t("Make a small plan", "Составить маленький план") + '</button><div class="ln-plan-in" hidden>' +
        '<label><span>' + t("If", "Если") + '</span><input class="ln-field" type="text" autocomplete="off" value="' + esc(p["if"] || "") + '"></label>' +
        '<label><span>' + t("I will", "я") + '</span><input class="ln-field" type="text" autocomplete="off" placeholder="' + esc(p.then || "") + '"></label>' +
        '<div class="ln-row"><button type="button" class="ln-btn">' + t("Copy it", "Скопировать") + '</button><p class="ln-said" aria-live="polite">' + t("It isn" + A2 + "t saved here.", "Здесь он не сохраняется.") + '</p></div></div></div>');
      var inn = $(".ln-plan-in", box), head = $("button", box), f = $$("input", box);
      head.addEventListener("click", function () {
        var open = inn.hidden;
        head.setAttribute("aria-expanded", open ? "true" : "false");
        ease(box, function () { inn.hidden = !open; }, open ? inn : null);
      });
      $(".ln-btn", box).addEventListener("click", function () {
        copy(t("If ", "Если ") + f[0].value.trim() + t(", I will ", ", я ") + (f[1].value.trim() || "…") + ".", $(".ln-said", box));
      });
      return box;
    }

    /* The verse: read it, keep the first letters, then none. Every letter holds
       its place, so the lines never move. */
    function verseCard(v) {
      var card = el('<div class="ln-card ln-verse"><p class="ln-label">' + t("Keep the verse", "Стих на память") + '</p><p class="ln-vt"></p><p class="ln-hint ln-vr"></p><div class="ln-seg" role="group" aria-label="' + t("How much of the verse to show", "Сколько стиха показать") + '"></div></div>');
      var text = $(".ln-vt", card), ref = $(".ln-vr", card);
      function write(words, code) {
        text.innerHTML = words.split(/\s+/).map(function (w) {
          var m = /^([^\p{L}\p{N}]*)([\p{L}\p{N}])(.*?)([^\p{L}\p{N}]*)$/u.exec(w);
          return m ? '<span class="ln-w">' + esc(m[1]) + '<i class="ln-w1">' + esc(m[2]) + '</i><i class="ln-w2">' + esc(m[3]) + '</i>' + esc(m[4]) + '</span>' : esc(w);
        }).join(" ");
        ref.textContent = v.ref + " · " + code;
      }
      write(v.text, v.version);
      [["all", t("Read", "Весь")], ["first", t("First letters", "Первые буквы")], ["none", t("Hidden", "Скрыт")]].forEach(function (m, i) {
        var b = el('<button type="button" aria-pressed="' + (i ? "false" : "true") + '">' + m[1] + '</button>');
        b.addEventListener("click", function () {
          $$(".ln-seg button", card).forEach(function (x) { x.setAttribute("aria-pressed", x === b ? "true" : "false"); });
          card.setAttribute("data-show", m[0]);
        });
        $(".ln-seg", card).appendChild(b);
      });
      /* in the translation the reader picked, when it isn't the one written here */
      var gen = 0;
      function follow() {
        var R = window.EsmrskyScripture, code = R && R.getVersion && R.getVersion(), mine = ++gen;
        if (!code) return;
        if (code === v.version) { write(v.text, v.version); return; }
        R.loadVerse(v.ref, code).then(function (html) {
          if (mine !== gen || /esv-note/.test(html)) return;
          var x = d.createElement("template"); x.innerHTML = html;
          var words = x.content.textContent.replace(/\s+/g, " ").trim().replace(/^["“”«]+|["“”»]+$/g, "").replace(/[,;:]$/, ".");
          if (words.split(" ").length > 5 && !/^(Could not|Не удалось)/.test(words)) write(words, code);
        });
      }
      d.addEventListener("DOMContentLoaded", function () {
        var R = window.EsmrskyScripture; if (!R || !R.onChange) return;
        follow(); R.onChange(follow);
      });
      return card;
    }

    /* ---- the way back ----------------------------------------------------- */
    var link = location.origin + location.pathname.replace(/index\.html$/, "") + "#review";
    function copy(text, out) {
      var ok = function () { out.textContent = t("Copied.", "Скопировано."); };
      var old = function () {
        var ta = d.createElement("textarea");
        ta.value = text; ta.style.cssText = "position:fixed;top:0;left:0;opacity:0;font-size:16px";
        d.body.appendChild(ta); ta.select();
        try { d.execCommand("copy"); ok(); } catch (e) {}
        ta.remove();
      };
      if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(text).then(ok, old); else old();
    }
    function nextDate() {
      var q = queue(), best = 0;
      Object.keys(q).forEach(function (k) {
        var e = q[k];
        if (e && e.page === PAGE && typeof e.due === "number" && e.due > Date.now() && (!best || e.due < best)) best = e.due;
      });
      return best || day(STEPS[0]);
    }
    /* A calendar file made here in the browser: one event, at about this hour,
       never in the middle of the night, with the link that opens the questions. */
    function calendar(ms) {
      var two = function (n) { return ("0" + n).slice(-2); }, now = new Date(), x = new Date(ms);
      var h = now.getHours(), m = h < 8 || h > 19 ? 0 : now.getMinutes() < 30 ? 0 : 30;
      h = h < 8 ? 8 : h > 19 ? 20 : h;
      var stamp = now.toISOString().replace(/[-:]|\.\d+/g, "");
      var text = function (s) { return String(s).replace(/([\\;,])/g, "\\$1"); };
      var fold = function (s) {
        var out = "", n = 0;
        Array.from(s).forEach(function (ch) { var b = unescape(encodeURIComponent(ch)).length; if (n + b > 73) { out += "\r\n "; n = 1; } out += ch; n += b; });
        return out;
      };
      var what = D.title + t(": a few questions", ": несколько вопросов");
      return ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//See Harder//Learn mode//EN", "BEGIN:VEVENT",
        "UID:" + PAGE + "-" + now.getTime() + "@seeharder.com", "DTSTAMP:" + stamp,
        "DTSTART:" + x.getFullYear() + two(x.getMonth() + 1) + two(x.getDate()) + "T" + two(h) + two(m) + "00", "DURATION:PT10M",
        "SUMMARY:" + text(what), "DESCRIPTION:" + text(link + t(" About 2 minutes.", " Около 2 минут.")), "URL:" + link,
        "BEGIN:VALARM", "ACTION:DISPLAY", "TRIGGER:PT0M", "DESCRIPTION:" + text(what), "END:VALARM", "END:VEVENT", "END:VCALENDAR", ""].map(fold).join("\r\n");
    }
    function reminder() {
      var box = el('<div><div class="ln-row"><button type="button" class="ln-btn is-main">' + t("Put a reminder in my calendar", "Напоминание в календарь") + '</button><button type="button" class="ln-link">' + t("Copy the link", "Скопировать ссылку") + '</button></div><p class="ln-hint" aria-live="polite"></p></div>');
      var out = $(".ln-hint", box), b = $$("button", box);
      var base = keeps ? t("Saved only on this " + (phone ? "phone" : "device") + ", and your browser may clear it. The reminder works either way.",
        "Сохраняется только на этом " + (phone ? "телефоне" : "устройстве") + ", и браузер может это стереть. Напоминание сработает в любом случае.") : "";
      out.textContent = base;
      b[0].addEventListener("click", function () {
        var at = nextDate(), url = URL.createObjectURL(new Blob([calendar(at)], { type: "text/calendar;charset=utf-8" }));
        var a = el('<a download="' + esc(PAGE) + '-reminder.ics"></a>');
        a.href = url; d.body.appendChild(a); a.click(); a.remove();
        setTimeout(function () { URL.revokeObjectURL(url); }, 60000);
        out.textContent = t("Open the file to add it: ", "Открой файл, чтобы добавить напоминание: ") + date(at) + ".";
      });
      b[1].addEventListener("click", function () { copy(link, out); });
      return box;
    }

    /* the last card. It is rewritten as the reader answers, always below them. */
    function finish() {
      if (!end) return;
      var q = queue(), some = Object.keys(q).some(function (k) { return q[k] && q[k].page === PAGE && typeof q[k].due === "number" && q[k].due > Date.now(); });
      fin.textContent = "";
      if (missed.length) {
        var more = el('<div class="ln-more"></div>');
        missed.forEach(function (c) { more.appendChild(tries[c.id] = tries[c.id] || ask(c, { label: t("One more try", "Ещё одна попытка"), last: true })); });
        fin.appendChild(more);
      }
      var at = Math.max(1, Math.round((nextDate() - day(0)) / 864e5));
      var back = at === 1 ? t("tomorrow", "завтра") : t("in " + at + " days", "через " + many(at, "день", "дня", "дней"));
      fin.appendChild(el('<p class="ln-q">' + t("That" + A2 + "s it.", "Вот и всё.") + '</p>'));
      fin.appendChild(el('<p class="ln-p">' + (!keeps
        ? t("This browser isn" + A2 + "t saving anything, so the reminder is the way back to the questions.", "Этот браузер ничего не сохраняет, поэтому к вопросам приведёт напоминание.")
        : some ? t("The questions come back " + back + ", at the top of this page.", "Вопросы вернутся " + back + ", в самом верху страницы.")
        : t("Want the questions again in 2 days? Set a reminder.", "Хочешь вернуться к вопросам через 2 дня? Поставь напоминание.")) + '</p>'));
      fin.appendChild(reminder());
      var off = el('<p class="ln-hint ln-off"><button type="button" class="ln-link">' + t("Turn Learn mode off", "Выключить режим учёбы") + '</button></p>');
      $("button", off).addEventListener("click", function () { hold(function () { turn(false); }); });
      fin.appendChild(off);
    }
    finish();

    /* ---- the return visit ------------------------------------------------- */
    var top = d.getElementById("review");
    var bank = points.concat(close["case"] ? [close["case"]] : []);
    function ready() { var q = queue(); return bank.filter(function (c) { return q[c.id] && q[c.id].page === PAGE && due(q[c.id]); }).slice(0, MOST); }
    function shut() {
      ease(top, function () { top.textContent = ""; top.classList.remove("is-open"); root.removeAttribute("data-ln-due"); });
    }
    function review(list, atOnce) {
      var n = list.length, i = 0;
      top.textContent = "";
      top.classList.add("is-open");
      var card = el('<div class="ln-card ln-back" tabindex="-1" role="region" aria-label="' + t("Questions from last time", "Вопросы с прошлого раза") + '"></div>');
      top.appendChild(card);
      function step() {
        var c = list[i], last = i === n - 1, next = null;
        card.textContent = "";
        var q = ask(c, { label: t("Question " + (i + 1) + " of " + n, "Вопрос " + (i + 1) + " из " + n), review: true, then: function () {
          if (next) return;
          next = el('<button type="button" class="ln-btn is-main">' + (last ? t("Done", "Готово") : t("Next", "Дальше")) + '</button>');
          next.addEventListener("click", function () {
            i++;
            ease(top, last ? done : step, card);
            card.focus({ preventScroll: true });
            if (card.getBoundingClientRect().top < 60) card.scrollIntoView({ behavior: still() ? "auto" : "smooth", block: "start" });
          });
          ease(top, function () { var f = $(".ln-foot", q); if (f) f.insertBefore(next, f.firstChild); else $(".ln-body", q).appendChild(next); }, next);
        } });
        card.appendChild(q);
      }
      function done() {
        card.textContent = "";
        var q = queue(), more = Object.keys(q).some(function (k) { return q[k] && q[k].page === PAGE && typeof q[k].due === "number"; });
        card.appendChild(el('<p class="ln-q">' + t("That" + A2 + "s all for now.", "На сегодня всё.") + '</p>'));
        if (more || !keeps) {
          if (keeps) card.appendChild(el('<p class="ln-p">' + t("Next time: ", "В следующий раз: ") + date(nextDate()) + '.</p>'));
          card.appendChild(reminder());
        } else card.appendChild(el('<p class="ln-p">' + t("You know all of these. They won" + A2 + "t come back.", "Ты знаешь все ответы. Вопросы больше не вернутся.") + '</p>'));
        var x = el('<p class="ln-hint ln-off"><button type="button" class="ln-link">' + t("Close", "Закрыть") + '</button></p>');
        $("button", x).addEventListener("click", shut);
        card.appendChild(x);
      }
      if (atOnce) { step(); return; }
      card.appendChild(el('<p class="ln-q">' + t(n + (n === 1 ? " question" : " questions") + " from last time.", many(n, "вопрос", "вопроса", "вопросов") + " с прошлого раза.") + '</p>'));
      card.appendChild(el('<p class="ln-p">' + (n < 3 ? t("About a minute.", "Около минуты.") : t("About 2 minutes.", "Около 2 минут.")) + '</p>'));
      var r = el('<div class="ln-row is-pair"><button type="button" class="ln-btn is-main">' + t("Start", "Начать") + '</button><button type="button" class="ln-btn">' + t("Not now", "Не сейчас") + '</button></div>'), b = $$("button", r);
      b[0].addEventListener("click", function () { ease(top, step, card); card.focus({ preventScroll: true }); });
      b[1].addEventListener("click", function () { try { localStorage.setItem(LATER, new Date().toDateString()); } catch (e) {} shut(); });
      card.appendChild(r);
    }
    function fromLink() {
      if (location.hash !== "#review" || !top || !bank.length) return false;
      var list = ready();
      root.setAttribute("data-ln-due", "open");
      review(list.length ? list : bank.slice(0, MOST), true);
      return true;
    }
    /* a question that is no longer on the page leaves the list, so nothing waits for it */
    if (keeps && bank.length) try {
      var q0 = queue(), gone = Object.keys(q0).filter(function (k) { return q0[k] && q0[k].page === PAGE && !bank.some(function (c) { return c.id === k; }); });
      if (gone.length) { gone.forEach(function (k) { delete q0[k]; }); localStorage.setItem(QUEUE, JSON.stringify(q0)); }
    } catch (e) {}
    if (top) {
      var waiting = ready(), later = "";
      if (!waiting.length && location.hash !== "#review") root.removeAttribute("data-ln-due");
      try { later = localStorage.getItem(LATER); } catch (e) {}
      if (!fromLink() && isOn() && waiting.length && later !== new Date().toDateString()) { root.setAttribute("data-ln-due", ""); review(waiting, false); }
      addEventListener("hashchange", fromLink);
    }
  }
})();
