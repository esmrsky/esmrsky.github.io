/* No stranded words in headings, shared across the estate.
   text-wrap:balance evens out line lengths, but with three words it will happily
   leave the last one alone ("The Discriminator / Diagnostic"), and it can't do
   anything about a word that sits after a forced break. This ties the last two
   words of each heading together with a no-break space, so a heading that wraps
   always ends on at least two words.

   It only joins words that already share a line box: nothing across a <br>, a
   block, or a badge (an inline-block, <small>, <sup>, .tag, .badge, .pill). If
   the joined pair would make the heading wider than its box (a huge poster word
   on a phone) it puts the space back. Re-runs when a page swaps its language or
   builds headings later, and when the window is resized.

     <script src="/old/2026-12-17/assets/no-orphans.js" defer></script>
     <script src="/old/2026-12-17/assets/no-orphans.js" data-select="h1,h2" defer></script>  */
(function () {
  "use strict";
  var me = document.currentScript;
  var SEL = (me && me.getAttribute("data-select")) ||
    "h1,h2,h3,h4,.display,.hero-title,.title,[class*='headline']";
  var MAXPAIR = 24;              // characters; longer pairs are left free to wrap
  var NB = " ";
  var SKIP = /^(SMALL|SUP|SUB|SVG|BUTTON|INPUT|SELECT|TEXTAREA|SCRIPT|STYLE)$/;
  var BADGE = /(^|\s)(tag|badge|pill|chip|kicker|eyebrow|label|num|count)(\s|$|-)/i;
  var tied = [];                 // {h, node, i, was}: each space we tied, so it can be undone

  function breaksFlow(el) {
    if (el.tagName === "BR") return true;
    return !/^(inline|contents)$/.test(getComputedStyle(el).display);
  }
  function isBadge(el) {
    return SKIP.test(el.tagName) || BADGE.test(el.getAttribute("class") || "");
  }

  /* the text nodes that make up the heading's last stretch of running text:
     a <br> or a block ends a stretch, a badge is left out of it */
  function lastRun(h) {
    var run = [], fresh = false;
    (function walk(n) {
      for (var c = n.firstChild; c; c = c.nextSibling) {
        if (c.nodeType === 3) {
          if (!c.nodeValue) continue;
          if (fresh) { run = []; fresh = false; }
          run.push(c);
        } else if (c.nodeType === 1 && !isBadge(c)) {
          if (breaksFlow(c)) { run = []; fresh = false; walk(c); fresh = true; }
          else walk(c);
        }
      }
    })(h);
    return run;
  }

  function isTied(h) {
    for (var k = 0; k < tied.length; k++) {
      var t = tied[k];
      if (t.h === h && t.node.isConnected && t.node.nodeValue.charAt(t.i) === NB) return true;
    }
    return false;
  }

  function tie(h) {
    if (isTied(h) || h.closest("[contenteditable],pre,code")) return;
    if (h.textContent.trim().split(/\s+/).length < 3) return;
    var run = lastRun(h);
    if (!run.length) return;
    var trimmed = run.map(function (t) { return t.nodeValue; }).join("").replace(/\s+$/, "");
    var sp = trimmed.search(/[ \t\n\r]+\S+$/);
    if (sp < 1) return;
    var pairStart = trimmed.slice(0, sp).search(/\S+$/);
    if (pairStart < 0 || trimmed.length - pairStart > MAXPAIR) return;
    var acc = 0;
    for (var k = 0; k < run.length; k++) {
      var v = run[k].nodeValue;
      if (sp < acc + v.length) {
        var i = sp - acc, node = run[k], end = i;
        while (end < v.length && /[ \t\n\r]/.test(v.charAt(end))) end++;
        var w0 = Math.max(h.scrollWidth, h.clientWidth);
        node.nodeValue = v.slice(0, i) + NB + v.slice(end);
        if (h.scrollWidth > w0 + 1) { node.nodeValue = v; return; }
        tied.push({ h: h, node: node, i: i, was: v });
        return;
      }
      acc += v.length;
    }
  }

  function untieAll() {
    for (var k = 0; k < tied.length; k++) {
      var t = tied[k];
      if (t.node.isConnected && t.node.nodeValue.charAt(t.i) === NB)
        t.node.nodeValue = t.node.nodeValue.slice(0, t.i) + " " + t.node.nodeValue.slice(t.i + 1);
    }
    tied = [];
  }

  function run() {
    tied = tied.filter(function (t) { return t.node.isConnected; });
    var hs = document.querySelectorAll(SEL);
    for (var j = 0; j < hs.length; j++) tie(hs[j]);
  }

  var queued = false, mo = new MutationObserver(soon);
  function watch() { mo.observe(document.body, { childList: true, subtree: true, characterData: true }); }
  function soon(again) {
    if (queued) return; queued = true;
    requestAnimationFrame(function () {
      queued = false; mo.disconnect();
      if (again === true) untieAll();
      run(); watch();
    });
  }

  function start() {
    run(); watch();
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(function () { soon(true); });
    var rt; addEventListener("resize", function () { clearTimeout(rt); rt = setTimeout(function () { soon(true); }, 150); });
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", start);
  else start();
})();
