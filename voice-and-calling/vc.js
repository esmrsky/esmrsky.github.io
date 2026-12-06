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
  if (S) S.init({ key: 'voice-and-calling', scan: '.prose p, .prose li, .layers li, .verse footer, .wtable [role=cell], .card p, .side li, .qs li, .weigh p, .weigh li, .deeper-in p, .deeper-in li, .minute li', versions: ['NIV', 'NASB', 'NLT', 'ESV', 'KJV'] });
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
