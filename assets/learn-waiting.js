/* Which studies have Learn mode questions waiting, in one line on the library
   home. Nothing waiting, nothing saved or storage blocked: it writes nothing.
   Put it where the line should appear, and load it right there, not deferred,
   so nothing moves:

     <p id="learn-waiting" hidden></p><script src="/assets/learn-waiting.js"></script>

   A study that gets Learn mode gets a line in the list below. The first name is
   the "page" in its learn-data block. How it all works: learn-mode.js. */
(function () {
  "use strict";
  var STUDIES = {
    "judgment": ["judgment", "Judgment", "Суд"],
    "the-loop": ["the-loop", "The Loop", "Петля"],
    "the-stayed-mind": ["focus", "The Stayed Mind", "Твёрдый духом"],
    "one-accord": ["one-accord", "One Accord", "Единодушие"],
    "word-in-season": ["word-in-season", "A Word in Season", "Слово ко времени"],
    "received": ["received", "Received", "Принят"],
    "slow-to-anger": ["slow-to-anger", "Slow to Anger", "Медленный на гнев"],
    "consuming-fire": ["consuming-fire", "Consuming Fire", "Огнь поядающий"],
    "jealous-god": ["jealous-god", "Jealous", "Ревнитель"],
    "vengeance": ["vengeance", "Vengeance", "Отмщение"],
    "hardened-and-tested": ["hardened-and-tested", "Hardened. Tested.", "Ожесточён. Испытан."],
    "downcast": ["downcast", "Downcast", "Поникшие"],   // a 1 at the end would mean: no Russian page yet
    "firsthand": ["firsthand", "Firsthand", "Из первых уст"],
    "hurt-for": ["hurt-for", "Hurt For", "Больно за тебя"],
    "draw-near": ["draw-near", "Draw Near", "Приблизься"],
    "voice-and-calling": ["voice-and-calling", "Voice & Calling", "Голос и призвание"],
    "fear-of-god-ii": ["fear-of-god-ii", "The Fear of God", "Страх Божий"],
    "faith": ["faith", "Faith", "Вера"],
    "spirit-soul-body": ["spirit-soul-body", "Spirit · Soul · Body", "Дух · Душа · Тело"],
    "given": ["given", "Given", "Дано"],
    "pursue-or-wait": ["pursue-or-wait", "Pursue or Wait", "Искать или ждать"],
    "how-to-teach": ["how-to-teach", "The Reconstruction Method", "Метод реконструкции"],
    "unveiled": ["unveiled", "Unveiled", "Unveiled"],
    "the-thread": ["the-thread", "The Thread", "Нить"],
    "salvation": ["salvation", "Salvation", "Спасение"],
    "sleep-rest-peace": ["sleep-rest-peace", "Sleep, Rest, Peace", "Сон, отдых, покой"],
    "something-in-the-air": ["something-in-the-air", "Something in the Air", "Что-то витает в воздухе"],
    "same-fire": ["same-fire", "The Same Fire", "Тот же огонь"],
    "three-territories": ["three-territories", "The Three Territories", "Три территории"],
    "father-inside-time": ["father-inside-time", "A Father Inside Time", "Отец внутри времени"],
    "fear-of-god": ["fear-of-god", "The Fear of the Lord", "Страх Господень"],
    "anatomy-of-rest": ["anatomy-of-rest", "The Anatomy of Rest", "Анатомия отдыха"],
    "called": ["called", "Called", "Призваны"],
    "inner-room": ["inner-room", "The Inner Room", "Внутренняя комната"],
    "the-gap": ["the-gap", "The Gap", "Разрыв"],
    "tuned": ["tuned", "Tuned", "Настрой"],
    "measured": ["measured", "Three Disguises", "Три маски"],
    "one-shape": ["one-shape", "One Shape · Many Wells", "Одна форма · много колодцев"],
    "before-the-mountains": ["before-the-mountains", "Before the Mountains", "Прежде гор"],
    "the-return-new": ["the-return-new", "Out of the Spiral", "Выход из спирали"],
    "graded": ["graded", "Graded", "Оценено"],
    "rendered": ["rendered", "Rendered", "Проявлено"],
    "atlas-v3": ["atlas-v3", "The Mirror", "Зеркало"],
    "the-watches-of-the-night": ["the-watches-of-the-night", "The Watches of the Night", "Ночные стражи"],
    "throughline": ["throughline", "Throughline", "Сквозная линия"],
    "twelve": ["twelve", "Twelve", "Двенадцать"],
    "where-are-you": ["where-are-you", "Where Are You?", "Где ты?"],
    "vine-and-branches": ["vine-and-branches", "Vine and Branches", "Лоза и ветви"],
    "eight-rooms": ["eight-rooms", "Eight Rooms", "Восемь залов"],
    "the-whole": ["the-whole", "The Whole", "Целое"],
    "the-atlas": ["the-atlas", "Convergence Atlas", "Атлас схождения"]
  };
  var box = document.getElementById("learn-waiting"), q, n = {};
  if (!box) return;
  try {
    if (localStorage.getItem("esmrsky-learn") === "off" || localStorage.getItem("esmrsky-later") === new Date().toDateString()) return;
    q = JSON.parse(localStorage.getItem("esmrsky-review") || "{}");
  } catch (e) { return; }
  Object.keys(q || {}).forEach(function (id) {
    var e = q[id];
    if (e && STUDIES[e.page] && typeof e.due === "number" && e.due <= Date.now()) n[e.page] = (n[e.page] || 0) + 1;
  });
  var pages = Object.keys(n), ru = document.documentElement.lang === "ru";
  if (!pages.length) return;
  box.textContent = ru ? "Вопросы с прошлого раза: " : "Questions from last time: ";
  pages.forEach(function (p, i) {
    var a = document.createElement("a");
    a.href = "/" + STUDIES[p][0] + "/" + (ru && !STUDIES[p][3] ? "ru/" : "") + "#review";
    a.textContent = STUDIES[p][ru ? 2 : 1];
    a.style.cssText = "display:inline-block;padding:12px 0;color:inherit;font-weight:600;text-decoration:underline;text-decoration-thickness:1px;text-underline-offset:.24em";
    if (i) box.appendChild(document.createTextNode(", "));
    box.appendChild(a);
  });
  box.hidden = false;
})();
