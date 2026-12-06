/* Voice & Calling: contents rail, "you are here", reading progress, the
   contents sheet on small screens, theme, and the shared verse pop-ups. */
(function () {
  'use strict';
  var $ = function (s, el) { return (el || document).querySelector(s); };
  var $$ = function (s, el) { return Array.prototype.slice.call((el || document).querySelectorAll(s)); };
  var root = document.documentElement;

  /* theme */
  $('#themeBtn').addEventListener('click', function () {
    var next = root.getAttribute('data-theme') === 'dark' ? 'light' : 'dark';
    root.setAttribute('data-theme', next);
    try { localStorage.setItem('esmrsky-theme', next); } catch (e) {}
  });

  /* contents: copy the rail into the sheet */
  var sheet = $('#sheet'), sheetList = $('#sheetToc'), openBtn = $('#tocBtn'), lastFocus = null;
  sheetList.innerHTML = $('#toc').innerHTML;
  function openSheet() {
    lastFocus = document.activeElement;
    sheet.classList.add('open');
    requestAnimationFrame(function () { sheet.classList.add('show'); });
    openBtn.setAttribute('aria-expanded', 'true');
    var on = $('a.on', sheetList) || $('a', sheetList);
    if (on) on.focus({ preventScroll: true });
  }
  function closeSheet() {
    sheet.classList.remove('show');
    openBtn.setAttribute('aria-expanded', 'false');
    setTimeout(function () { sheet.classList.remove('open'); }, 260);
    if (lastFocus) lastFocus.focus({ preventScroll: true });
  }
  openBtn.addEventListener('click', openSheet);
  $('#sheetClose').addEventListener('click', closeSheet);
  $('.sheet-bg', sheet).addEventListener('click', closeSheet);
  sheetList.addEventListener('click', function (e) { if (e.target.closest('a')) closeSheet(); });
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && sheet.classList.contains('open')) closeSheet(); });

  /* you are here */
  var parts = $$('.part');
  var here = $('#here'), hereIcon = $('#hereIcon'), hereText = $('#hereText'), bar = $('.bar');
  var current = null;
  function mark(id) {
    if (id === current) return;
    current = id;
    $$('.toc a').forEach(function (a) { a.classList.toggle('on', a.getAttribute('href') === '#' + id); });
    var part = id && document.getElementById(id);
    if (part) {
      bar.setAttribute('data-hue', part.getAttribute('data-hue'));
      hereIcon.setAttribute('href', '#i-' + part.getAttribute('data-icon'));
      hereText.textContent = $('h2', part).textContent;
      here.classList.add('on');
      var railOn = $('#toc a.on');
      if (railOn) {
        var rail = $('.rail'), r = railOn.getBoundingClientRect(), rr = rail.getBoundingClientRect();
        if (r.top < rr.top || r.bottom > rr.bottom) rail.scrollTop += r.top - rr.top - rr.height / 3;
      }
    } else {
      bar.removeAttribute('data-hue');
      here.classList.remove('on');
    }
  }
  var progress = $('#progress');
  function spy() {
    var line = 120, id = null;
    for (var i = 0; i < parts.length; i++) {
      if (parts[i].getBoundingClientRect().top - line <= 0) id = parts[i].id; else break;
    }
    mark(id);
    var max = document.documentElement.scrollHeight - innerHeight;
    progress.style.transform = 'scaleX(' + (max > 0 ? Math.min(1, scrollY / max) : 0) + ')';
  }
  var ticking = false;
  addEventListener('scroll', function () {
    if (ticking) return;
    ticking = true;
    requestAnimationFrame(function () { ticking = false; spy(); });
  }, { passive: true });
  addEventListener('resize', spy);
  spy();

  /* verse pop-ups (shared estate layer) */
  var S = window.EsmrskyScripture;
  if (S) S.init({ key: 'voice-and-calling', scan: '.prose p, .prose li, .layers li, .verse footer, .wtable [role=cell], .card p, .side li, .qs li, .weigh p, .weigh li, .deeper-in p, .deeper-in li, .minute li, .aq blockquote p, .aq figcaption, .pc p, .tc li, .tc p, .ins p', versions: ['NIV', 'NASB', 'NLT', 'ESV', 'KJV'] });
})();

