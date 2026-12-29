/* The See Harder kit, script half. See /assets/kit.css.
   Watches for a light/dark switch (a site's own toggle changing a class or a
   data attribute on <html> or <body>, or the system setting changing) and
   cross-fades it, so every site changes theme the same soft way.
   Reduced motion: no cross-fade. Dec 18, 2026. */
(function () {
  "use strict";
  var root = document.documentElement;
  var still = matchMedia("(prefers-reduced-motion: reduce)");
  var timer = 0;
  var THEME_WORD = /(^|[-_\s])(dark|light|night|day|dim|theme|mode)([-_\s]|$)/i;

  function fade() {
    if (still.matches) return;
    root.classList.add("kit-theming");
    clearTimeout(timer);
    timer = setTimeout(function () { root.classList.remove("kit-theming"); }, 450);
  }

  function themeClasses(value) {
    return (value || "").split(/\s+/).filter(function (c) { return THEME_WORD.test(c); }).sort().join(" ");
  }

  function watch(el) {
    if (!el || !window.MutationObserver) return;
    new MutationObserver(function (list) {
      for (var i = 0; i < list.length; i++) {
        var m = list[i];
        if (m.attributeName === "class") {
          if (themeClasses(m.oldValue) !== themeClasses(el.getAttribute("class"))) { fade(); return; }
        } else if (m.oldValue !== el.getAttribute(m.attributeName)) { fade(); return; }
      }
    }).observe(el, {
      attributes: true,
      attributeOldValue: true,
      attributeFilter: ["class", "data-theme", "data-mode", "data-color-scheme", "data-scheme"]
    });
  }

  watch(root);
  if (document.body) watch(document.body);
  else document.addEventListener("DOMContentLoaded", function () { watch(document.body); });

  var scheme = matchMedia("(prefers-color-scheme: dark)");
  if (scheme.addEventListener) scheme.addEventListener("change", fade);
})();
