/* See Harder · Home (V2): theme, search, the bookcase, the shelf index. */
(function () {
  var root = document.documentElement;
  var $ = function (s, el) { return (el || document).querySelector(s); };
  var $$ = function (s, el) { return Array.prototype.slice.call((el || document).querySelectorAll(s)); };

  /* Theme: shares the classic home's setting, so both pages agree. */
  var themeBtn = $('#themeBtn');
  themeBtn.addEventListener('click', function () {
    var next = root.getAttribute('data-theme') === 'dark' ? 'light' : 'dark';
    root.setAttribute('data-theme', next);
    try { localStorage.setItem('esmrsky-theme', next); } catch (e) {}
  });

  /* Shelf names, for the spine label. */
  var shelfName = {};
  $$('.shelf').forEach(function (s) { shelfName[s.dataset.shelf] = $('h2', s).textContent; });

  /* Bookcase: hovering or focusing a spine names it underneath. */
  var label = $('#spineLabel'), spines = $('#spines');
  if (window.matchMedia('(hover: none)').matches) label.textContent = 'Tap a spine to open it. Swipe the shelf for more.';
  var resting = label.innerHTML;
  function name(sp) {
    label.innerHTML = '';
    var b = document.createElement('b'); b.textContent = sp.dataset.title;
    var i = document.createElement('i'); i.textContent = '  ' + (shelfName[sp.dataset.shelf] || '');
    label.setAttribute('data-shelf', sp.dataset.shelf);
    label.appendChild(b); label.appendChild(i);
  }
  $$('.spine').forEach(function (sp) {
    sp.addEventListener('mouseenter', function () { name(sp); });
    sp.addEventListener('focus', function () { name(sp); });
  });
  spines.addEventListener('mouseleave', function () { label.innerHTML = resting; label.removeAttribute('data-shelf'); });

  /* Pick one for me: a spine lifts, gets named, and opens. */
  var toast = $('#toast'), picking = false;
  $('#pick').addEventListener('click', function () {
    if (picking) return;
    var all = $$('.spine').filter(function (s) { return s.dataset.shelf !== 'archive'; });
    var sp = all[Math.floor(Math.random() * all.length)];
    picking = true;
    $$('.spine.picked').forEach(function (s) { s.classList.remove('picked'); });
    sp.classList.add('picked');
    sp.scrollIntoView({ block: 'nearest', inline: 'center', behavior: 'smooth' });
    name(sp);
    toast.textContent = 'Opening ' + sp.dataset.title;
    toast.classList.add('show');
    setTimeout(function () { location.href = sp.getAttribute('href'); }, 1100);
    setTimeout(function () { picking = false; toast.classList.remove('show'); sp.classList.remove('picked'); }, 4000);
  });

  /* Search across titles, kinds, blurbs and companions. */
  var q = $('#q'), empty = $('#empty');
  var cards = $$('.card'), shelves = $$('.shelf'), arch = $$('.arch-col li');
  var navLinks = $$('.shelfnav a');
  function run() {
    var terms = q.value.toLowerCase().trim().split(/\s+/).filter(Boolean);
    var on = terms.length > 0;
    document.body.classList.toggle('searching', on);
    spines.classList.toggle('dim', on);
    var hits = 0, matchUrls = {};
    function test(words) { return terms.every(function (t) { return words.indexOf(t) !== -1; }); }
    cards.forEach(function (c) {
      var ok = !on || test(c.dataset.words);
      c.hidden = !ok;
      if (ok && on) { hits++; $$('a', c).forEach(function (a) { matchUrls[a.getAttribute('href')] = 1; }); }
    });
    arch.forEach(function (li) {
      var ok = !on || test(li.dataset.words + ' ' + li.parentNode.parentNode.dataset.words);
      li.hidden = !ok;
      if (ok && on) { hits++; matchUrls[$('a', li).getAttribute('href')] = 1; }
    });
    $$('.arch-col').forEach(function (col) { col.hidden = on && !$$('li', col).some(function (li) { return !li.hidden; }); });
    shelves.forEach(function (s) {
      var vis = $$('.card, .arch-col li', s).some(function (el) { return !el.hidden; });
      s.hidden = on && !vis;
      var link = $('.shelfnav a[data-shelf="' + s.dataset.shelf + '"]');
      if (link) link.classList.toggle('off', on && !vis);
    });
    $$('.spine').forEach(function (sp) { sp.classList.toggle('match', !!matchUrls[sp.getAttribute('href')]); });
    empty.hidden = !on || hits > 0;
  }
  q.addEventListener('input', run);
  q.addEventListener('keydown', function (e) {
    if (e.key === 'Escape') { q.value = ''; run(); q.blur(); }
    if (e.key === 'Enter') {
      var first = $$('.card, .arch-col li').filter(function (el) { return !el.hidden; })[0];
      if (first && q.value.trim()) location.href = $('a', first).getAttribute('href');
    }
  });
  document.addEventListener('keydown', function (e) {
    if (e.key === '/' && document.activeElement !== q && !/input|textarea/i.test(document.activeElement.tagName)) {
      e.preventDefault(); q.focus(); window.scrollTo({ top: 0, behavior: 'smooth' });
    }
  });

  /* Shelf index: the shelf you are reading is the filled pill. */
  var current = null;
  function mark(id) {
    if (id === current) return;
    current = id;
    navLinks.forEach(function (a) {
      var hit = a.dataset.shelf === id;
      a.classList.toggle('on', hit);
      if (hit) {
        var bar = a.parentNode;
        var left = a.offsetLeft - bar.clientWidth / 2 + a.clientWidth / 2;
        bar.scrollTo({ left: left, behavior: 'smooth' });
      }
    });
  }
  function spy() {
    var line = 120, id = null;
    shelves.forEach(function (s) { if (!s.hidden && s.getBoundingClientRect().top - line <= 0) id = s.dataset.shelf; });
    mark(id);
  }
  var ticking = false;
  window.addEventListener('scroll', function () {
    if (ticking) return; ticking = true;
    requestAnimationFrame(function () { ticking = false; spy(); });
  }, { passive: true });
  spy();

  /* Audio overviews: one player for the whole page, docked at the bottom. */
  var player = $('#player'), audio = $('#plAudio'), eps = $$('.ep');
  if (player && eps.length) {
    var seek = $('#plSeek'), time = $('#plTime'), rates = [1, 1.25, 1.5, 2], rateAt = 0, current = null, dragging = false;
    var clock = function (t) {
      t = Math.max(0, Math.floor(t || 0));
      var h = Math.floor(t / 3600), m = Math.floor(t % 3600 / 60), sec = ('0' + t % 60).slice(-2);
      return h ? h + ':' + ('0' + m).slice(-2) + ':' + sec : m + ':' + sec;
    };
    var total = function () { return isFinite(audio.duration) && audio.duration ? audio.duration : +(current && current.dataset.dur) || 0; };
    var paint = function () {
      var d = total(), t = audio.currentTime;
      time.textContent = clock(t) + ' / ' + clock(d);
      if (!dragging) seek.value = d ? Math.round(t / d * 1000) : 0;
      seek.style.setProperty('--p', (seek.value / 10) + '%');
    };
    var state = function () {
      var on = !audio.paused;
      player.classList.toggle('playing', on);
      $('#plToggle').setAttribute('aria-label', on ? 'Pause' : 'Play');
      eps.forEach(function (b) { b.classList.toggle('playing', on && b === current); });
    };
    var load = function (b) {
      current = b;
      eps.forEach(function (x) { x.classList.toggle('current', x === b); x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); });
      audio.src = b.dataset.src;
      audio.playbackRate = rates[rateAt];
      $('#plFrom').textContent = b.dataset.from;
      $('#plFrom').setAttribute('href', b.dataset.page);
      $('#plName').textContent = b.dataset.name;
      player.hidden = false;
      document.body.classList.add('has-player');
      if ('mediaSession' in navigator) {
        try { navigator.mediaSession.metadata = new MediaMetadata({ title: b.dataset.name, artist: b.dataset.from, album: 'See Harder' }); } catch (e) {}
      }
      paint();
      audio.play().catch(function () {});
    };
    eps.forEach(function (b) {
      b.setAttribute('aria-pressed', 'false');
      b.addEventListener('click', function () {
        if (b === current) { if (audio.paused) audio.play().catch(function () {}); else audio.pause(); }
        else load(b);
      });
    });
    $('#plToggle').addEventListener('click', function () { if (audio.paused) audio.play().catch(function () {}); else audio.pause(); });
    $('#plBack').addEventListener('click', function () { audio.currentTime = Math.max(0, audio.currentTime - 15); });
    $('#plRate').addEventListener('click', function () {
      rateAt = (rateAt + 1) % rates.length;
      audio.playbackRate = rates[rateAt];
      this.textContent = rates[rateAt] + '\u00d7';
    });
    $('#plClose').addEventListener('click', function () {
      audio.pause(); player.hidden = true; document.body.classList.remove('has-player');
      eps.forEach(function (x) { x.classList.remove('current', 'playing'); x.setAttribute('aria-pressed', 'false'); });
      current = null;
    });
    seek.addEventListener('input', function () { dragging = true; seek.style.setProperty('--p', (seek.value / 10) + '%'); time.textContent = clock(seek.value / 1000 * total()) + ' / ' + clock(total()); });
    seek.addEventListener('change', function () { var d = total(); if (d) audio.currentTime = seek.value / 1000 * d; dragging = false; });
    ['play', 'pause', 'ended'].forEach(function (ev) { audio.addEventListener(ev, state); });
    audio.addEventListener('timeupdate', paint);
    audio.addEventListener('loadedmetadata', paint);
    audio.addEventListener('ended', function () {
      var list = $$('.ep', current.closest('ol')), next = list[list.indexOf(current) + 1];
      if (next) load(next);
    });
    document.addEventListener('keydown', function (e) {
      if (e.key === ' ' && !player.hidden && document.activeElement === document.body) { e.preventDefault(); $('#plToggle').click(); }
    });
  }

  $('#toTop').addEventListener('click', function (e) { e.preventDefault(); window.scrollTo({ top: 0, behavior: 'smooth' }); });
})();
