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

/* Visit counter (Dec 28, 2026). No cookies, nothing that says who someone is. The service is
   visits-host/ beside the hub, the numbers are at Studio Hub's /harder/. A device stops being
   counted after opening seeharder.com/?count=off, and is counted again after ?count=on. */
(function () {
  "use strict";
  if (location.hostname !== "seeharder.com" || window.top !== window.self) return;
  var URL_ = "https://seeharder-visits.esmrsky.workers.dev/";
  var set = /[?&]count=(on|off)\b/.exec(location.search), off = false;
  try {
    if (set) { if (set[1] === "off") localStorage.setItem("sh-count", "off"); else localStorage.removeItem("sh-count"); }
    off = localStorage.getItem("sh-count") === "off";
  } catch (e) {}
  if (set) {
    var tell = function () {
      var d = document.createElement("div");
      d.setAttribute("role", "status");
      d.style.cssText = "position:fixed;left:16px;right:16px;bottom:24px;margin:auto;width:fit-content;max-width:calc(100% - 32px);z-index:99999;padding:14px 18px;border-radius:10px;background:#16181d;color:#fff;font:500 15px/1.4 system-ui,sans-serif;text-align:center;text-wrap:balance";
      d.textContent = off ? "Visits from this device are not counted." : "Visits from this device are counted.";
      document.body.appendChild(d);
      setTimeout(function () { d.remove(); }, 6000);
    };
    if (document.body) tell(); else document.addEventListener("DOMContentLoaded", tell);
    try { history.replaceState(history.state, "", location.pathname + location.hash); } catch (e) {}
  }
  if (off || navigator.webdriver || !navigator.sendBeacon) return;

  var newId = function () { var a = new Uint8Array(10), s = ""; crypto.getRandomValues(a); for (var i = 0; i < a.length; i++) s += (a[i] + 256).toString(16).slice(1); return s; };
  var send = function (o) { try { navigator.sendBeacon(URL_, JSON.stringify(o)); } catch (e) {} };
  var id = "", secs = 0, sent = 0, active = Date.now(), sound = 0;

  // The old address forwards here without saying so. The hop shows as a wait before the page is asked for.
  var forwarded = function () {
    try {
      var n = performance.getEntriesByType("navigation")[0], r = document.referrer;
      if (!n || n.type !== "navigate" || n.fetchStart < 90) return 0;
      return /^https?:\/\/(www\.)?(seeharder\.com|t\.co|l\.|lm\.|bit\.ly|lnkd\.in|out\.|away\.|[^/]*google\.)/.test(r) ? 0 : 1;
    } catch (e) { return 0; }
  };
  var view = function (o) {
    id = newId(); secs = sent = 0; active = Date.now();
    send({ k: "view", id: id, p: location.pathname, t: document.title, r: document.referrer, o: o,
      l: /\/ru\//.test(location.pathname) || document.documentElement.lang === "ru" ? "ru" : "en",
      i: /Macintosh/.test(navigator.userAgent) && navigator.maxTouchPoints > 1 ? 1 : 0 });
  };
  var stay = function () { if (id && secs > sent) { sent = secs; send({ k: "stay", id: id, s: secs }); } };
  var begin = function () {
    view(forwarded());
    setInterval(function () {
      if (document.visibilityState !== "visible" || (Date.now() - active > 180000 && !sound)) return;
      secs++;
      if (secs === 10 || secs % 60 === 0) stay();
    }, 1000);
    ["pointerdown", "keydown", "scroll", "touchstart"].forEach(function (e) { addEventListener(e, function () { active = Date.now(); }, { passive: true, capture: true }); });
    document.addEventListener("visibilitychange", function () { if (document.visibilityState === "hidden") stay(); });
    addEventListener("pagehide", stay);
    addEventListener("pageshow", function (e) { if (e.persisted) view(0); });
  };
  var ready = function () { if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", begin); else begin(); };
  if (document.prerendering) document.addEventListener("prerenderingchange", ready, { once: true }); else ready();

  // Audio: which episode, and seconds actually heard (a jump ahead does not count).
  window.shHear = function (el) {
    if (el.shHeard) return; el.shHeard = 1;
    var ep = "", pid = "", heard = 0, told = 0, last = -1;
    var name = function () { try { return navigator.mediaSession.metadata.title; } catch (e) { return ""; } };
    var tell = function () { if (pid && heard - told >= 1) { told = heard; send({ k: "play", id: pid, e: ep, t: name(), p: location.pathname, s: heard }); } };
    var on = function () {
      var m = /seeharder-audio[^/]*\/(.+)\.m4a/.exec(el.currentSrc || el.src); if (!m) return;
      if (m[1] !== ep) { tell(); ep = m[1]; pid = newId(); heard = told = 0; }
      last = el.currentTime; sound = 1;
    };
    var tick = function () { var t = el.currentTime, d = t - last; last = t; if (el.paused || !pid || d <= 0 || d > 3) return; heard += d; if (heard - told >= (told ? 60 : 5)) tell(); };
    el.addEventListener("playing", on); el.addEventListener("timeupdate", tick);
    ["pause", "ended", "emptied"].forEach(function (e) { el.addEventListener(e, function () { sound = 0; tell(); }); });
    addEventListener("pagehide", tell);
    document.addEventListener("visibilitychange", function () { if (document.visibilityState === "hidden") tell(); });
  };
  document.addEventListener("play", function (e) { if (e.target && e.target.tagName === "AUDIO") window.shHear(e.target); }, true);
})();
