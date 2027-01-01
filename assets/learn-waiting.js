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
    "downcast": ["downcast", "Downcast", "Поникшие"]   // a 1 at the end: no Russian page yet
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
