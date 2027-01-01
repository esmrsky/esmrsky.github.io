/* The Stayed Mind · the Russian payload for the page's own scripts. It runs only on /focus/ru/: the
   English page carries it as an inert text/x-ru script, and the generator turns it into a real one.
   It defines window.FocusRU; each page script calls RU.put(name, target) right after its string table,
   and the figures script calls RU.done(), which throws if a block here was never applied.
   put() merges by index and key. A length mismatch, a missing translation, a key the English does not
   have, or a function swapped for a string all throw, so an edit to the English fails loudly instead of
   silently leaving a string in English. The learn-mode questions are in #learn-data-ru, not here. */
(function () {
  "use strict";
  if (document.documentElement.getAttribute("data-lang") !== "ru") return;

  function fail(path, why) { throw new Error("focus RU: " + path + ": " + why); }
  function apply(o, k, v, path) {
    var e = o[k], p = path + "." + k;
    if (v === undefined) fail(p, "no translation");
    if (typeof e === "string") { if (typeof v !== "string") fail(p, "expected a string"); o[k] = v; return; }
    if (typeof e === "function") { if (typeof v !== "function") fail(p, "expected a function"); o[k] = v; return; }
    fail(p, "English has no such field, or one of an unexpected kind");
  }
  function merge(en, ru, path) {
    if (Array.isArray(en)) {
      if (!Array.isArray(ru)) fail(path, "expected an array");
      if (ru.length !== en.length) fail(path, "English has " + en.length + " items, RU has " + ru.length);
      for (var i = 0; i < en.length; i++) apply(en, i, ru[i], path);
      return;
    }
    Object.keys(ru).forEach(function (k) { if (!(k in en)) fail(path + "." + k, "English has no such key"); });
    Object.keys(en).forEach(function (k) { apply(en, k, ru[k], path); });
  }

  var DATA = {};
  var used = {};

  /* figures: canvas and SVG strings the loops draw. Archivo has no Cyrillic, so the canvas face follows the page's Russian display face. */
  DATA.figures = {
    chose: "ТО, ЧТО ТЫ ВЫБРАЛ", notice: "ЗАМЕТИЛ", goal: "ЦЕЛЬ", ping: "СИГНАЛ",
    alone: "КАРКАС БЕЗ ОПОРЫ", leaning: "НАКЛОНЯЕТСЯ", supported: "SĀMÛḴ · С ОПОРОЙ",
    face: "'Sofia Sans', system-ui, sans-serif"
  };
  DATA.words = ["почта", "а вдруг…", "то сообщение", "тревога", "ещё одно видео", "счёт матча"];

  window.FocusRU = {
    put: function (name, target) {
      if (!(name in DATA)) fail(name, "no RU block for this name");
      if (used[name]) fail(name, "applied twice");
      merge(target, DATA[name], name);
      used[name] = true;
    },
    done: function () {
      Object.keys(DATA).forEach(function (k) { if (!used[k]) fail(k, "RU block was never applied"); });
    }
  };
})();
