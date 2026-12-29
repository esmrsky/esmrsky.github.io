/* See Harder · Home (next): theme, the bookcase and its previews, search, the shelf index, audio. */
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

  /* Shelf names, for the preview. */
  var shelfName = {};
  $$('.shelf').forEach(function (s) { shelfName[s.dataset.shelf] = $('h2', s).textContent; });

  /* The bookcase: point at a spine and the page it opens shows above it. */
  var caseEl = $('#case'), bays = $('#bays'), peek = $('#peek'), hint = $('#caseHint');
  var books = $$('.book'), hoverable = window.matchMedia('(hover: hover)').matches;
  var pImg = $('#peekImg'), pArt = $('.peek-art', peek), pIcon = $('#peekIcon');
  var open = null, hideT = null, side = null;
  if (!hoverable) hint.textContent = 'Tap a spine to look inside, tap again to open it. Swipe for more shelves.';

  function place(b) {
    if (window.matchMedia('(max-width: 640px)').matches) { peek.style.left = ''; peek.style.top = ''; return; }
    var c = caseEl.getBoundingClientRect(), r = b.getBoundingClientRect();
    var w = peek.offsetWidth, h = peek.offsetHeight;
    var cx = r.left + r.width / 2 - c.left;
    var left = Math.max(12, Math.min(c.width - w - 12, cx - w / 2));
    /* Above or below is settled once, when the preview first opens, against its tallest
       size (picture and all), and kept while you move along the spines. Deciding again for
       every spine made it jump between the two at some scroll positions. */
    if (side === null) side = r.top - Math.max(h, w * .525 + 210) - 22 < 8 ? 'below' : 'above';
    var below = side === 'below';
    var top = below ? r.bottom - c.top + 12 : r.top - c.top - h - 22;
    peek.classList.toggle('below', below);
    peek.style.left = left + 'px';
    peek.style.top = top + 'px';
    peek.style.setProperty('--ox', Math.round(cx - left) + 'px');
  }
  function show(b) {
    clearTimeout(hideT);
    if (open === b) return;
    if (open) open.classList.remove('on');
    open = b;
    b.classList.add('on');
    bays.classList.add('peeking');
    var d = b.dataset;
    peek.style.setProperty('--ac', d.ac);
    peek.style.setProperty('--on', d.on);
    peek.style.setProperty('--pg', d.pg);
    var dk = root.getAttribute('data-theme') === 'dark' && d.artD;
    if (dk) peek.style.setProperty('--pg', d.pgD);
    if (d.art) { pImg.src = dk ? d.artD : d.art; pArt.classList.remove('bare'); } else { pImg.removeAttribute('src'); pArt.classList.add('bare'); }
    pIcon.setAttribute('href', '#i-' + d.icon);
    $('#peekShelfName').textContent = shelfName[d.shelf] || 'Archive';
    $('#peekShelf').setAttribute('data-shelf', d.shelf);
    $('#peekKind').textContent = d.kind;
    $('#peekTitle').textContent = d.title;
    $('#peekBlurb').textContent = d.blurb;
    $('#peekOpen').setAttribute('href', b.getAttribute('href'));
    $('#peekOpen').setAttribute('aria-label', 'Open ' + d.title);
    peek.hidden = false;
    place(b);
    requestAnimationFrame(function () { peek.classList.add('show'); });
  }
  function hide(now) {
    clearTimeout(hideT);
    var go = function () {
      if (open) open.classList.remove('on');
      open = null; side = null;
      bays.classList.remove('peeking');
      peek.classList.remove('show');
    };
    if (now) go(); else hideT = setTimeout(go, 120);
  }
  books.forEach(function (b) {
    if (hoverable) {
      b.addEventListener('mouseenter', function () { show(b); });
      b.addEventListener('mouseleave', function () { hide(); });
    }
    b.addEventListener('focus', function () { show(b); });
    b.addEventListener('blur', function () { if (hoverable) hide(); });
    /* on touch, the first tap opens the preview and a second tap opens the page */
    var wasOpen = false;
    b.addEventListener('pointerdown', function () { wasOpen = open === b; });
    b.addEventListener('click', function (e) {
      if (hoverable || wasOpen) return;
      e.preventDefault();
      show(b);
    });
  });
  peek.addEventListener('mouseenter', function () { clearTimeout(hideT); });
  peek.addEventListener('mouseleave', function () { hide(); });
  document.addEventListener('click', function (e) {
    if (open && !hoverable && !e.target.closest('.book, .peek')) hide(true);
  });
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && open) hide(true); });
  window.addEventListener('resize', function () { if (open) place(open); });
  bays.addEventListener('scroll', function () { if (open) hide(true); }, { passive: true });
  /* scrolling the page moves the spines out from under a placed preview: close it, and the
     next spine you point at places a fresh one */
  window.addEventListener('scroll', function () { if (open && hoverable) hide(true); }, { passive: true });

  /* Pick one for me: a spine lifts, shows its page, and opens. */
  var toast = $('#toast'), picking = false;
  $('#pick').addEventListener('click', function () {
    if (picking) return;
    var all = books.filter(function (s) { return s.dataset.shelf !== 'archive'; });
    var b = all[Math.floor(Math.random() * all.length)];
    picking = true;
    b.classList.add('picked');
    caseEl.scrollIntoView({ block: 'center', behavior: 'smooth' });
    b.scrollIntoView({ block: 'nearest', inline: 'center', behavior: 'smooth' });
    setTimeout(function () { show(b); }, 450);
    toast.textContent = 'Opening ' + b.dataset.title;
    toast.classList.add('show');
    setTimeout(function () { location.href = b.getAttribute('href'); }, 1900);
    setTimeout(function () { picking = false; toast.classList.remove('show'); b.classList.remove('picked'); hide(true); }, 4500);
  });

  /* Search across titles, kinds, blurbs and companions. */
  var q = $('#q'), empty = $('#empty');
  var cards = $$('.card'), shelves = $$('.shelf'), arch = $$('.arch-col li');
  var navLinks = $$('.shelfnav a');
  function run() {
    var terms = q.value.toLowerCase().trim().split(/\s+/).filter(Boolean);
    var on = terms.length > 0;
    document.body.classList.toggle('searching', on);
    bays.classList.toggle('dim', on);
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
    books.forEach(function (b) { b.classList.toggle('match', !!matchUrls[b.getAttribute('href')]); });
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

  /* Cards rise into place as they come into view, a row at a time; nothing moves for
     people who ask for less motion, and without this script everything is simply there. */
  if ('IntersectionObserver' in window && !window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
    var items = $$('.cards > .card, .fresh-card, .shelf-head');
    var io = new IntersectionObserver(function (es) {
      var batch = es.filter(function (x) { return x.isIntersecting; }).sort(function (a, b) {
        return (a.boundingClientRect.top - b.boundingClientRect.top) || (a.boundingClientRect.left - b.boundingClientRect.left);
      });
      batch.forEach(function (x, i) {
        var el = x.target;
        el.style.setProperty('--d', Math.min(i, 5) * 70 + 'ms');
        el.classList.add('in');
        io.unobserve(el);
        setTimeout(function () { el.style.setProperty('--d', '0s'); }, 1300);
      });
    }, { rootMargin: '0px 0px -6% 0px', threshold: 0.08 });
    items.forEach(function (el) { el.classList.add('rv'); io.observe(el); });
  }
})();
