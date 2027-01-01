/* Tuned · the Russian payload. It runs only on /tuned/ru/: the English page carries it as an inert
   text/x-ru script, and the generator turns it into a real one. It defines window.TunedRU; the page
   script calls RU.put(name, target) right after each data const and RU.done() at the end, which
   throws if any block here was never applied.
   put() merges by index and key. A length mismatch, a missing translation, a key the English does
   not have, or a changed number throws, so an edit to the English data fails loudly instead of
   silently mispairing. Nothing in this file quotes Scripture. */
(function () {
  "use strict";
  if (document.documentElement.getAttribute("data-lang") !== "ru") return;

  /* fields that are keys, colors or shapes, never reader-facing text */
  var NONTEXT = { id: 1, v: 1, shape: 1 };
  function fail(path, why) { throw new Error("tuned RU: " + path + ": " + why); }
  function apply(o, k, v, path) {
    var e = o[k], p = path + "." + k;
    if (typeof e === "string") {
      if (NONTEXT[k]) { if (v !== undefined && v !== e) fail(p, "key changed: " + e + " vs " + v); return; }
      if (typeof v !== "string") fail(p, "no translation");
      o[k] = v; return;
    }
    if (typeof e === "number") { if (v !== undefined && v !== e) fail(p, "number changed: " + e + " vs " + v); return; }
    if (e && typeof e === "object") { merge(e, v, p); return; }
    fail(p, "English has no such field");
  }
  function merge(en, ru, path) {
    if (Array.isArray(en)) {
      if (!Array.isArray(ru)) fail(path, "expected an array");
      if (ru.length !== en.length) fail(path, "English has " + en.length + " items, RU has " + ru.length);
      for (var i = 0; i < en.length; i++) apply(en, i, ru[i], path);
      return;
    }
    if (!ru || typeof ru !== "object") fail(path, "expected an object");
    Object.keys(ru).forEach(function (k) { if (!(k in en)) fail(path + "." + k, "English has no such key"); });
    Object.keys(en).forEach(function (k) { apply(en, k, ru[k], path); });
  }

  var DATA = {};
  var used = {};

  /* the spine: [stage, caption], in ring order */
  DATA.TEXT = {
    open: [
      ["Доверие", "Ты в безопасности рядом с тем, кто за тебя. Это пока не чувство. Это факт."],
      ["Покой", "Тело выдыхает и больше не ждёт удара. Это состояние, а не настроение, и оно открывает все остальные."],
      ["Внимание расширяется", "Становится видно шире. Ты замечаешь не только то, что пугает."],
      ["Резонанс", "Всё начинает тебя трогать. Ты замечаешь, хочешь, радуешься."],
      ["Игра", "Появляются выдумка и шутки, потому что защищаться не надо."],
      ["Близость", "Нервные системы подстраиваются друг под друга. Этого в одиночку не сделать."],
      ["Плод", "Из этого что-то вырастает. И плод показывает, что доверял ты не зря. Круг начинается снова."]
    ],
    closed: [
      ["Страх", "Тело видит угрозу. Часто оно право, поэтому этот круг вообще и есть."],
      ["Узкое внимание", "Видишь только опасность. Остальное до тебя не доходит."],
      ["Тяга без удовольствия", "Хочется по-прежнему, а нравится всё меньше. Гонишься сильнее, радуешься реже."],
      ["Выступление и самопроверка", "Ты смотришь на себя со стороны и ставишь себе оценки."],
      ["Одиночество", "С людьми теперь труднее, чем без них, и ты уходишь. А одиночество кормит страх."]
    ]
  };

  /* "what you're tuned to": swatch names and the plural the caption uses */
  DATA.KIND = [
    { name: "Розовый",    plural: "розовые круги" },
    { name: "Золотистый", plural: "золотистые треугольники" },
    { name: "Зелёный",    plural: "зелёные квадраты" },
    { name: "Синий",      plural: "синие ромбы" },
    { name: "Фиолетовый", plural: "фиолетовые пятиугольники" }
  ];

  /* wanting / liking dials */
  DATA.S = [
    { label: "Отдохнувший", t: "Вровень. Хочется примерно того, что нравится, и радость правда приходит. Ничего особенного не происходит, и это хорошо." },
    { label: "В стрессе",   t: "Хочется всё сильнее, а нравится меньше. Вещь та же, бегаешь за ней больше, а получаешь меньше." },
    { label: "В погоне",    t: "Гонишься, а радости почти нет. Это весь замкнутый круг на одной картинке. Вот почему хотеть ещё сильнее не поможет никогда." }
  ];

  var NONE = "Ничего не выбрано. Шестьдесят фигур, и ни одна ничем не важнее других.";

  window.TunedRU = {
    /* hero pendulums: drifting, pulling together, locked in anti-phase */
    pend: [
      "Два маятника, одна балка. <b>Пока каждый сам по себе.</b>",
      "Два маятника, одна балка. <b>Что-то начинает их связывать.</b>",
      "<b>Сошлись и качаются точно навстречу.</b> Так они больше не трясут балку, и энергия не уходит."
    ],
    of: " из ",
    lookFor: "Искать ",
    capInit: NONE,
    cap: function (idx, count, kind) {
      return idx < 0 ? NONE
        : count + " из 60 — " + kind.plural + ". <b>Само поле не изменилось. Изменилось то, что ты ищешь.</b>";
    },
    put: function (name, target) {
      if (!(name in DATA)) fail(name, "no Russian block");
      merge(target, DATA[name], name);
      used[name] = 1;
    },
    done: function () {
      Object.keys(DATA).forEach(function (k) { if (!used[k]) fail(k, "never applied"); });
    }
  };
})();
