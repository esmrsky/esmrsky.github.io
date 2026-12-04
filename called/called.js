/* Called: the page's own behaviour. Every word it shows is already in the markup (in English,
   or in Russian on /called/ru/), so this file only shows, hides and compares. */
(function () {
  "use strict";
  var d = document, root = d.documentElement;
  var RU = root.getAttribute("data-lang") === "ru";
  var $ = function (s, r) { return (r || d).querySelector(s); };
  var $$ = function (s, r) { return [].slice.call((r || d).querySelectorAll(s)); };
  var store = {
    get: function (k) { try { return localStorage.getItem(k); } catch (e) { return null; } },
    set: function (k, v) { try { localStorage.setItem(k, v); } catch (e) {} }
  };

  /* theme */
  var tb = $("#themeToggle");
  if (tb) tb.addEventListener("click", function () {
    var t = root.getAttribute("data-theme");
    var dark = t ? t === "dark" : matchMedia("(prefers-color-scheme: dark)").matches;
    var next = dark ? "light" : "dark";
    root.classList.add("theme-eases");
    root.setAttribute("data-theme", next);
    store.set("esmrsky-theme", next);
  });

  /* one-of-many pickers: a row of buttons, each showing one panel */
  function picker(btnSel, attr, panelPrefix) {
    var btns = $$(btnSel);
    function show(id, focus) {
      btns.forEach(function (b) { b.setAttribute("aria-pressed", b.getAttribute(attr) === id ? "true" : "false"); });
      $$("[id^='" + panelPrefix + "']").forEach(function (p) { p.hidden = p.id !== panelPrefix + id; });
      if (focus) { var p = d.getElementById(panelPrefix + id); if (p) p.focus({ preventScroll: true }); }
    }
    btns.forEach(function (b) { b.addEventListener("click", function () { show(b.getAttribute(attr), matchMedia("(max-width:900px)").matches); }); });
    if (btns.length) show(btns[0].getAttribute(attr), false);
  }
  picker(".stack button", "data-layer", "layer-");
  picker(".tribe", "data-tribe", "tribe-");

  /* approaches: filter by family, pick two to compare */
  var cards = $$(".ap"), chips = $$(".fam-chip"), cmp = $("#compare"), picks = [];
  chips.forEach(function (c) {
    c.addEventListener("click", function () {
      var f = c.getAttribute("data-fam");
      var on = c.getAttribute("aria-pressed") !== "true" || f === "all";
      chips.forEach(function (x) { x.setAttribute("aria-pressed", "false"); });
      var show = on ? f : "all";
      $$('.fam-chip[data-fam="' + show + '"]').forEach(function (x) { x.setAttribute("aria-pressed", "true"); });
      cards.forEach(function (a) { a.hidden = !(show === "all" || a.getAttribute("data-fam") === show); });
      $$(".axis .pt").forEach(function (p) { p.classList.toggle("dim", !(show === "all" || p.getAttribute("data-fam") === show)); });
    });
  });
  function field(card, key) { var n = $('[data-f="' + key + '"]', card); return n ? n.innerHTML : ""; }
  function drawCompare() {
    if (!cmp) return;
    if (picks.length < 2) {
      cmp.hidden = true;
      var h = $("#cmpHint");
      if (h) h.hidden = false;
      return;
    }
    var a = d.getElementById(picks[0]), b = d.getElementById(picks[1]);
    var rows = $$("[data-f]", a).map(function (n) { return [n.getAttribute("data-f"), n.getAttribute("data-label")]; })
      .filter(function (r) { return r[1]; });
    var col = function (c) { return getComputedStyle(c).getPropertyValue("--c"); };
    var html = '<thead><tr><th scope="col"><span class="vh">' + (RU ? "Поле" : "Field") + '</span></th>' +
      '<th scope="col" style="--c:' + col(a) + '">' + $("h3", a).innerHTML + '</th>' +
      '<th scope="col" style="--c:' + col(b) + '">' + $("h3", b).innerHTML + '</th></tr></thead><tbody>';
    rows.forEach(function (r) {
      html += '<tr><th scope="row">' + r[1] + '</th><td>' + field(a, r[0]) + '</td><td>' + field(b, r[0]) + '</td></tr>';
    });
    $("#cmpTable").innerHTML = html + "</tbody>";
    cmp.hidden = false;
    var h2 = $("#cmpHint");
    if (h2) h2.hidden = true;
  }
  $$(".ap .pick").forEach(function (b) {
    b.addEventListener("click", function () {
      var id = b.closest(".ap").id, i = picks.indexOf(id);
      if (i > -1) picks.splice(i, 1); else { picks.push(id); if (picks.length > 2) picks.shift(); }
      $$(".ap .pick").forEach(function (x) { x.setAttribute("aria-pressed", picks.indexOf(x.closest(".ap").id) > -1 ? "true" : "false"); });
      drawCompare();
      if (picks.length === 2 && i === -1) cmp.scrollIntoView({ behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth", block: "nearest" });
    });
  });
  var clr = $("#cmpClear");
  if (clr) clr.addEventListener("click", function () {
    picks = [];
    $$(".ap .pick").forEach(function (x) { x.setAttribute("aria-pressed", "false"); });
    drawCompare();
  });
  /* axis points jump to their card */
  $$(".axis .pt").forEach(function (p) {
    p.addEventListener("click", function () {
      var c = d.getElementById(p.getAttribute("data-for"));
      if (c) { c.hidden = false; c.scrollIntoView({ block: "center" }); c.querySelector(".pick").focus({ preventScroll: true }); }
    });
  });

  /* the weigher: seven tests, three answers each, one reading that never says "God said" */
  var KEY = "esmrsky-called-weigh";
  var tests = $$(".test"), saved = {};
  try { saved = JSON.parse(store.get(KEY) || "{}") || {}; } catch (e) { saved = {}; }
  var note = $("#weighNote");
  if (note && saved.note) note.value = saved.note;
  function readWeigh() {
    var vals = tests.map(function (t) { var p = $('button[aria-pressed="true"]', t); return p ? +p.getAttribute("data-v") : null; });
    var bars = $$(".verdict .bars i");
    vals.forEach(function (v, i) { if (bars[i]) { if (v === null) bars[i].removeAttribute("data-v"); else bars[i].setAttribute("data-v", v); } });
    var answered = vals.filter(function (v) { return v !== null; }).length;
    var reds = vals.filter(function (v) { return v === 0; }).length;
    var greens = vals.filter(function (v) { return v === 2; }).length;
    var hard = (vals[0] === 0 || vals[1] === 0); /* against Scripture or against God's character */
    var key = answered < 4 ? "wait" : hard ? "stop" : reds >= 2 ? "stop" : reds === 1 ? "slow" : (greens >= 5 && vals[4] === 2) ? "walk" : "hold";
    $$(".verdict [data-read]").forEach(function (n) { n.hidden = n.getAttribute("data-read") !== key; });
    var c = $("#weighCount");
    if (c) c.textContent = answered + " / " + tests.length;
    saved.vals = vals;
    store.set(KEY, JSON.stringify(saved));
  }
  tests.forEach(function (t, i) {
    $$("button", t).forEach(function (b) {
      b.addEventListener("click", function () {
        var was = b.getAttribute("aria-pressed") === "true";
        $$("button", t).forEach(function (x) { x.setAttribute("aria-pressed", "false"); });
        if (!was) b.setAttribute("aria-pressed", "true");
        readWeigh();
      });
    });
    var v = saved.vals && saved.vals[i];
    if (v !== null && v !== undefined) { var b0 = $('button[data-v="' + v + '"]', t); if (b0) b0.setAttribute("aria-pressed", "true"); }
  });
  if (note) note.addEventListener("input", function () { saved.note = note.value; store.set(KEY, JSON.stringify(saved)); });
  var wc = $("#weighClear");
  if (wc) wc.addEventListener("click", function () {
    saved = {}; store.set(KEY, "{}");
    if (note) note.value = "";
    $$(".test button").forEach(function (x) { x.setAttribute("aria-pressed", "false"); });
    readWeigh();
  });
  if (tests.length) readWeigh();

  /* the finder: pick where you are, get a route */
  var sits = $$(".sits button");
  sits.forEach(function (b) {
    b.addEventListener("click", function () {
      var id = b.getAttribute("data-sit"), on = b.getAttribute("aria-pressed") !== "true";
      sits.forEach(function (x) { x.setAttribute("aria-pressed", "false"); });
      $$(".route").forEach(function (r) { r.hidden = true; });
      if (on) {
        b.setAttribute("aria-pressed", "true");
        var r = d.getElementById("route-" + id);
        if (r) r.hidden = false;
      }
    });
  });

  /* section highlighting in the bar */
  var links = $$(".toc a"), secs = links.map(function (a) { return d.getElementById(a.getAttribute("href").slice(1)); });
  if ("IntersectionObserver" in window && links.length) {
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) {
        if (!e.isIntersecting) return;
        links.forEach(function (a, i) { a.setAttribute("aria-current", secs[i] === e.target ? "true" : "false"); });
      });
    }, { rootMargin: "-45% 0px -50% 0px" });
    secs.forEach(function (s) { if (s) io.observe(s); });
  }
})();