/* practices: pick where you are */
(function () {
  var chips = document.querySelectorAll('.picker .chip');
  var cards = document.querySelectorAll('#practices .card');
  Array.prototype.forEach.call(chips, function (c) {
    c.addEventListener('click', function () {
      var pick = c.getAttribute('data-pick');
      Array.prototype.forEach.call(chips, function (x) { var on = x === c; x.classList.toggle('on', on); x.setAttribute('aria-pressed', on ? 'true' : 'false'); });
      Array.prototype.forEach.call(cards, function (card) {
        card.hidden = pick !== 'all' && (' ' + card.getAttribute('data-for') + ' ').indexOf(' ' + pick + ' ') === -1;
      });
    });
  });
})();

/* the best of the audio: tabs, theme filter, show all */
(function () {
  var sec = document.getElementById('audio');
  if (!sec) return;
  var tabs = Array.prototype.slice.call(sec.querySelectorAll('.a-tab'));
  var panels = tabs.map(function (t) { return document.getElementById(t.getAttribute('aria-controls')); });
  var chips = Array.prototype.slice.call(sec.querySelectorAll('[data-theme-pick]'));
  var empty = sec.querySelector('.a-empty');
  var pick = 'all';
  function current() { return panels.filter(function (p) { return !p.hidden; })[0]; }
  function apply() {
    var panel = current();
    panels.forEach(function (p) {
      p.querySelectorAll('ol').forEach(function (ol) {
        var btn = ol.nextElementSibling && ol.nextElementSibling.classList.contains('more-btn') ? ol.nextElementSibling : null;
        var open = btn && btn.getAttribute('aria-expanded') === 'true';
        ol.querySelectorAll('.ai').forEach(function (li) {
          var match = pick === 'all' || li.getAttribute('data-theme-key') === pick;
          li.hidden = !match || (pick === 'all' && li.hasAttribute('data-more') && !open);
        });
        if (btn) btn.hidden = pick !== 'all';
        var sub = ol.previousElementSibling;
        var any = ol.querySelector('.ai:not([hidden])');
        ol.hidden = !any;
        if (sub && sub.classList.contains('a-sub')) sub.hidden = !any;
      });
    });
    chips.forEach(function (c) {
      var k = c.getAttribute('data-theme-pick');
      c.disabled = k !== 'all' && !panel.querySelector('.ai[data-theme-key="' + k + '"]');
    });
    empty.hidden = !!panel.querySelector('.ai:not([hidden])');
  }
  function select(i, focus) {
    tabs.forEach(function (t, j) {
      var on = i === j;
      t.setAttribute('aria-selected', on ? 'true' : 'false');
      t.tabIndex = on ? 0 : -1;
      panels[j].hidden = !on;
    });
    if (focus) tabs[i].focus();
    var panel = panels[i];
    if (pick !== 'all' && !panel.querySelector('.ai[data-theme-key="' + pick + '"]')) setPick('all');
    else apply();
  }
  function setPick(k) {
    pick = k;
    chips.forEach(function (c) { var on = c.getAttribute('data-theme-pick') === k; c.classList.toggle('on', on); c.setAttribute('aria-pressed', on ? 'true' : 'false'); });
    apply();
  }
  tabs.forEach(function (t, i) {
    t.addEventListener('click', function () { select(i); });
    t.addEventListener('keydown', function (e) {
      var n = tabs.length, j = null;
      if (e.key === 'ArrowRight') j = (i + 1) % n;
      else if (e.key === 'ArrowLeft') j = (i - 1 + n) % n;
      else if (e.key === 'Home') j = 0;
      else if (e.key === 'End') j = n - 1;
      if (j !== null) { e.preventDefault(); select(j, true); }
    });
  });
  chips.forEach(function (c) { c.addEventListener('click', function () { if (!c.disabled) setPick(c.getAttribute('data-theme-pick')); }); });
  sec.querySelectorAll('.more-btn').forEach(function (b) {
    b.addEventListener('click', function () {
      var open = b.getAttribute('aria-expanded') !== 'true';
      b.setAttribute('aria-expanded', open ? 'true' : 'false');
      apply();
      if (!open) { var ol = b.previousElementSibling; ol.scrollIntoView({ block: 'nearest' }); }
    });
  });
  apply();
})();
